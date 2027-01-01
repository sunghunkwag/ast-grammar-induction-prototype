"""Paired four-generation trust accounting, independent of learner and data I/O."""

from math import isclose
from statistics import fmean

from hiring.stats import GENERATIONS, LENGTHS, SEEDS, WORLDS, _interval, _learning, _number


ARMS = ("joint", "errors", "disagreement", "intercept", "fresh", "frozen",
        "half", "transfer", "cold", "solo", "solo_blend")
BY_WORLD = ("transfer", "solo_blend", "solo")
REQUIRED = ("transfer", "cold", "fresh", "solo", "solo_blend", "errors", "disagreement")
PROGRAM_BITS = 2 * 1536 + 12 * 32


def _index(rows):
    """Check the complete matched design and return three raw and one charged rate."""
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
        # Every fresh bit costs at most 16 bits under the quantized protocol.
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


def _generation(cells, g, costs):
    arms = {}
    for arm in ARMS:
        panel = [cells[s, g, arm, w] for s in SEEDS for w in WORLDS]
        arms[arm] = dict(
            raw_bpb={str(n): fmean(row[j] for row in panel) for j, n in enumerate(LENGTHS)},
            charged_bpb=fmean(row[3] for row in panel),
            learning_cost=fmean(costs[arm][str(g)]),
        )

    def contrast(arm, worlds):
        # Common tariffs cancel at fixed generation. Keep the pairing inside each seed.
        return _interval(fmean(cells[s, g, arm, w][2] - cells[s, g, "joint", w][2]
                               for w in worlds) for s in SEEDS)

    return dict(arms=arms,
                minus_joint={a: contrast(a, WORLDS) for a in ARMS if a != "joint"},
                by_world={str(w): {a: contrast(a, (w,)) for a in BY_WORLD} for w in WORLDS})


def analyze(rows):
    """Return a JSON-safe trust development decision for numeric or CSV records.

    All paired vectors follow SEEDS. The hiring study's interval and learning
    helpers preserve its Student cutoff and joint within-seed inequalities.
    """
    cells = _index(rows)
    costs = {
        arm: {str(g): [fmean(fmean(cells[s, g, arm, w][:3]) for w in WORLDS) for s in SEEDS]
              for g in GENERATIONS}
        for arm in ARMS
    }
    generations = {str(g): _generation(cells, g, costs) for g in GENERATIONS}
    learning = {arm: _learning(costs[arm]) for arm in ARMS}
    joint = learning["joint"]
    transfer = learning["transfer"]["savings"]
    differences = {
        label: _interval(x - y for x, y in zip(values["pairs"], transfer[label]["pairs"]))
        for label, values in joint["savings"].items()
    }
    checks = dict(same_twelve_seeds=joint["qualifying_count"] >= 12,
                  aggregate_positive=joint["aggregate_positive"],
                  aggregate_nonshrinking=joint["aggregate_nonshrinking"],
                  positive_intervals=joint["positive_intervals"])
    for arm in REQUIRED:
        checks[f"g4_beats_{arm}"] = generations["4"]["minus_joint"][arm]["lower"] > 0
    return dict(
        seeds=list(SEEDS), generations=generations, learning=learning,
        joint_minus_transfer=differences, checks=checks, wall_pass=all(checks.values()),
        method={
            "units": "Bits per fresh byte. Lower cost is better.",
            "learning": "Average raw rates at 25, 100 and 200 bytes equally, then average six worlds per seed.",
            "savings": "Earlier cost minus later cost. Positive joint_minus_transfer means joint saved more.",
            "minus_joint": "Control minus joint at 200 bytes. Identical validated tariffs cancel.",
            "intervals": "Two-sided 95% paired Student intervals over 16 seed means, 15 degrees of freedom.",
            "scope": "Fixed development worlds. Prefixes overlap and do not increase the sample size.",
        },
    )
