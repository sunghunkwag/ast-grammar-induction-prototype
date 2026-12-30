"""Matched transfer and forgetting evaluations of the same history-based learner."""

import itertools
from concurrent.futures import ProcessPoolExecutor
from statistics import fmean

from .inventor import paired
from .meta import Learner
from .meta_tasks import WIDTH, HORIZON


def difference(after, before):
    return paired([a - b for a, b in zip(after, before, strict=True)])


def train_sources(domains, seed, episodes):
    models = {}
    for d in domains:
        for scramble in (False, True):
            model = Learner()
            d.teach(model, seed, episodes, scramble=scramble)
            # Export only procedure weights, never the source history or arm IDs.
            models[d.name, scramble] = model.weights[:]
    return models


def transfer(domains, seed, episodes, probes, adaptation):
    weights = train_sources(domains, seed, episodes)
    scores = {}
    for source, target in itertools.permutations(domains, 2):
        key = source.name + "->" + target.name
        results = {}
        for name, initial in (("source", weights[source.name, False]),
                              ("scrambled", weights[source.name, True]),
                              ("scratch", Learner().weights)):
            agent = Learner(weights=initial[:])
            zero = target.audit(agent, seed, probes)
            curve = target.teach(agent, seed, adaptation)
            few = target.audit(agent, seed, probes)
            results[name] = dict(zero=zero, few=few, learning_mean=fmean(curve))
        for strategy in ("ucb", "greedy"):
            results[strategy] = target.audit(Learner(), seed, probes, strategy=strategy)
        scores[key] = results
    return scores, {d.name: weights[d.name, False] for d in domains}


def continual(domains, seed, length, probes, replay):
    model = Learner()

    def audit():
        return {d.name: d.audit(model, seed, probes) for d in domains}

    row = [dict(trained=None, audit=audit())]
    for d in domains * 2:
        curve = d.teach(model, seed, length, replay=replay)
        row.append(dict(trained=d.name, audit=audit(), train_mean=fmean(curve)))
    # Measure each skill again immediately before its second training block.
    # The same frozen probes are used before and after both intervening domains.
    gaps = {}
    for i, d in enumerate(domains):
        just_learned = row[i + 1]["audit"][d.name]
        before_return = row[i + len(domains)]["audit"][d.name]
        gaps[d.name] = before_return - just_learned
    return dict(stages=row, retention_delta=gaps, counts=model.counts, updates=model.updates)


def _run(args):
    domains, seed, episodes, probes, adaptation, length = args
    scores, procedures = transfer(domains, seed, episodes, probes, adaptation)
    return dict(seed=seed, transfer=scores, source_weights=procedures,
                replay=continual(domains, seed, length, probes, True),
                no_replay=continual(domains, seed, length, probes, False))


def aggregate(rows):
    transfer = {}
    for key in rows[0]["transfer"]:
        runs = [r["transfer"][key] for r in rows]
        stats = {}
        for phase in ("zero", "few", "learning_mean"):
            scores = {name: [s[name][phase] for s in runs]
                      for name in ("source", "scrambled", "scratch")}
            if phase == "zero":
                scores.update({name: [s[name] for s in runs] for name in ("ucb", "greedy")})
            stats[phase] = dict(means={k: fmean(v) for k, v in scores.items()},
                                paired={k: difference(scores["source"], v)
                                        for k, v in scores.items() if k != "source"})
        transfer[key] = stats
    retention = {}
    for key in rows[0]["replay"]["retention_delta"]:
        values = {name: [r[name]["retention_delta"][key] for r in rows]
                  for name in ("replay", "no_replay")}
        retention[key] = dict(means={k: fmean(v) for k, v in values.items()},
                              replay_effect=difference(values["replay"], values["no_replay"]))
    return dict(transfer=transfer, retention=retention)


def benchmark(domains, seed=61230, repeats=8, episodes=96, probes=16,
              adaptation=16, length=48, workers=1):
    if len(domains) < 2 or len({d.name for d in domains}) != len(domains):
        raise ValueError("Use at least two distinct domains")
    if min(repeats, episodes, probes, adaptation, length, workers) < 1 or workers > 32:
        raise ValueError("Positive budgets required, with at most 32 workers")
    runs = [(domains, seed + i, episodes, probes, adaptation, length) for i in range(repeats)]
    if workers == 1:
        results = list(map(_run, runs))
    else:
        with ProcessPoolExecutor(workers) as pool:
            results = list(pool.map(_run, runs))
    return dict(protocol=dict(seed=seed, repeats=repeats, source_episodes=episodes,
                              probe_episodes=probes, target_episodes=adaptation,
                              block_episodes=length, width=WIDTH, horizon=HORIZON),
                domains=[d.info() for d in domains], summary=aggregate(results), runs=results)


def _order_run(args):
    """A single training trajectory supplies both fast and slow evaluations."""
    domains, seed, length, probes = args
    learner = Learner()
    learner.slow = learner.weights.copy()
    records = {}
    for i, d in enumerate(domains * 2):
        if i >= len(domains):
            when = "return"
        else:
            when = "initial"
            records[d.name] = {}
            d.teach(learner, seed, length)
        for key, weights in (("fast", learner.weights), ("slow", learner.slow)):
            records[d.name][key + "_" + when] = d.audit(Learner(weights=weights[:]), seed, probes)
        if when == "return":
            d.teach(learner, seed, length)
    return dict(order=[d.name for d in domains], seed=seed, scores=records)


def order_audit(domains, seed, repeats, length, probes, workers):
    if len(domains) != 3 or len(set(d.name for d in domains)) != 3:
        raise ValueError("Use three different domains")
    if min(repeats, length, probes, workers) < 1 or workers > 32:
        raise ValueError("Invalid evaluation budget")
    tasks = [(order, seed + i, length, probes) for i in range(repeats)
             for order in itertools.permutations(domains)]
    with ProcessPoolExecutor(workers) as pool:
        rows = list(pool.map(_order_run, tasks))
    summary = {}
    for d in domains:
        records = [r["scores"][d.name] for r in rows]
        stats = {key: fmean(r[key] for r in records) for key in records[0]}
        # Average over the six orders first. Orders share data and probe seeds.
        delta = [fmean(r["slow_return"] - r["fast_return"] for r in records[i:i+6])
                 for i in range(0, len(records), 6)]
        stats["return_effect_by_seed"] = paired(delta)
        summary[d.name] = stats
    return dict(seed=seed, repeats=repeats, length=length, probes=probes,
                domains=[d.info() for d in domains], summary=summary, runs=rows)
