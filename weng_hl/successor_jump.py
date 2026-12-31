"""Follow-up after single-coordinate search stalled on the robust objective."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from statistics import fmean

from .meta_tasks import stream
from .successor import ANCESTOR, CENTER, DRAFTS, HEURISTIC, compile_editor, edit
from .successor_bench import write
from .successor_replication import ROUNDS, objectives


@lru_cache(maxsize=512)
def schedule(seed, slots):
    rng = Random(seed)

    def draw():
        axes = rng.sample(range(4), rng.randint(1, 4))
        return tuple((i, rng.randint(1, 6)) for i in axes), rng.random()

    return tuple(tuple(draw() for _ in range(DRAFTS)) for _ in range(slots))


def propose(writer, objective, seed, slots):
    """Rank simultaneous changes using the same 14 editor terminals.

    Credit now tracks edit cardinality. Direction refers to the net shift of
    the changed coefficients. No individual draft outcome informs its rank.
    """
    order = compile_editor(writer)
    incumbent, score = CENTER, objective(CENTER)
    seen = {CENTER}
    counts = [0] * 5
    rewards = [0] * 5
    last = None
    for drafts in schedule(seed, slots):
        peak = float("-inf")
        for changes, noise in drafts:
            trial = list(incumbent)
            for axis, amount in changes:
                trial[axis] = (trial[axis] + amount) % 7
            trial = tuple(trial)
            k = len(changes)
            direction = 1 if sum(trial) > sum(incumbent) else -1
            distance = sum(abs(trial[i]-incumbent[i]) for i, _ in changes) / (6*k)
            position = (k-1) / 3
            rank = order(0., 1., noise, float(trial not in seen),
                         rewards[k] / (1 + counts[k]), 1 / (1 + counts[k]),
                         1-distance, distance, 1-position, position,
                         float(last == (k, direction)), float(last == (k, -direction)),
                         float(direction == 1), float(direction == -1))
            if rank > peak:
                chosen, peak = (trial, k, direction), rank
        trial, k, direction = chosen
        outcome = objective(trial)
        seen.add(trial)
        counts[k] += 1
        rewards[k] += int(outcome > score) - int(outcome < score)
        if outcome > score:
            incumbent, score, last = trial, outcome, (k, direction)
    return dict(genes=incumbent, minimum=score, distinct=len(seen), sizes=counts[1:])


def train(args):
    seed, scores = args

    def evolve(writer):
        current, stages = ANCESTOR, []
        for gen in ROUNDS:
            @lru_cache(maxsize=32)
            def fitness(editor):
                return fmean(propose(editor, scores.__getitem__, stream("panel", seed, gen, j),
                                     12)["minimum"] for j in range(6))

            revised = edit(writer, current, fitness, stream("revise", seed, gen), 8,
                           meta=True, recursive=writer is None)
            current = revised["result"]
            program = propose(current, scores.__getitem__, stream("freeze", seed), 24)
            stages.append(dict(editor=current, changes=len(revised["accepted"]), **program))
        return stages

    return dict(seed=seed, recursive=evolve(None), fixed=evolve(ANCESTOR), credit=evolve(HEURISTIC))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--grid", type=Path, required=True)
    parser.add_argument("--original", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    data = args.grid.read_bytes()
    original = json.loads(args.original.read_bytes())
    if original["source_grid"] != sha256(data).hexdigest() or not 1 <= args.workers <= 32:
        raise ValueError("Check the original grid and worker count")
    _, scores = objectives(json.loads(data)["means"])
    with ProcessPoolExecutor(args.workers) as pool:
        runs = list(pool.map(train, [(r["seed"], scores) for r in original["runs"]]))
    original.update(runs=runs, mutation="joint")
    write(args.output, original)
    for name in ("recursive", "fixed", "credit"):
        print(name, sum(r[name][-1]["minimum"] > 0 for r in runs), "positive training minima")


if __name__ == "__main__":
    main()
