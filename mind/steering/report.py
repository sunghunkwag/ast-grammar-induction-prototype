"""Audit the complete pilot CSV and regenerate the English results from it."""
import argparse
import csv
from itertools import product
from math import fsum, isfinite, sqrt
import re
from statistics import stdev
from typing import NamedTuple

from scipy.special import stdtrit

SEEDS = range(1, 17)
GENERATIONS = range(1, 5)
PREFIXES = (25, 100, 200)
ARMS = ("full", "scratch", "frozen", "swap", "reset", "core", "replay", "blend", "ungated")
FIELDS = "seed generation target arm prefix raw_bits program_bits steps".split()
FAMILY = len(ARMS) - 1 + 1 + len(GENERATIONS) - 1
CRITICAL = float(stdtrit(len(SEEDS) - 1, 1 - 0.05 / FAMILY))


class Score(NamedTuple):
    raw: float
    program: int
    steps: int

    @property
    def charged(self):
        return self.raw + self.program + self.steps / 65536


def read(stream):
    rows = csv.DictReader(stream)
    header = rows.fieldnames or []
    if len(set(header)) != len(header) or not set(FIELDS) <= set(header):
        raise ValueError("Invalid CSV header")
    data, names = {}, set()
    for row in rows:
        try:
            if None in row or None in row.values():
                raise ValueError("Wrong number of fields")
            s, g, p = (int(row[k]) for k in ("seed", "generation", "prefix"))
            t, a = row["target"], row["arm"]
            key = s, g, t, a, p
            if s not in SEEDS or g not in GENERATIONS or p not in PREFIXES or a not in ARMS:
                raise ValueError(f"Unknown condition {key}")
            if not re.fullmatch(r"[A-Za-z0-9_.-]+", t):
                raise ValueError("Invalid target name")
            if key in data:
                raise ValueError(f"Duplicate {key}")
            score = Score(float(row["raw_bits"]), int(row["program_bits"]), int(row["steps"]))
            if min(score) < 0 or not isfinite(score.charged):
                raise ValueError(f"Invalid loss or counter for {key}")
            data[key] = score
            names.add(t)
        except (ValueError, OverflowError) as exc:
            raise ValueError(f"Line {rows.line_num} failed. {exc}") from exc
    if len(names) != 6:
        raise ValueError("Expected six targets")
    targets = sorted(names)
    for condition in product(SEEDS, GENERATIONS, targets, ARMS):
        previous = Score(0., 0, 0)
        for p in PREFIXES:
            key = (*condition, p)
            if key not in data:
                raise ValueError(f"Missing {key}")
            current = data[key]
            if any(x < y for x, y in zip(current, previous)):
                raise ValueError(f"Decreasing cumulative value at {key}")
            previous = current
    return data, targets


def mean(xs):
    xs = list(xs)
    return fsum(xs) / len(xs)


def contrast(differences):
    """Input contains one paired difference per seed, averaged over targets."""
    avg = mean(differences)
    return avg, avg - CRITICAL * stdev(differences) / sqrt(len(differences))


def rising(gains):
    x, y, z = gains
    return 0 < x <= y <= z


def wall(curves):
    """Evaluate the intersection on complete trajectories of individual seeds."""
    gains = [[x - y for x, y in zip(row, row[1:])] for row in curves]
    counts = sum(map(rising, gains))
    steps = [contrast(col) for col in zip(*gains)]
    aggregate = rising([m for m, _ in steps])
    return counts, steps, aggregate


