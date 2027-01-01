"""Compare registered fitted program priors separately from forward choices."""

from fractions import Fraction
from math import fsum

import numpy as np

from hiring.controls import check
from hiring.stats import _interval
from innovation.score import group, select
from specialize.score import CHARGE


PREFIX = (25, 100, 200)
GROUPS = ("beta", "change", "uniform", "private", "adapt", "shuffle", "local", "frozen", "reduced")
_BASE = ("pool", "delayed", "transfer", "cold", "fresh0", "fresh14", "neutral")
LABELS = _BASE + tuple(f"{rule}_{depth}" for rule in (*GROUPS, "hindsight")
                       for depth in (2, 5, 8))

# Every forward menu excludes the three diagnostic hindsight fits. The restricted
# menus keep 1/2 as a common prior and remove all six native columns.
MENUS = {name: [i] for i, name in enumerate(_BASE)}
MENUS["native"] = range(7)
for i, name in enumerate(GROUPS):
    first = 7+3*i
    MENUS[name] = range(first, first+3)
for prefix, first in (("", 0), ("restricted_", 6)):
    base = list(range(first, 19))
    MENUS[prefix+"base"] = base
    MENUS[prefix+"full"] = [*base, *MENUS["adapt"]]
    MENUS[prefix+"null"] = [*base, *MENUS["shuffle"]]

PAIRS = (("full", "base"), ("full", "null"), ("restricted_full", "restricted_base"),
         ("restricted_full", "restricted_null"), ("base", "native"),
         ("full", "pool"), ("full", "delayed"), ("adapt", "native"),
         ("change", "beta"), ("uniform", "beta"), ("uniform", "change"),
         ("private", "uniform"), ("private", "change"), ("reduced", "change")) + tuple(
    ("adapt", k) for k in GROUPS if k != "adapt")


def _bound(query):
    """Include both foreign and hindsight fits with free fallback to the reference."""
    ref = query[:, MENUS["base"]].min(axis=1)
    # The fitted prior is an approximate optimizer and can lose to the foreign
    # prior. The concavity diagnostic is never a candidate in this decision.
    feasible = query[:, MENUS["full"]].min(axis=1)
    return ref, np.minimum(feasible, query[:, 34:37].min(axis=1))


def stats(c, h):
    """Aggregate paired visits. Positive savings favor the first menu."""
    n = len(c)
    picks = {name: select(c, menu) for name, menu in MENUS.items()}
    raw = fsum(picks["pool"][0])
    paid = raw + n*CHARGE
    ref, expanded = _bound(c[:, 1, :, 2])
    gain = fsum(ref-expanded)
    out = dict(pool_bits=raw, paid_bits=paid, ref_bits=fsum(ref), oracle_bits=fsum(expanded),
               gain_bits=gain, opportunity_pct=100*gain/paid, raw_opportunity_pct=100*gain/raw,
               improved=int(np.count_nonzero(expanded < ref)))
    for prefix in ("", "restricted_"):
        for menu, rule in (("full", "adapt"), ("null", "shuffle")):
            out[f"{prefix}{menu}_{rule}_selected"] = int(
                np.isin(picks[prefix+menu][2], MENUS[rule]).sum())

    # One index per visit from the full support, identical at all three prefixes.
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
    """Decide on the complete panel and report seed, panel and home sensitivity."""
    check(costs.shape == (16, 9, 2, 37, 3) and hashes.shape == costs.shape[:-1]
          and costs.dtype == np.float64 and hashes.dtype == np.dtype("S64"), "Incomplete panel")
    increments = np.diff(costs, axis=-1, prepend=0.)
    check(np.isfinite(costs).all() and np.all(increments > 0)
          and np.all(increments <= [3200, 9600, 12800]), "Invalid prefix prices")

    def aggregate(c, h):
        return stats(c.reshape(-1, 2, 37, 3), h.reshape(-1, 2, 37))

    pooled = aggregate(costs, hashes)
    seeds = [aggregate(c, h) for c, h in zip(costs, hashes, strict=True)]
    homes = [aggregate(costs[:, w], hashes[:, w]) for w in range(9)]
    omit = [aggregate(np.delete(costs, w, axis=1), np.delete(hashes, w, axis=1))
            for w in range(9)]
    ci = {k: _interval([s[k] for s in seeds]) for k in pooled
          if k.endswith("_pct") or "_bpb" in k}
    visits = hashes.reshape(-1, 37)
    distinct = sum(len(set(row)) for row in visits)
    causal = sum(len(set(row[:34])) for row in visits)
    query_distinct = sum(len(set(row[:34])) for row in hashes[:, :, 1].reshape(-1, 37))

    # Use exact fractions of the archived binary64 prices even if the aggregate
    # percentage would round to the threshold on either side of it.
    query = costs[:, :, 1, :, 2].reshape(-1, 37)
    paid = len(query)*Fraction(CHARGE) + sum(Fraction(float(x)) for x in query[:, 0])
    ref, expanded = _bound(query)
    gain = sum(Fraction(float(a))-Fraction(float(b)) for a, b in zip(ref, expanded, strict=True))
    return dict(pooled=pooled, homes=homes, paired_95=ci,
                grouped_95={k: group(v["pairs"]) for k, v in ci.items()},
                omit_ranges={k: [min(r[k] for r in omit), max(r[k] for r in omit)] for k in ci},
                distinct_within=distinct, duplicate_within=hashes.size-distinct,
                distinct_causal=causal, duplicate_causal=hashes[..., :34].size-causal,
                distinct_query=query_distinct, duplicate_query=len(query)*34-query_distinct,
                decision="implement" if 50*gain >= paid else "omit")
