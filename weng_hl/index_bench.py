"""Matched transfer and retention experiments for the finite-horizon policy."""

import argparse
import itertools
import json
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path
from statistics import fmean

from .index_policy import IndexLearner
from .inventor import paired
from .meta import Learner
from .meta_tasks import Domain, HORIZON, WIDTH

DOMAINS = ("go", "unitree", "compression")


def external(source, bank):
    """Reserve every new row for evaluation. Reject reused scenarios and files."""
    if source.name != bank.name or source.actions != bank.actions:
        raise ValueError("Different domains or option order")
    old = source.train + source.test
    new = bank.train + bank.test
    for field in (("seed", "sha256") if source.name == "compression" else ("seed",)):
        if {r[field] for r in old}.intersection(r[field] for r in new):
            raise ValueError(f"Overlap in {source.name} {field}")
        if len({r[field] for r in new}) != len(new):
            raise ValueError(f"Repeated {field}")
    return replace(bank, train=(), test=new)


def banks(training, fresh):
    sources = {name: Domain.read(training / f"{name}.json") for name in DOMAINS}
    if any(name != d.name for name, d in sources.items()):
        raise ValueError("Unexpected domain label")
    targets = sources if fresh is None else {
        k: external(d, Domain.read(fresh / f"{k}.json")) for k, d in sources.items()}
    return sources, targets


def transfer(args):
    sources, targets, seed, episodes, probes = args
    # Each target has the same scenarios, slot order and tie-breaking seed for
    # every policy. The fixed 0.65 control is informed by development data.
    controls = {k: {label: d.audit(model, seed, probes, strategy)
                    for label, model, strategy in [
                        ("greedy", Learner(), "greedy"), ("ucb", Learner(), "ucb"),
                        ("prefix", IndexLearner(), "prefix"),
                        ("cold", IndexLearner(), "learned"),
                        ("fixed", IndexLearner(weights=[.65, 0.]), "learned")]}
                for k, d in targets.items()}
    procedures, scores = {}, {}
    for origin, source in sources.items():
        v1, index, shuffled = Learner(), IndexLearner(), IndexLearner()
        source.teach(v1, seed, episodes)
        source.teach(index, seed, episodes)
        source.teach(shuffled, seed, episodes, scramble=True)
        procedures[origin] = dict(index=index.weights, shuffled=shuffled.weights)
        models = dict(v1=Learner(weights=v1.weights.copy()),
                      index=IndexLearner(weights=index.weights.copy()),
                      mean_only=IndexLearner(weights=[index.weights[0], 0.]),
                      shuffled=IndexLearner(weights=shuffled.weights.copy()))
        for name, target in targets.items():
            if name != origin:
                scores[origin + "->" + name] = {
                    **controls[name], **{k: target.audit(m, seed, probes) for k, m in models.items()}}
    return dict(seed=seed, procedures=procedures, scores=scores)


def retention(args):
    sources, targets, seed, length, probes = args
    rows = []
    for order in itertools.permutations(sources):
        v1, index = Learner(), IndexLearner()
        immediate, saved, returns = {}, {}, {}
        frozen = None
        for step, name in enumerate(order + order):
            target = targets[name]
            if step >= len(order):
                copy = index.recall(name)
                if copy.weights != saved[name]:
                    raise RuntimeError("Interference in a protected procedure")
                before = immediate[name]
                later = dict(v1=target.audit(v1, seed, probes),
                             shared=target.audit(IndexLearner(weights=index.weights[:]), seed, probes),
                             guarded=target.audit(index, seed, probes),
                             recalled=target.audit(copy, seed, probes))
                if later["recalled"] != before["shared"]:
                    raise RuntimeError("Recall changed performance on frozen probes")
                returns[name] = dict(immediate=before, before_retraining=later)
                if step == 2 * len(order) - 1:
                    break
            for learner in (v1, index):
                sources[name].teach(learner, seed, length)
            index.consolidate(name)
            if frozen is None:
                frozen = IndexLearner(weights=index.weights.copy())
            if step < len(order):
                saved[name] = index.weights.copy()
                immediate[name] = dict(v1=target.audit(v1, seed, probes),
                                       shared=target.audit(index.recall(name), seed, probes),
                                       guarded=target.audit(index, seed, probes),
                                       frozen=target.audit(frozen, seed, probes))
        rows.append(dict(order=order, results=returns))
    return dict(seed=seed, orders=rows)


def summarize_transfer(runs):
    summary = {}
    for key in runs[0]["scores"]:
        rows = [r["scores"][key] for r in runs]
        means = {k: fmean(r[k] for r in rows) for k in rows[0]}
        tests = {k: paired([r["index"] - r[k] for r in rows]) for k in means if k != "index"}
        summary[key] = dict(means=means, index_minus=tests)
    return summary


def summarize_retention(runs):
    summary = {}
    for name in DOMAINS:
        rows = [order["results"][name] for r in runs for order in r["orders"]]
        summary[name] = {}
        for key in ("v1", "shared", "guarded", "recalled"):
            before = [r["immediate"]["shared" if key == "recalled" else key] for r in rows]
            after = [r["before_retraining"][key] for r in rows]
            delta = [y - x for x, y in zip(before, after, strict=True)]
            summary[name][key] = dict(immediate=fmean(before), on_return=fmean(after),
                                      mean_delta=fmean(delta), worst=min(delta),
                                      mean_loss=fmean(max(-x, 0.) for x in delta),
                                      declines=sum(x < 0 for x in delta), trials=len(delta))
        new_tasks = [order["results"][name]["immediate"] for r in runs for order in r["orders"]
                     if order["order"][0] != name]
        summary[name]["later_tasks"] = {
            key: fmean(r[key] for r in new_tasks) for key in ("shared", "guarded", "frozen")}
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--training", type=Path, default=Path("results/meta/tables"))
    parser.add_argument("--fresh", type=Path, help="Use every row in a disjoint evaluation directory")
    parser.add_argument("--retention", action="store_true")
    parser.add_argument("--seed", type=int, default=81230)
    parser.add_argument("--repeats", type=int, default=32)
    parser.add_argument("--probes", type=int, default=64)
    parser.add_argument("--episodes", type=int, help="Source episodes or block length")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    episodes = args.episodes if args.episodes is not None else (48 if args.retention else 96)
    if min(episodes, args.repeats, args.probes, args.workers) < 1 or args.workers > 32:
        parser.error("Use positive budgets and at most 32 workers")
    if any((directory / f"{k}.json").resolve() == args.output.resolve()
           for directory in (args.training, args.fresh) if directory for k in DOMAINS):
        parser.error("Cannot overwrite an input table")
    sources, targets = banks(args.training, args.fresh)
    protocol = dict(episodes=episodes, probes=args.probes, repeats=args.repeats, seed=args.seed,
                    width=WIDTH, horizon=HORIZON, external=args.fresh is not None,
                    training=[d.info() for d in sources.values()],
                    evaluation={k: dict(sha256=d.digest, rows=len(d.test)) for k, d in targets.items()})
    task, report = ((retention, summarize_retention) if args.retention
                    else (transfer, summarize_transfer))
    with ProcessPoolExecutor(args.workers) as pool:
        runs = list(pool.map(task, [(sources, targets, args.seed + i, episodes, args.probes)
                                    for i in range(args.repeats)]))
    summary = report(runs)
    data = dict(experiment=task.__name__, protocol=protocol, summary=summary, runs=runs)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    for k, v in summary.items():
        print(k, v.get("means", v))


if __name__ == "__main__":
    main()
