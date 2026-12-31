"""Longer inheritance runs with a separate, reusable source selection split."""

from argparse import ArgumentParser
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from statistics import fmean

from .meta_tasks import Domain, stream
from .successor import (ANCESTOR, CENTER, HEURISTIC, LEVELS, Budget, edit, evaluator,
                        practice, preferences, workshop)
from .successor_bench import DOMAINS, TRAINING, write

WRITERS = ("recursive", "fixed", "credit", "shuffled")


def evolve(rows, key, writer, rounds=12):
    """Keep a current editor, edit preferences, and a validated task policy.

    Only the first two thirds of the source training split enter workshops,
    proposal fitting and evidence. The last third is a reusable selection set.
    Its score is not a test of out-of-sample performance.
    """
    if writer not in WRITERS or rounds < 1:
        raise ValueError("Invalid lineage settings")
    budget = Budget(panels=2, tasks=6, policy_slots=6, child_slots=5, deployment_tasks=32)
    cut = len(rows) * 2 // 3
    train, validation = rows[:cut], rows[cut:]
    if len(train) < 32 or len(validation) < 16:
        raise ValueError("Insufficient source rows for a separate selection set")
    shuffle = writer == "shuffled"
    selector = {"fixed": ANCESTOR, "credit": HEURISTIC}.get(writer)
    checks = [evaluator(validation, stream(key, "validation", i), 16, shuffle)
              for i in range(4)]
    current, incumbent = ANCESTOR, CENTER
    counts = [[[0, 0] for _ in column] for column in LEVELS]
    history = []
    initial = scores = [test(CENTER) for test in checks]
    for generation in range(1, rounds + 1):
        seed = stream(key, generation)
        prior = preferences(counts)
        fitness = workshop(train, stream("fitness", seed), budget, shuffle, evidence=prior)
        author = edit(selector, current, fitness, stream("edit", seed), budget.child_slots,
                      meta=True, recursive=selector is None)
        current = author["result"]
        practice(train, stream("exercise", seed), budget, shuffle, current, prior, counts)
        objective = evaluator(train, stream("propose", seed), budget.deployment_tasks, shuffle)
        challenge = edit(current, incumbent, objective, stream("policy", seed),
                         budget.policy_slots, evidence=preferences(counts))
        draft = challenge["result"]
        proposed = [test(draft) for test in checks]
        wins = sum(x > y for x, y in zip(proposed, scores, strict=True))
        accepted = wins >= 3 and fmean(proposed) > fmean(scores)
        if accepted:
            incumbent, scores = draft, proposed
        history.append(dict(generation=generation, editor=current, edits=len(author["accepted"]),
                            draft=draft, genes=incumbent, accepted=accepted, wins=wins,
                            utility=fmean(scores)))
    return dict(initial=fmean(initial), history=history)


def fit(args):
    source, seed = args
    key = stream("persistent", source.name, seed)
    return dict(seed=seed, families={w: evolve(source.train, key, w) for w in WRITERS})


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--seed", type=int, default=95100)
    p.add_argument("--repeats", type=int, default=32)
    args = p.parse_args()
    if not 1 <= args.workers <= 32 or args.repeats < 1:
        p.error("Use positive repetitions and 1..32 workers")
    with ProcessPoolExecutor(args.workers) as pool:
        for name in DOMAINS:
            source = Domain.read(TRAINING / f"{name}.json")
            runs = list(pool.map(fit, [(source, args.seed+i) for i in range(args.repeats)]))
            write(args.out / f"{name}.json", dict(source=source.info(), runs=runs))
            print(name, len(runs), "complete", flush=True)


if __name__ == "__main__":
    main()
