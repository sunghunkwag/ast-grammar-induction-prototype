"""A second experiment after inspecting the complete three-domain policy grid.

Use only the first experiment for selection. A separate invocation evaluates
the frozen selections on further games, pen simulations and header files.
"""

import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from statistics import fmean

from .index_bench import DOMAINS, banks, external
from .inventor import paired
from .meta_tasks import Domain, stream
from .successor import ANCESTOR, CENTER, HEURISTIC, REFERENCE, Program, edit
from .successor_bench import TRAINING, write

GRID = tuple(product(range(7), repeat=4))
ROUNDS = (1, 2, 3)
NAMES = ("recursive", "fixed", "credit")


def objectives(means, exclude=None):
    """Fit differences using only included tasks. Ties use lexicographic order."""
    if set(means) != set(DOMAINS) or any(len(v) != len(GRID) for v in means.values()):
        raise ValueError("Incomplete domain grid")
    anchor = GRID.index(CENTER)
    scores, robust = {}, {}
    for i, genes in enumerate(GRID):
        gaps = [v[i] - v[anchor] for k, v in means.items() if k != exclude]
        scores[genes] = fmean(gaps)
        robust[genes] = min(gaps)
    return scores, robust


def train_one(args):
    seed, scores = args
    # The editor sees only scores of proposed policies. No exhaustive winner
    # or task ID is available to its edit ranking expression.
    def evolve(writer):
        current, stages = ANCESTOR, []
        for gen in ROUNDS:
            @lru_cache(maxsize=32)
            def fitness(editor):
                return fmean(edit(editor, CENTER, scores.__getitem__,
                                  stream("panel", seed, gen, j), 12)["score"] for j in range(6))

            revised = edit(writer, current, fitness, stream("revise", seed, gen), 8,
                           meta=True, recursive=writer is None)
            current = revised["result"]
            # New search from scratch after every round. The resulting policy
            # never participates in writing a later editor.
            program = edit(current, CENTER, scores.__getitem__, stream("freeze", seed), 24)
            stages.append(dict(editor=current, genes=program["result"], minimum=program["score"],
                               changes=len(revised["accepted"]), distinct=program["distinct"]))
        return stages
    return dict(seed=seed, recursive=evolve(None), fixed=evolve(ANCESTOR), credit=evolve(HEURISTIC))


def select(path, pool):
    data = path.read_bytes()
    grid = json.loads(data)
    average, robust = objectives(grid["means"])
    leave_out = {}
    for name in DOMAINS:
        _, other = objectives(grid["means"], name)
        leave_out[name] = max(other, key=other.get)
    runs = list(pool.map(train_one, [(seed, robust) for seed in range(104100, 104132)]))
    return dict(source_grid=sha256(data).hexdigest(), average=max(average, key=average.get),
                robust=max(robust, key=robust.get), omitted=leave_out, runs=runs)


def evaluate(args):
    targets, rules, row, probes = args
    seed = row["seed"]
    scores = {}
    for target, domain in targets.items():
        programs = dict(fixed65=CENTER, reference=REFERENCE, average=rules["average"],
                        robust=rules["robust"], omitted=rules["omitted"][target])
        for writer in NAMES:
            for i in ROUNDS:
                programs[f"{writer}{i}"] = row[writer][i-1]["genes"]
        values = {}
        for genes in set(map(tuple, programs.values())):
            values[genes] = domain.audit(Program(genes), seed, probes)
        scores[target] = {k: values[tuple(v)] for k, v in programs.items()}
    return dict(seed=seed, scores=scores)


def summarize(runs):
    keys = list(runs[0]["scores"]["go"])
    means = {t: {k: fmean(r["scores"][t][k] for r in runs) for k in keys} for t in DOMAINS}
    pooled = {k: [fmean(r["scores"][t][k] for t in DOMAINS) for r in runs] for k in keys}
    contrasts = {}
    for a, b in (("recursive3", "fixed3"), ("recursive3", "credit3"),
                 ("recursive3", "recursive2"), ("recursive2", "recursive1"),
                 ("recursive3", "fixed65"), ("recursive3", "robust"),
                 ("robust", "fixed65"), ("average", "fixed65"), ("omitted", "fixed65")):
        contrasts[a + "-" + b] = paired([x-y for x, y in zip(pooled[a], pooled[b], strict=True)])
    return dict(means=means, pooled={k: fmean(x) for k, x in pooled.items()},
                comparisons=contrasts, alpha=.05 / len(contrasts))


def validate_bank(directory):
    _, targets = banks(TRAINING, directory)
    for folder in ("results/meta_v2/fresh", "results/meta_v2/reserve", "results/successor/bank"):
        for name, domain in targets.items():
            external(Domain.read(Path(folder) / f"{name}.json"), domain)
    return targets


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=4)
    cmd = parser.add_subparsers(dest="task", required=True)
    train = cmd.add_parser("select")
    train.add_argument("--grid", type=Path, required=True)
    test = cmd.add_parser("audit")
    test.add_argument("--frozen", type=Path, required=True)
    test.add_argument("--bank", type=Path, required=True)
    for sub in (train, test):
        sub.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not 1 <= args.workers <= 32:
        parser.error("Use 1..32 workers")
    with ProcessPoolExecutor(args.workers) as pool:
        if args.task == "select":
            result = select(args.grid, pool)
        else:
            data = args.frozen.read_bytes()
            rules = json.loads(data)
            targets = validate_bank(args.bank)
            runs = list(pool.map(evaluate, [(targets, rules, r, 96) for r in rules["runs"]]))
            result = dict(models=sha256(data).hexdigest(), probes=96,
                          evaluation={k: d.digest for k, d in targets.items()},
                          summary=summarize(runs), runs=runs)
    write(args.output, result)
    print(args.task, len(result["runs"]), "seeds")


if __name__ == "__main__":
    main()
