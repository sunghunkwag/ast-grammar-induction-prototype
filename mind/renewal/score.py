"""Separate the unrestricted reset bound from feasible choices made on support."""

from fractions import Fraction
from math import fsum

import numpy as np

from hiring.controls import check
from hiring.stats import _interval
from innovation.score import group, select
from specialize.score import CHARGE


PREFIX = (25, 100, 200)
GROUPS = ("never", "every", "four", "sixteen", "constant", "private",
          "adapt", "fixed", "shuffle", "local")
_BASE = ("pool", "delayed", "transfer", "cold", "fresh0", "fresh14", "neutral")
_VARIANTS = ("solo", "delayed", "fresh14")
LABELS = _BASE + tuple(f"{rule}_{variant}" for rule in (*GROUPS, "hindsight")
                       for variant in _VARIANTS)

# These menus contain only forecasts available before disclosure. The hindsight
# paths are used separately for the implementation decision.
MENUS = {name: [i] for i, name in enumerate(_BASE)}
MENUS["native"] = range(7)
for i, name in enumerate(GROUPS):
    first = 7 + 3*i
    MENUS[name] = range(first, first+3)
    MENUS["solo_" + name] = [first]
MENUS["base"] = range(25)
MENUS["full"] = [*MENUS["base"], *MENUS["adapt"]]
MENUS["null"] = [*MENUS["base"], *MENUS["shuffle"]]

_GROUP_PAIRS = tuple(("adapt", rule) for rule in GROUPS if rule != "adapt") + (
    ("private", "never"), ("private", "constant"))
PAIRS = (("full", "base"), ("full", "null"), ("base", "native"),
         ("full", "pool"), ("full", "delayed")) + tuple(
    (prefix+a, prefix+b) for prefix in ("", "solo_") for a, b in _GROUP_PAIRS)


def _bound(query):
    """Whole-query endpoint losses in visit-by-column order."""
    ref = query[:, MENUS["base"]].min(axis=1)
    return ref, np.minimum(ref, query[:, 37:40].min(axis=1))


def stats(c, h):
    """Aggregate support/query pairs. Positive savings favor the first menu."""
    n = len(c)
    picks = {name: select(c, menu) for name, menu in MENUS.items()}
    raw = fsum(picks["pool"][0])
    paid = raw + n*CHARGE
    ref, expanded = _bound(c[:, 1, :, 2])
    gain = fsum(ref-expanded)
    out = dict(pool_bits=raw, paid_bits=paid, ref_bits=fsum(ref), oracle_bits=fsum(expanded),
               gain_bits=gain, opportunity_pct=100*gain/paid, raw_opportunity_pct=100*gain/raw,
               improved=int(np.count_nonzero(expanded < ref)))
    for menu, rule in (("full", "adapt"), ("null", "shuffle")):
        out[f"{menu}_{rule}_selected"] = int(np.isin(picks[menu][2], MENUS[rule]).sum())

    # The same choice, frozen on 200 support bytes, prices all query prefixes.
    index = np.arange(n)
    chosen = {}
    for name, (_, costs, columns) in picks.items():
        chosen[name] = h[index, 1, columns]
        for j, size in enumerate(PREFIX):
            out[f"{name}_bpb{size}"] = fsum(costs[:, j])/(n*size)
    for a, b in PAIRS:
        out[f"oracle_{a}_vs_{b}_pct"] = 100*fsum(picks[b][0]-picks[a][0])/paid
        out[f"forward_{a}_vs_{b}_pct"] = 100*fsum(picks[b][1][:, 2]-picks[a][1][:, 2])/paid
        out[f"{a}_changed_{b}"] = int(np.count_nonzero(chosen[a] != chosen[b]))
    return out


def summarize(costs, hashes):
    """Exact implementation decision and descriptive seed, panel and home contrasts."""
    check(costs.shape == (16, 9, 2, 40, 3) and hashes.shape == costs.shape[:-1]
          and costs.dtype == np.float64 and hashes.dtype == np.dtype("S64"), "Incomplete panel")
    check(np.isfinite(costs).all(), "Nonfinite prices")
    increments = np.diff(costs, axis=-1, prepend=0.)
    check(np.all(increments > 0) and np.all(increments <= [3200, 9600, 12800]),
          "Bad incremental prices")
    # The segmentation is optimized for the endpoint only. An earlier prefix
    # of its reconstructed path can legitimately lose to a causal schedule.
    schedules = costs[..., 7:37, 2].reshape(-1, 10, 3)
    optimum = costs[..., 37:, 2].reshape(-1, 1, 3)
    check(np.all(optimum <= schedules + 1e-7), "Schedule beats its hindsight optimum")

    def aggregate(c, h):
        return stats(c.reshape(-1, 2, 40, 3), h.reshape(-1, 2, 40))

    pooled = aggregate(costs, hashes)
    seeds = [aggregate(c, h) for c, h in zip(costs, hashes, strict=True)]
    homes = [aggregate(costs[:, w], hashes[:, w]) for w in range(9)]
    omit = [aggregate(np.delete(costs, w, axis=1), np.delete(hashes, w, axis=1))
            for w in range(9)]
    ci = {k: _interval([s[k] for s in seeds]) for k in pooled
          if k.endswith("_pct") or "_bpb" in k}
    distinct = sum(len(set(row)) for row in hashes.reshape(-1, 40))
    causal = sum(len(set(row[:37])) for row in hashes.reshape(-1, 40))

    # Exact binary64 comparison. The tolerance above never enters eligibility.
    query = costs[:, :, 1, :, 2].reshape(-1, 40)
    paid = len(query)*Fraction(CHARGE) + sum(Fraction(float(x)) for x in query[:, 0])
    ref, expanded = _bound(query)
    gain = sum(Fraction(float(a))-Fraction(float(b)) for a, b in zip(ref, expanded, strict=True))
    return dict(pooled=pooled, homes=homes, paired_95=ci,
                grouped_95={k: group(v["pairs"]) for k, v in ci.items()},
                omit_ranges={k: [min(r[k] for r in omit), max(r[k] for r in omit)] for k in ci},
                distinct_within=distinct, duplicate_within=hashes.size-distinct,
                distinct_causal=causal, duplicate_causal=hashes[..., :37].size-causal,
                decision="implement" if 50*gain >= paid else "omit")
