"""Apply a frozen foreign procedure to new live scenarios, one action at a time."""

import random
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import fmean
from tempfile import TemporaryDirectory

from . import engine, meta_go, meta_live, meta_pen
from .inventor import paired
from .meta import Learner
from .index_policy import IndexLearner
from .meta_tasks import WIDTH, HORIZON, stream

ARMS = ("source", "scratch", "scrambled", "ucb", "greedy")


def policy(weights, arm, seed):
    if "programs" in weights:
        from .successor import ProgramSession
        return ProgramSession(weights["programs"][arm], WIDTH, HORIZON, seed)
    if arm == "cold":
        return IndexLearner().session(WIDTH, HORIZON, seed)
    if arm == "source" and "index" in weights:
        return IndexLearner(weights=weights["index"][:]).session(WIDTH, HORIZON, seed)
    learner = Learner(weights=weights[arm][:]) if arm in weights else Learner()
    return learner.session(WIDTH, HORIZON, seed, strategy=arm if arm in ("ucb", "greedy") else "learned")


def deck(actions, seed):
    return random.Random(stream("deck", seed)).sample(range(len(actions)), WIDTH)


def summarize(rows, metric, arms=ARMS):
    return dict(means={name: fmean(r[name][metric] for r in rows) for name in arms},
                paired={name: paired([r["source"][metric] - r[name][metric] for r in rows])
                        for name in arms[1:]})


def play_pen(root, procedures, first_seed, workers, arms=ARMS):
    episodes = []
    for i, weights in enumerate(procedures):
        first = first_seed + i * HORIZON
        slots = deck(meta_pen.ACTIONS, first)
        for name in arms:
            episodes.append((first, slots, policy(weights, name, stream("pen", first))))
    runs = meta_pen.live(root, episodes, workers)
    rows = []
    for i in range(len(procedures)):
        row = {}
        for name, run in zip(arms, runs[i*len(arms):(i+1)*len(arms)], strict=True):
            row[name] = dict(**run, utility=fmean(run["rewards"]), pass_rate=fmean(run["passes"]))
        rows.append(row)
    return dict(utility=summarize(rows, "utility", arms), pass_rate=summarize(rows, "pass_rate", arms),
                rows=rows)


def play_go(root, procedures, first_seed, workers, pairs, arms=ARMS):
    # A real move changes every later observation. Keep the same anonymous
    # action mapping for a game and reset the fast learner every 16 decisions.
    with TemporaryDirectory() as tmp, ThreadPoolExecutor(workers) as pool:
        work = Path(tmp)
        engine.build(root, work)

        def game(args):
            i, name, seed, side = args
            slots = deck(meta_go.ACTIONS, seed)
            block = 0
            session = None

            def choose():
                nonlocal session, block
                if session is None or session.history.step == HORIZON:
                    session = policy(procedures[i], name, stream("go", seed, side, block))
                    block += 1
                return slots[session.choose()]

            result = meta_live.play(work, seed, side, choose, lambda r: session.observe(r))
            if result["win"] is None or not result["decisions"]:
                raise ValueError("Unfinished or empty live Go game")
            return i, name, result

        rows = [{name: {"games": []} for name in arms} for _ in procedures]
        jobs = [(i, name, first_seed + pairs*i + pair, side)
                for i in range(len(rows)) for name in arms
                for pair in range(pairs) for side in (1, 2)]
        for i, name, outcome in pool.map(game, jobs):
            rows[i][name]["games"].append(outcome)
        for row in rows:
            for arm in row.values():
                arm["utility"] = fmean(g["reward"] for g in arm["games"])
                arm["win_rate"] = fmean(g["win"] for g in arm["games"])
    return dict(utility=summarize(rows, "utility", arms), win_rate=summarize(rows, "win_rate", arms),
                rows=rows)


def rollout(domain, target, root, seed, first_seed, repeats, episodes, workers, pairs, index=False):
    if target == domain.name or target not in ("go", "unitree"):
        raise ValueError("Select a different live target")
    if min(repeats, episodes, workers, pairs) < 1 or workers > 32 or first_seed < 0:
        raise ValueError("Invalid live budget")
    procedures = []
    for i in range(repeats):
        row = {}
        for arm in (("index",) if index else ("source", "scrambled")):
            model = IndexLearner() if index else Learner()
            domain.teach(model, seed + i, episodes, scramble=arm == "scrambled")
            row[arm] = model.weights[:]
        procedures.append(row)
    arms = ("source", "cold", "greedy") if index else ARMS
    if target == "go":
        audit = play_go(root, procedures, first_seed, workers, pairs, arms)
    else:
        audit = play_pen(root, procedures, first_seed, workers, arms)
    return dict(source=domain.info(), target=target, first_training_seed=seed,
                first_scenario=first_seed, episodes=episodes, source_weights=procedures,
                repeat_count=repeats, audit=audit)


def online(model, target, root, first_seed, episodes, checkpoint):
    """Continue a single checkpoint from real simulator feedback across invocations."""
    if first_seed < model.next_seed.get(target, 0) or episodes < 1:
        raise ValueError("Use fresh live seeds in increasing order and a positive episode count")
    if target not in ("go", "unitree"):
        raise ValueError("Invalid live target")
    first_scenario = first_seed * HORIZON if target == "unitree" else first_seed
    if first_scenario <= model.tables.get(target, {}).get("max_seed", -1):
        raise ValueError("Live scenarios must follow the reserved table range")
    rows = []
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        if target == "go":
            engine.build(root, work)
        for seed in range(first_seed, first_seed + episodes):
            blocks = 0
            session = None
            slots = deck(meta_go.ACTIONS if target == "go" else meta_pen.ACTIONS, seed)

            def fresh():
                return model.session(WIDTH, HORIZON, stream(target, seed, blocks), train=True)

            def commit():
                nonlocal blocks
                model.learn(target, session, stream("online", target, seed, blocks))
                blocks += 1

            if target == "unitree":
                session = fresh()
                first = seed * HORIZON
                outcome, = meta_pen.live(root, [(first, slots, session)], workers=1)
                commit()
                tail = 0
            else:
                def choose():
                    nonlocal session
                    if session is None or session.history.step == HORIZON:
                        session = fresh()
                    return slots[session.choose()]

                def observe(reward):
                    session.observe(reward)
                    if session.history.step == HORIZON:
                        commit()

                outcome = meta_live.play(work, seed, 1 + seed % 2, choose, observe)
                # Only complete windows enter training. Partial tails still affect play.
                tail = outcome["decisions"] % HORIZON
            if blocks and isinstance(model, IndexLearner):
                model.consolidate(target)
            model.next_seed[target] = seed + 1
            model.save(checkpoint)
            rows.append(dict(seed=seed, outcome=outcome, learned_windows=blocks,
                             untrained_tail=tail, updates=model.updates))
    return dict(target=target, rows=rows, counts=model.counts, weights=model.weights,
                next_seed=model.next_seed)
