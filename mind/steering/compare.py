"""Compare the update laws with the pooled control from archived records."""
from collections import Counter
import gzip
import json
from pathlib import Path
from statistics import fmean

from . import report


def load(arm):
    root = Path(__file__).resolve().parent / arm
    with gzip.open(root / "results.csv.gz", "rt") as f:
        scores, names = report.read(f)
    with gzip.open(root / "audit.jsonl.gz", "rt") as f:
        audit = [json.loads(row) for row in f]
    return scores, names, audit


def main():
    base, targets, a = load("pooled")
    new, names, b = load("rate")
    if names != targets or len(a) != 16 or len(b) != 16:
        raise ValueError("Wrong panel or number of seeds")
    counts = [Counter() for _ in report.GENERATIONS]
    for s, old, cur in zip(report.SEEDS, a, b, strict=True):
        if old["seed"] != s or cur["seed"] != s:
            raise ValueError("Seed mismatch")
        for i, (before, after) in enumerate(zip(old["visits"], cur["visits"], strict=True)):
            stats = dict(after["stats"])
            counts[i][stats.pop("law")] += 1
            if stats != before["stats"]:
                raise ValueError("Published task or controller drifted")
    checked = 0
    for key, record in base.items():
        if key[3] in ("frozen", "scratch", "swap", "core", "replay", "blend"):
            if new[key].raw != record.raw:
                raise ValueError(f"Unexpected change to a control at {key}")
            checked += 1
    print("# Effect of inheriting a trust update\n")
    print(f"All 64 published task and proposal snapshots matched. "
          f"All {checked:,} unchanged control losses matched. "
          "The extra update index costs eight program bits per recipient.\n")
    for g, count in enumerate(counts, 1):
        text = ", ".join(f"law {k} in {v} seed" + ("s" if v != 1 else "") for k, v in sorted(count.items()))
        print(f"* Generation {g} selected {text}.")
    print("\nMean savings in raw bits at 200 bytes for the rate variant against pooled. "
          "Positive favors the new update. Subtract eight bits for the difference after "
          "charging the extra byte. The comparison is exploratory.\n")
    print("| Target | Full | Reset | Ungated |")
    print("|---|---:|---:|---:|")
    for label, subset in [(t, [t]) for t in targets] + [("Mean", targets)]:
        values = []
        for name in ("full", "reset", "ungated"):
            keys = [(s, 4, t, name, 200) for t in subset for s in report.SEEDS]
            values.append(fmean(base[k].raw - new[k].raw for k in keys))
        print(f"| {label} | " + " | ".join(f"{v:+.6f}" for v in values) + " |")


if __name__ == "__main__":
    main()
