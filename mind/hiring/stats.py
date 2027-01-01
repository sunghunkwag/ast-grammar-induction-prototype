"""Offline paired scoring for the four-generation hiring development study.

All costs are bits per byte. Every list of paired measurements follows SEEDS.
The scoring function reads no files and has no access to any learner.
"""

from math import isclose, isfinite, sqrt
from statistics import fmean, stdev


SEEDS = tuple(range(1, 17))
WORLDS = tuple(range(9, 15))
GENERATIONS = (1, 2, 3, 4)
ARMS = ("full", "legacy", "local", "frozen", "rule_only", "cold", "solo")
LENGTHS = (25, 100, 200)
ADJACENT = ((1, 2), (2, 3), (3, 4))
TRANSITIONS = ADJACENT + ((1, 4),)
T_975_DF15 = 2.131449545559323


def _number(value, field):
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        raise ValueError(f"Invalid number in {field}")
    try:
        x = float(value)
    except (OverflowError, ValueError) as error:
        raise ValueError(f"Invalid number in {field}") from error
    if not isfinite(x):
        raise ValueError(f"Nonfinite number in {field}")
    return x


def _index(rows):
    """Map each expected cell to its three raw rates and final charged rate."""
    cells = {}
    for i, row in enumerate(rows):
        if not isinstance(row, dict):
            raise ValueError(f"Invalid row {i}")
        seed, g, w = (_number(row.get(k), k) for k in ("seed", "generation", "world"))
        arm = row.get("arm")
        if seed not in SEEDS or g not in GENERATIONS or w not in WORLDS or arm not in ARMS:
            raise ValueError(f"Unexpected experimental condition in row {i}")
        key = (int(seed), int(g), arm, int(w))
        if key in cells:
            raise ValueError(f"Duplicate measurement {key}")
        steps = 128 * (2304 * int(g) + 200)
        if (_number(row.get("steps"), "steps") != steps or
                _number(row.get("program_bits"), "program_bits") != 1536):
            raise ValueError(f"Unmatched step or program budget {key}")
        raw = tuple(_number(row.get(k), k) for k in ("prefix25", "prefix100", "raw_bits"))
        # At a minimum probability of 1/65536, a fresh bit costs at most 16 bits.
        for count, increment in zip((25, 75, 100), (raw[0], raw[1]-raw[0], raw[2]-raw[1])):
            if not 0 <= increment <= count * 128:
                raise ValueError(f"Inconsistent cumulative fresh loss {key}")
        bill = raw[2] + 1536 + steps / 65536
        if not isclose(_number(row.get("charged_bits"), "charged_bits"), bill,
                       rel_tol=0, abs_tol=1e-9):
            raise ValueError(f"Incorrect charged loss {key}")
        cells[key] = tuple(x / n for x, n in zip(raw, LENGTHS)) + (bill / 200,)
    expected = len(SEEDS) * len(GENERATIONS) * len(ARMS) * len(WORLDS)
    if len(cells) != expected:
        raise ValueError(f"Expected {expected} unique measurements, received {len(cells)}")
    return cells


def _interval(values):
    pairs = list(values)
    if len(pairs) != len(SEEDS) or not all(map(isfinite, pairs)):
        raise ValueError("Expected 16 finite paired seed measurements")
    center = fmean(pairs)
    half = T_975_DF15 * stdev(pairs) / sqrt(len(pairs))
    return dict(mean=center, lower=center-half, upper=center+half,
                wins=sum(x > 0 for x in pairs), ties=pairs.count(0), pairs=pairs)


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
        # Within a generation the validated tariff is identical on both sides.
        # Subtract the unrounded fresh losses before adding any common offset.
        return _interval(fmean(cells[s, g, arm, w][2] - cells[s, g, "full", w][2]
                               for w in worlds) for s in SEEDS)

    return dict(arms=arms,
                minus_full={a: contrast(a, WORLDS) for a in ARMS if a != "full"},
                by_world={str(w): {a: contrast(a, (w,)) for a in ("legacy", "solo")}
                          for w in WORLDS})


def _learning(costs):
    savings = {f"{a}->{b}": _interval(x - y for x, y in zip(costs[str(a)], costs[str(b)]))
               for a, b in TRANSITIONS}
    consecutive = [savings[f"{a}->{b}"] for a, b in ADJACENT]
    # Keep all three inequalities inside the same training seed. Independent
    # per-transition win counts cannot establish this joint property.
    seed_gains = zip(*(v["pairs"] for v in consecutive))
    qualifying = [s for s, (x, y, z) in zip(SEEDS, seed_gains) if 0 < x <= y <= z]
    means = [v["mean"] for v in consecutive]
    return dict(cost_by_generation=costs, savings=savings, qualifying_seeds=qualifying,
                qualifying_count=len(qualifying),
                aggregate_nonshrinking=means[0] <= means[1] <= means[2],
                aggregate_positive=min(means) > 0,
                positive_intervals=all(v["lower"] > 0 for v in consecutive))


def analyze(rows):
    """Return JSON-safe measurements and the preregistered development decision.

    The input may contain numeric CSV strings. Every comparison requires exactly
    one observation for each seed, generation, arm and development world.
    """
    cells = _index(rows)
    costs = {
        arm: {str(g): [fmean(fmean(cells[s, g, arm, w][:3]) for w in WORLDS) for s in SEEDS]
              for g in GENERATIONS}
        for arm in ARMS
    }
    generations = {str(g): _generation(cells, g, costs) for g in GENERATIONS}
    learning = {arm: _learning(costs[arm]) for arm in ARMS}
    full = learning["full"]
    legacy = learning["legacy"]["savings"]
    differences = {
        label: _interval(x - y for x, y in zip(values["pairs"], legacy[label]["pairs"]))
        for label, values in full["savings"].items()
    }
    checks = dict(same_twelve_seeds=full["qualifying_count"] >= 12,
                  aggregate_positive=full["aggregate_positive"],
                  aggregate_nonshrinking=full["aggregate_nonshrinking"],
                  positive_intervals=full["positive_intervals"])
    for arm in ("legacy", "local", "cold", "solo"):
        checks[f"g4_beats_{arm}"] = generations["4"]["minus_full"][arm]["lower"] > 0
    return dict(
        seeds=list(SEEDS), generations=generations, learning=learning,
        full_minus_legacy=differences, checks=checks, wall_pass=all(checks.values()),
        method={
            "units": "Bits per fresh byte. Lower cost is better.",
            "learning": "Average raw rates at 25, 100 and 200 bytes equally, then average six worlds per seed.",
            "savings": "Earlier cost minus later cost. Positive full_minus_legacy means full saved more.",
            "minus_full": "Control minus full at 200 bytes. Identical validated tariffs cancel.",
            "intervals": "Two-sided 95% paired Student intervals over 16 seed means, 15 degrees of freedom.",
            "scope": "Fixed development worlds. Prefixes overlap and do not increase the sample size.",
        },
    )
