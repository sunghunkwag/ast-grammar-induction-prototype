"""Price whole cursor trajectories and freeze forward choices on support."""

from fractions import Fraction
from math import fsum

import numpy as np

from hiring.controls import check
from hiring.stats import _interval
from innovation.score import group, select
from specialize.score import CHARGE


PREFIX = (25, 100, 200)
GROUPS = ("exact", "clean", "private", "fixed", "adapt", "shuffle", "local", "restart")
_BASE = ("pool", "delayed", "transfer", "cold", "fresh0", "fresh14", "neutral")
_VARIANTS = ("solo", "delayed_25", "delayed_50", "delayed_75",
             "fresh14_25", "fresh14_50", "fresh14_75")
LABELS = _BASE + tuple(f"{rule}_{variant}" for rule in GROUPS for variant in _VARIANTS)

MENUS = {name: [i] for i, name in enumerate(_BASE)}
MENUS["native"] = range(7)
for i, name in enumerate(GROUPS):
    first = 7 + 7*i
    MENUS[name] = range(first, first+7)
    MENUS["solo_" + name] = [first]
MENUS["base"] = range(28)
MENUS["full"] = [*MENUS["base"], *MENUS["adapt"]]
MENUS["null"] = [*MENUS["base"], *MENUS["shuffle"]]

_GROUP_PAIRS = tuple(("adapt", rule) for rule in GROUPS if rule != "adapt") + (
    ("private", "clean"), ("private", "exact"))
PAIRS = (("full", "base"), ("full", "null"), ("base", "native"),
         ("full", "pool"), ("full", "delayed")) + tuple(
    (prefix+a, prefix+b) for prefix in ("", "solo_") for a, b in _GROUP_PAIRS)


def stats(c, h):
    """Aggregate paired support/query visits. Positive comparisons favor the first menu."""
    n = len(c)
    picks = {name: select(c, menu) for name, menu in MENUS.items()}
    raw = fsum(picks["pool"][0])
    paid = raw + n*CHARGE
    ref, expanded = picks["base"][0], picks["full"][0]
    gain = fsum(ref-expanded)
    out = dict(pool_bits=raw, paid_bits=paid, ref_bits=fsum(ref), oracle_bits=fsum(expanded),
               gain_bits=gain, opportunity_pct=100*gain/paid, raw_opportunity_pct=100*gain/raw,
               improved=int(np.count_nonzero(expanded < ref)))
    for menu, rule in (("full", "adapt"), ("null", "shuffle")):
        out[f"{menu}_{rule}_selected"] = int(np.isin(picks[menu][2], MENUS[rule]).sum())

    # The same choice, frozen on 200 support bytes, prices every query prefix.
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
    """Compute the single charged decision and descriptive paired diagnostics."""
    check(costs.shape == (16, 9, 2, 63, 3) and hashes.shape == costs.shape[:-1]
          and costs.dtype == np.float64 and hashes.dtype == np.dtype("S64"), "Incomplete panel")
    check(np.isfinite(costs).all(), "Nonfinite prices")
    increments = np.diff(costs, axis=-1, prepend=0.)
    check(np.all(increments > 0) and np.all(increments <= [3200, 9600, 12800]),
          "Bad incremental prices")

    def aggregate(c, h):
        return stats(c.reshape(-1, 2, 63, 3), h.reshape(-1, 2, 63))

    pooled = aggregate(costs, hashes)
    seeds = [aggregate(c, h) for c, h in zip(costs, hashes, strict=True)]
    homes = [aggregate(costs[:, w], hashes[:, w]) for w in range(9)]
    omit = [aggregate(np.delete(costs, w, axis=1), np.delete(hashes, w, axis=1))
            for w in range(9)]
    ci = {k: _interval([s[k] for s in seeds]) for k in pooled
          if k.endswith("_pct") or "_bpb" in k}
    distinct = sum(len(set(row)) for row in hashes.reshape(-1, 63))

    # Evaluate the gate directly on the stored binary64 prices. A single ULP
    # in one visit can affect the decision even if pooled output rounds to 2%.
    query = costs[:, :, 1, :, 2].reshape(-1, 63)
    paid = len(query)*Fraction(CHARGE) + sum(Fraction(float(x)) for x in query[:, 0])
    ref = query[:, MENUS["base"]].min(axis=1)
    expanded = query[:, MENUS["full"]].min(axis=1)
    gain = sum(Fraction(float(a))-Fraction(float(b)) for a, b in zip(ref, expanded, strict=True))

    return dict(pooled=pooled, homes=homes, paired_95=ci,
                grouped_95={k: group(v["pairs"]) for k, v in ci.items()},
                omit_ranges={k: [min(r[k] for r in omit), max(r[k] for r in omit)] for k in ci},
                distinct_within=distinct, duplicate_within=hashes.size-distinct,
                decision="implement" if 50*gain >= paid else "omit")
