"""Freeze source-only families before comparing generations on separate banks."""

from argparse import ArgumentParser
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
from hashlib import sha256
import itertools
import json
from pathlib import Path
from statistics import fmean

from .index_bench import DOMAINS, banks, external
from .index_policy import IndexLearner
from .inventor import paired
from .meta_tasks import Domain, stream
from .successor import Budget, CENTER, REFERENCE, Program, inherit, lineage

TRAINING = Path("results/meta/tables")
ROLES = ("parent", "child", "grandchild")
MODES = ("direct", "nested", "inherited", "memory")
WRITERS = ("recursive", "fixed", "credit")
BUDGET = Budget()
CHECKPOINTS = (4, 8, 12)


def pack(entry):
    # A compact audit record. Slot indices and intermediate expressions can
    # also be recovered by replaying the deterministic training command.
    p = entry["policy"]
    record = dict(editor=entry["result"], gains=len(entry["accepted"]),
                initial=entry["initial"], score=entry["score"], distinct=entry["distinct"],
                genes=p["result"], policy_gains=len(p["accepted"]),
                policy_distinct=p["distinct"], policy_score=p["score"])
    if "checked" in entry:
        record["checked"] = entry["checked"]
        record["evidence"] = entry["evidence"]
    return record


def fit(args):
    src, seed = args
    key = stream("source", src.name, seed)
    baseline = IndexLearner()
    src.teach(baseline, seed, 96)
    record = dict(seed=seed, v2=baseline.weights, families={})
    for mode in MODES:
        if mode in ("direct", "nested"):
            runner, options = lineage, dict(nested=mode == "nested")
        else:
            runner, options = inherit, dict(remember=mode == "memory")
        family = runner(src.train, key, BUDGET, **options)
        shuffled = runner(src.train, key, BUDGET, shuffle=True, **options)
        family["shuffled"] = shuffled["recursive"]
        record["families"][mode] = {k: {r: pack(v) for r, v in rows.items()}
                                    for k, rows in family.items()}
    return record