def render(data, targets):
    def pool(arm, gen=4, prefix=200, field="charged", seeds=SEEDS, worlds=targets):
        return mean(getattr(data[s, gen, t, arm, prefix], field) for s in seeds for t in worlds)

    def paired(control, method):
        return contrast([mean(data[s, 4, t, control, 200].charged -
                              data[s, 4, t, method, 200].charged for t in targets)
                         for s in SEEDS])

    curves = [[pool("full", g, seeds=[s]) for g in GENERATIONS] for s in SEEDS]
    count, transitions, aggregate = wall(curves)
    comparisons = [(f"{a} minus full", *paired(a, "full")) for a in ARMS[1:]]
    comparisons.append(("scratch minus reset", *paired("scratch", "reset")))
    intervals = all(lo > 0 for _, lo in transitions)
    passes = count >= 12 and aggregate and intervals
    controls = all(lo > 0 for _, _, lo in comparisons)
    yes = lambda ok: "pass" if ok else "fail"
    text = [
        "# Public pilot results",
        "",
        f"Charged growth wall **{yes(passes)}**. Paired endpoint controls **{yes(controls)}**. "
        f"Overall pilot criterion **{yes(passes and controls)}**.",
        "",
        f"{count}/16 seeds achieved three positive nonshrinking charged savings at 200 bytes. "
        f"The minimum is 12. Mean shape **{yes(aggregate)}**. Three positive lower limits **{yes(intervals)}**.",
        "",
        "Each seed contributes one mean across six fixed public targets. The intervals describe seed variation "
        "on this panel only. A pass would still require fresh independent confirmation.",
        "",
        "## Generation 4 at 200 bytes",
        "",
        "Lower cumulative loss wins. Charged bits equal raw bits plus program bits plus steps divided by 65,536.",
        "",
        "| Arm | Raw bits | Charged bits |",
        "|---|---:|---:|",
    ]
    for arm in ARMS:
        text.append(f"| {arm} | {pool(arm, field='raw'):.5f} | {pool(arm):.5f} |")
    text += [
        "",
        "## Paired savings",
        "",
        f"Positive favors the second condition. Simultaneous one-sided 95% Bonferroni lower bounds "
        f"cover {FAMILY} charged contrasts with 15 degrees of freedom (critical t = {CRITICAL:.5f}). "
        "The last three compare consecutive generations of full.",
        "",
        "| Comparison | Mean bits saved | Lower bound |",
        "|---|---:|---:|",
    ]
    for label, avg, lower in comparisons:
        text.append(f"| {label} | {avg:+.6f} | {lower:+.6f} |")
    for i, (avg, lower) in enumerate(transitions, 1):
        text.append(f"| G{i} minus G{i+1} | {avg:+.6f} | {lower:+.6f} |")
    text += [
        "",
        f"The learned improver faces its frozen counterpart with the transferred task "
        f"(swap minus full, **{yes(comparisons[2][2] > 0)}**) and with the initial task "
        f"(scratch minus reset, **{yes(comparisons[-1][2] > 0)}**). Each check requires a positive lower bound.",
        "",
        "## Target breakdown",
        "",
        "Descriptive generation 4 charged savings at 200 bytes. Positive favors full.",
        "",
        "| Target | " + " | ".join(ARMS[1:]) + " |",
        "|---|" + "---:|" * (len(ARMS) - 1),
    ]
    for t in targets:
        ref = pool("full", worlds=[t])
        text.append(f"| {t} | " + " | ".join(f"{pool(a, worlds=[t])-ref:+.4f}" for a in ARMS[1:]) + " |")
    text += [
        "",
        "## Full learner trajectory",
        "",
        "Each cell gives mean cumulative raw / charged bits. Prefixes overlap.",
        "",
        "| Generation | 25 bytes | 100 bytes | 200 bytes |",
        "|---|---:|---:|---:|",
    ]
    for g in GENERATIONS:
        text.append(f"| {g} | " + " | ".join(
            f"{pool('full', g, p, 'raw'):.4f} / {pool('full', g, p):.4f}" for p in PREFIXES) + " |")
    raw = [[mean(pool("full", g, p, "raw", [s]) / p for p in PREFIXES)
            for g in GENERATIONS] for s in SEEDS]
    n, steps, shape = wall(raw)
    text += [
        "",
        f"The separate three-prefix raw diagnostic averages each prefix's bits per byte equally. "
        f"{n}/16 seeds met the shape requirement. Aggregate shape **{yes(shape)}**. "
        "Mean adjacent savings in bits per byte were " + ", ".join(f"{m:+.7f}" for m, _ in steps) + ".",
        "",
        "## Cumulative spend",
        "",
        "Program bits / steps for one target. Ranges give minima and maxima across seeds and targets. "
        "Arms with identical ranges are grouped.",
        "",
        "| Arms | Generation | 25 bytes | 100 bytes | 200 bytes |",
        "|---|---:|---:|---:|---:|",
    ]

    def span(values):
        lo, hi = min(values), max(values)
        return str(lo) if lo == hi else f"{lo}–{hi}"

    for g in GENERATIONS:
        groups = {}
        for a in ARMS:
            cells = []
            for p in PREFIXES:
                scores = [data[s, g, t, a, p] for s, t in product(SEEDS, targets)]
                cells.append(span([r.program for r in scores]) + " / " + span([r.steps for r in scores]))
            groups.setdefault(tuple(cells), []).append(a)
        for cells, arms in groups.items():
            label = "all" if len(arms) == len(ARMS) else ", ".join(arms)
            text.append(f"| {label} | {g} | " + " | ".join(cells) + " |")
    return "\n".join(text)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", type=argparse.FileType("r", encoding="utf-8"))
    with parser.parse_args().csv_file as infile:
        print(render(*read(infile)))
