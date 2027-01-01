"""Paired development costs and qualification tests for the coupled readouts."""

from math import isclose
from statistics import fmean

from hiring.stats import (
    ADJACENT, GENERATIONS, LENGTHS, SEEDS, WORLDS, _interval, _learning, _number,
)
from lens.stats import T_ADJ_DF15, _adjust


PROGRAM_BITS = 5504 + 289 * 32
METHODS = ("ada", "norm", "shrink")
COMMON = ("pool", "joint", "transfer", "cold", "solo", "solo_blend", "solo_local")
SUFFIXES = ("", "_self", "_delay", "_reset", "_frozen")
ARMS = (COMMON + tuple(m + suffix for m in METHODS for suffix in SUFFIXES)
        + tuple("solo_" + m for m in METHODS))
REQUIRED = {m: COMMON + (m+"_self", m+"_delay", m+"_reset", "solo_"+m) for m in METHODS}


def _index(rows):
    """Validate the entire matched panel before computing any comparisons."""
    cells = {}
    for i, row in enumerate(rows):
        if not isinstance(row, dict):
            raise ValueError(f"Invalid row {i}")
        seed, g, w = (_number(row.get(k), k) for k in ("seed", "generation", "world"))
        arm = row.get("arm")
        if seed not in SEEDS or g not in GENERATIONS or w not in WORLDS or arm not in ARMS:
            raise ValueError(f"Unknown experimental condition in row {i}")
        key = (int(seed), int(g), arm, int(w))
        if key in cells:
            raise ValueError(f"Duplicate visit {key}")
        steps = 256 * (2304 * int(g) + 200)
        if (_number(row.get("steps"), "steps") != steps or
                _number(row.get("program_bits"), "program_bits") != PROGRAM_BITS):
            raise ValueError(f"Unmatched step or program budget {key}")
        raw = tuple(_number(row.get(k), k) for k in ("prefix25", "prefix100", "raw_bits"))
        # Each new bit can contribute at most 16 bits of quantized log loss.
        previous = length = 0
        for n, loss in zip(LENGTHS, raw):
            if not 0 <= loss - previous <= 128 * (n - length):
                raise ValueError(f"Inconsistent cumulative loss {key}")
            previous, length = loss, n
        charged = raw[-1] + PROGRAM_BITS + steps / 65536
        if not isclose(_number(row.get("charged_bits"), "charged_bits"), charged,
                       rel_tol=0, abs_tol=1e-9):
            raise ValueError(f"Incorrect charged loss {key}")
        cells[key] = tuple(v / n for v, n in zip(raw, LENGTHS)) + (charged / 200,)
    count = len(SEEDS) * len(GENERATIONS) * len(WORLDS) * len(ARMS)
    if len(cells) != count:
        raise ValueError(f"Expected {count} unique visits, received {len(cells)}")
    return cells


def _paired(values):
    return _adjust(_interval(values))


def _age(cells, arm):
    costs = {str(g): [fmean(fmean(cells[s, g, arm, w][:3]) for w in WORLDS) for s in SEEDS]
             for g in GENERATIONS}
    result = _learning(costs)
    result["savings"] = {label: _adjust(gain) for label, gain in result["savings"].items()}
    return result


def _generation(cells, g, learning):
    arms = {}
    for arm in ARMS:
        panel = [cells[s, g, arm, w] for s in SEEDS for w in WORLDS]
        arms[arm] = dict(
            raw_bpb={str(n): fmean(row[j] for row in panel) for j, n in enumerate(LENGTHS)},
            charged_bpb=fmean(row[3] for row in panel),
            learning_cost=fmean(learning[arm]["cost_by_generation"][str(g)]),
        )

    def contrasts(worlds):
        # The matched tariffs cancel. Pair the unrounded 200-byte rates in
        # each world, then take one average per seed before computing intervals.
        return {
            m: {arm: _paired(
                fmean(cells[s, g, arm, w][2] - cells[s, g, m, w][2] for w in worlds)
                for s in SEEDS
            ) for arm in ARMS if arm != m}
            for m in METHODS
        }

    return dict(arms=arms, minus=contrasts(WORLDS),
                by_world={str(w): contrasts((w,)) for w in WORLDS})


def _decision(m, learning, final):
    own = learning[m]
    checks = dict(
        same_twelve_seeds=own["qualifying_count"] >= 12,
        aggregate_positive=own["aggregate_positive"],
        aggregate_nonshrinking=own["aggregate_nonshrinking"],
        positive_intervals=own["positive_intervals"],
        positive_intervals_adj=all(own["savings"][f"{a}->{b}"]["lower_adj"] > 0
                                   for a, b in ADJACENT),
    )
    for control in REQUIRED[m]:
        checks[f"g4_beats_{control}"] = final[control]["lower"] > 0
        checks[f"g4_beats_{control}_adj"] = final[control]["lower_adj"] > 0
    differences = {}
    for arm in ARMS:
        if arm != m:
            other = learning[arm]["savings"]
            differences[arm] = {
                label: _paired(x-y for x, y in zip(gain["pairs"], other[label]["pairs"], strict=True))
                for label, gain in own["savings"].items()
            }
    return dict(checks=checks, required=list(REQUIRED[m]), wall_pass=all(checks.values()),
                savings_minus=differences)


def analyze(rows):
    """Return JSON-safe summaries from numeric records or CSV dictionaries."""
    cells = _index(rows)
    learning = {arm: _age(cells, arm) for arm in ARMS}
    generations = {str(g): _generation(cells, g, learning) for g in GENERATIONS}
    methods = {m: _decision(m, learning, generations["4"]["minus"][m]) for m in METHODS}
    qualified = [m for m in METHODS if methods[m]["wall_pass"]]
    return dict(
        seeds=list(SEEDS), generations=generations, learning=learning, methods=methods,
        qualified=qualified, wall_pass=bool(qualified),
        method={
            "units": "Bits per fresh byte. Lower costs are better.",
            "learning": "Weight the 25, 100 and 200 byte raw rates equally, then average six worlds per seed.",
            "savings": "Earlier cost minus later cost. Savings_minus subtracts the other arm's savings.",
            "minus": "Other arm minus method at 200 bytes. The matched tariffs cancel.",
            "intervals": "Two-sided paired Student intervals over 16 seed means with 15 degrees of freedom.",
            "confidence": .95, "confidence_adj": 1-.05/3, "critical_adj": T_ADJ_DF15,
            "adjustment": "Bonferroni across three methods. All required comparisons must pass.",
            "scope": "Fixed development worlds. Frozen controls and by-world contrasts are descriptive.",
        },
    )