def write(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as f:
        json.dump(obj, f, separators=(",", ":"), allow_nan=False)
        f.write("\n")


def training(args, pool):
    for name in DOMAINS:
        source = Domain.read(TRAINING / f"{name}.json")
        rows = list(pool.map(fit, [(source, args.seed+i) for i in range(args.repeats)]))
        write(args.out / (name + ".json"), dict(source=source.info(), budget=asdict(BUDGET),
                                               runs=rows))
        print(name, len(rows), "lineages per mode", flush=True)


def frozen(root):
    studies, hashes = {}, {}
    for name in DOMAINS:
        data = (root / (name + ".json")).read_bytes()
        source = Domain.read(TRAINING / f"{name}.json")
        report = json.loads(data)
        if source.info() != report["source"] or report["budget"] != asdict(BUDGET):
            raise ValueError("Training configuration changed")
        hashes[name] = sha256(data).hexdigest()
        studies[name] = report["runs"]
    series = list(zip(*studies.values(), strict=True))
    if not series or any(len({x["seed"] for x in group}) != 1 for group in series):
        raise ValueError("Mismatched seeds")
    if len({group[0]["seed"] for group in series}) != len(series):
        raise ValueError("Repeated seeds")
    return [dict(zip(studies, group, strict=True)) for group in series], hashes


def attach_long(runs, root):
    """Bind selected milestones by seed and source, without reading target data."""
    hashes = {}
    for name in DOMAINS:
        data = (root / f"{name}.json").read_bytes()
        report = json.loads(data)
        if report["source"] != Domain.read(TRAINING / f"{name}.json").info():
            raise ValueError("Long run source mismatch")
        hashes[name] = sha256(data).hexdigest()
        for original, other in zip(runs, report["runs"], strict=True):
            if original[name]["seed"] != other["seed"]:
                raise ValueError("Long run seed mismatch")
            family = {}
            for writer, line in other["families"].items():
                stages = {}
                for role, index in zip(ROLES, CHECKPOINTS, strict=True):
                    step = line["history"][index - 1]
                    if step["generation"] != index:
                        raise ValueError("Wrong generation")
                    stages[role] = step
                family[writer] = stages
            original[name]["families"]["persistent"] = family
    return hashes


def policies(row):
    codes = {f"{mode}/{writer}/{role}": tuple(record["genes"])
            for mode, family in row["families"].items()
            for writer, members in family.items() for role, record in members.items()}
    for writer, members in row["families"]["memory"].items():
        for role, record in members.items():
            codes[f"checked/{writer}/{role}"] = tuple(record["checked"])
    return codes


def evaluate(args):
    runs, targets, probes = args
    seed = runs["go"]["seed"]
    results = {}
    for name, target in targets.items():
        scores = {}

        def score(genes):
            if genes not in scores:
                scores[genes] = target.audit(Program(genes), seed, probes)
            return scores[genes]

        controls = dict(fixed65=score(CENTER), reference=score(REFERENCE),
                        greedy=target.audit(IndexLearner(), seed, probes, "greedy"))
        for origin, row in runs.items():
            if origin != name:
                v2 = target.audit(IndexLearner(weights=row["v2"]), seed, probes)
                results[origin + "->" + name] = dict(
                    **controls, v2=v2, **{k: score(v) for k, v in policies(row).items()})
    return dict(seed=seed, directions=results)


def summarize(runs):
    directions = list(runs[0]["directions"])
    keys = list(runs[0]["directions"][directions[0]])
    means = {d: {k: fmean(r["directions"][d][k] for r in runs) for k in keys}
             for d in directions}
    # Never count correlated directions within a seed as independent.
    panel = {k: [fmean(r["directions"][d][k] for d in directions) for r in runs] for k in keys}
    tests = {}
    modes = MODES + ("checked",)
    if "persistent/recursive/parent" in keys:
        modes += ("persistent",)
    for mode, role in itertools.product(modes, ROLES):
        key = f"{mode}/recursive/{role}"
        others = dict(fixed=f"{mode}/fixed/{role}", credit=f"{mode}/credit/{role}",
                      shuffled=f"{mode}/shuffled/{role}", v2="v2", fixed65="fixed65",
                      reference="reference", greedy="greedy")
        if mode == "memory":
            others["no_memory"] = f"inherited/recursive/{role}"
        if role != "parent":
            others["previous"] = f"{mode}/recursive/{ROLES[ROLES.index(role)-1]}"
        tests[key] = {label: paired([a-b for a, b in zip(panel[key], panel[other], strict=True)])
                      for label, other in others.items()}
    return dict(means=means, overall={k: fmean(v) for k, v in panel.items()}, paired=tests)


def progress(summary):
    """A falsifiable test of bounded improvement, never a singularity detector."""
    tests = summary["paired"]
    comparisons = sum(len(t) for t in tests.values())
    alpha = .05 / comparisons
    results = {}
    for key in tests:
        mode, _, role = key.split("/")
        if role != "grandchild":
            continue
        constraints = {name: tests[key][name] for name in
                       ("fixed", "credit", "shuffled", "fixed65", "previous")}
        constraints["child_gain"] = tests[mode + "/recursive/child"]["previous"]
        passed = [k for k, v in constraints.items() if v["mean_delta"] > 0
                  and v["wins"] > v["losses"] and v["sign_p"] < alpha]
        wins = sum(row[key] > row["fixed65"] for row in summary["means"].values())
        results[mode] = dict(passed=passed, directions_above_fixed65=wins,
                             sustained=len(passed) == len(constraints) and wins == 6)
    return dict(comparisons=comparisons, alpha=alpha, variants=results)


def audit(args, pool):
    runs, hashes = frozen(args.models)
    if args.long:
        hashes["long"] = attach_long(runs, args.long)
    _, targets = banks(TRAINING, args.bank)
    for previous in ("fresh", "reserve"):
        old = Path("results/meta_v2") / previous
        if args.long and args.bank.resolve() == old.resolve():
            raise ValueError("The confirmation run requires new evaluation banks")
        if args.bank.resolve() != old.resolve():
            for k, d in targets.items():
                external(Domain.read(old / f"{k}.json"), d)
    scores = list(pool.map(evaluate, [(row, targets, args.probes) for row in runs]))
    summary = summarize(scores)
    record = dict(models=hashes, evaluation={k: d.digest for k, d in targets.items()},
                  probes=args.probes, summary=summary)
    if args.long:
        # Store repeated column labels once for the larger confirmation report.
        columns = list(summary["overall"])
        record.update(progress=progress(summary), columns=columns, runs=[
            dict(seed=r["seed"], directions={d: [s[k] for k in columns]
                                             for d, s in r["directions"].items()})
            for r in scores])
    else:
        record["runs"] = scores
    write(args.output, record)
    for key, tests in summary["paired"].items():
        print(key, {k: round(v["mean_delta"], 6) for k, v in tests.items()})


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("--workers", type=int, default=4)
    cmd = p.add_subparsers(dest="task", required=True)
    train = cmd.add_parser("train")
    train.add_argument("--seed", type=int, default=95100)
    train.add_argument("--repeats", type=int, default=32)
    train.add_argument("--out", type=Path, required=True)
    test = cmd.add_parser("audit")
    test.add_argument("--models", type=Path, required=True)
    test.add_argument("--bank", type=Path, required=True)
    test.add_argument("--long", type=Path, help="Include checkpoints 4, 8 and 12 on fresh data")
    test.add_argument("--probes", type=int, default=64)
    test.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    if not 1 <= args.workers <= 32 or min(getattr(args, "repeats", 1),
                                         getattr(args, "probes", 1)) < 1:
        p.error("Require positive budgets and at most 32 workers")
    with ProcessPoolExecutor(args.workers) as pool:
        (training if args.task == "train" else audit)(args, pool)


if __name__ == "__main__":
    main()
