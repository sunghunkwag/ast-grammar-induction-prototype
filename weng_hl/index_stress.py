"""Interference test with a long, deliberately miscalibrated second task."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
import json
from pathlib import Path
from statistics import fmean

from .index_bench import banks
from .index_policy import IndexLearner


def shift(domain, offset):
    """Compress rewards into [0, .1] or [.9, 1] without changing their order."""
    def transform(rows):
        return tuple(dict(r, values=[offset + .1 * x for x in r["values"]]) for r in rows)

    return replace(domain, train=transform(domain.train), test=transform(domain.test))


def run(args):
    sources, targets, seed, protocol = args
    records = []
    probes = protocol["probes"]
    for source, a in sources.items():
        for pressure, b in sources.items():
            if pressure == source:
                continue
            for offset in (0., .9):
                model = IndexLearner()
                a.teach(model, seed, protocol["first_episodes"])
                model.consolidate(source)
                old = targets[source]
                initial = old.audit(model, seed, probes)
                shifted = shift(b, offset)
                shifted.teach(model, seed, protocol["second_episodes"])
                model.consolidate(pressure)
                new = shift(targets[pressure], offset)
                result = dict(source=source, subsequent=pressure, offset=offset,
                              immediate=initial, on_return={}, new_task={})
                for key, agent in (("shared", IndexLearner(weights=model.weights.copy())),
                                   ("guarded", model), ("recalled", model.recall(source))):
                    result["on_return"][key] = old.audit(agent, seed, probes)
                    if key == "recalled":
                        agent = model.recall(pressure)
                    # Convert scores back to the original units for comparison.
                    result["new_task"][key] = (new.audit(agent, seed, probes) - offset) / .1
                if initial != result["on_return"]["recalled"]:
                    raise RuntimeError("Protected inference changed")
                records.append(result)
    return dict(seed=seed, records=records)


def summarize(runs):
    report = {}
    for label, offset in (("low", 0.), ("high", .9)):
        rows = [r for run in runs for r in run["records"] if r["offset"] == offset]
        stats = {}
        for key in ("shared", "guarded", "recalled"):
            delta = [r["on_return"][key] - r["immediate"] for r in rows]
            stats[key] = dict(mean_delta=fmean(delta), mean_loss=fmean(max(0., -x) for x in delta),
                              declines=sum(x < 0 for x in delta), worst=min(delta),
                              new_task=fmean(r["new_task"][key] for r in rows))
        report[label] = dict(n=len(rows), scores=stats)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=3)
    args = parser.parse_args()
    sources, targets = banks(Path("results/meta/tables"), Path("results/meta_v2/fresh"))
    protocol = dict(first_episodes=48, second_episodes=192, probes=32, seed=89500, repeats=16,
                    training={k: d.digest for k, d in sources.items()},
                    evaluation={k: d.digest for k, d in targets.items()})
    with ProcessPoolExecutor(args.workers) as pool:
        runs = list(pool.map(run, [(sources, targets, protocol["seed"] + i, protocol)
                                    for i in range(protocol["repeats"])]))
    summary = summarize(runs)
    data = dict(protocol=protocol, summary=summary, runs=runs)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as output:
        output.write(json.dumps(data, indent=2, allow_nan=False) + "\n")
    print(summary)


if __name__ == "__main__":
    main()
