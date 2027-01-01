"""Offline scoring of the three address-fusion methods and matched controls."""

from math import isclose
from statistics import fmean

from hiring.stats import (
    ADJACENT, GENERATIONS, LENGTHS, SEEDS, WORLDS, _interval, _learning, _number,
)
from lens.stats import T_ADJ_DF15, _adjust


ARMS = ("pool", "agree", "residual", "pool_frozen", "agree_frozen", "residual_frozen",
        "recent", "shuffle", "uniform", "local", "joint", "transfer", "cold", "solo",
        "solo_blend", "solo_local")
METHODS = ARMS[:3]
REQUIRED = ARMS[6:]
PROGRAM_BITS = 3456 + 64 * 32


def _index(rows):
    cells = {}
    for i, row in enumerate(rows):
        if not isinstance(row, dict):
            raise ValueError(f"Invalid row {i}")
        s, g, w = (_number(row.get(k), k) for k in ("seed", "generation", "world"))
        arm = row.get("arm")
        if s not in SEEDS or g not in GENERATIONS or w not in WORLDS or arm not in ARMS:
            raise ValueError(f"Unexpected experimental condition in row {i}")
        key = (int(s), int(g), arm, int(w))
        if key in cells:
            raise ValueError(f"Duplicate measurement {key}")
        steps = 256 * (2304 * int(g) + 200)
        if (_number(row.get("steps"), "steps") != steps or
                _number(row.get("program_bits"), "program_bits") != PROGRAM_BITS):
            raise ValueError(f"Unmatched step or program budget {key}")
        raw = tuple(_number(row.get(k), k) for k in ("prefix25", "prefix100", "raw_bits"))
        # Enforce the 16-bit maximum loss on each newly disclosed bit.
        previous = count = 0
        for length, loss in zip(LENGTHS, raw):
            if not 0 <= loss - previous <= 128 * (length - count):
                raise ValueError(f"Inconsistent cumulative fresh loss {key}")
            previous, count = loss, length
        bill = raw[2] + PROGRAM_BITS + steps / 65536
        if not isclose(_number(row.get("charged_bits"), "charged_bits"), bill,
                       rel_tol=0, abs_tol=1e-9):
            raise ValueError(f"Incorrect charged loss {key}")
        cells[key] = tuple(loss / n for loss, n in zip(raw, LENGTHS)) + (bill / 200,)
    expected = len(SEEDS) * len(GENERATIONS) * len(ARMS) * len(WORLDS)
    if len(cells) != expected:
        raise ValueError(f"Expected {expected} unique measurements, received {len(cells)}")
    return cells


def _paired(left, right):
    """Keep both the nominal and three-method adjusted paired intervals."""
    return _adjust(_interval(x-y for x, y in zip(left, right, strict=True)))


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
        # Within each generation the charged differences equal fresh differences.
        # Subtract before averaging to keep the original within-seed pairing.
        return {
            m: {arm: _adjust(_interval(
                    fmean(cells[s, g, arm, w][2] - cells[s, g, m, w][2] for w in worlds)
                    for s in SEEDS
                )) for arm in ARMS if arm != m}
            for m in METHODS
        }

    return dict(arms=arms, minus=contrasts(WORLDS),
                by_world={str(w): contrasts((w,)) for w in WORLDS})


def _decision(method, learning, final):
    own = learning[method]
    checks = dict(
        same_twelve_seeds=own["qualifying_count"] >= 12,
        aggregate_positive=own["aggregate_positive"],
        aggregate_nonshrinking=own["aggregate_nonshrinking"],
        positive_intervals=own["positive_intervals"],
        positive_intervals_adj=all(own["savings"][f"{a}->{b}"]["lower_adj"] > 0
                                   for a, b in ADJACENT),
    )
    for arm in REQUIRED:
        checks[f"g4_beats_{arm}"] = final[arm]["lower"] > 0
        checks[f"g4_beats_{arm}_adj"] = final[arm]["lower_adj"] > 0
    differences = {
        arm: {label: _paired(gain["pairs"], learning[arm]["savings"][label]["pairs"])
              for label, gain in own["savings"].items()}
        for arm in ARMS if arm != method
    }
    return dict(checks=checks, wall_pass=all(checks.values()), required=list(REQUIRED),
                savings_minus=differences)


def analyze(rows):
    """Validate numeric or CSV records and return JSON-safe results in seed order."""
    cells = _index(rows)
    learning = {}
    for arm in ARMS:
        costs = {str(g): [fmean(fmean(cells[s, g, arm, w][:3]) for w in WORLDS) for s in SEEDS]
                 for g in GENERATIONS}
        summary = _learning(costs)
        summary["savings"] = {k: _adjust(v) for k, v in summary["savings"].items()}
        learning[arm] = summary
    generations = {str(g): _generation(cells, g, learning) for g in GENERATIONS}
    methods = {m: _decision(m, learning, generations["4"]["minus"][m]) for m in METHODS}
    qualified = [m for m in METHODS if methods[m]["wall_pass"]]
    return dict(
        seeds=list(SEEDS), generations=generations, learning=learning, methods=methods,
        qualified=qualified, wall_pass=bool(qualified),
        method={
            "units": "Bits per fresh byte. Lower cost is better.",
            "learning": "Average raw rates at 25, 100 and 200 bytes equally, then average six worlds per seed.",
            "savings": "Earlier minus later learning cost. Savings_minus compares method savings minus other savings.",
            "minus": "Other arm minus method at 200 bytes. Identical validated tariffs cancel.",
            "intervals": "Two-sided paired Student intervals over 16 seed means with 15 degrees of freedom.",
            "confidence": .95, "confidence_adj": 1-.05/3, "critical_adj": T_ADJ_DF15,
            "adjustment": "Bonferroni across three methods. A method must pass every required comparison and gain.",
            "scope": "Fixed development worlds. By-world contrasts are descriptive. Prefixes overlap.",
        },
    )
