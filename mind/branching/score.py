"""Separate the optimal fixed-set and conditional-tree ceiling from support selection."""

from fractions import Fraction
from math import fsum

import numpy as np

from hiring.controls import check
from hiring.stats import _interval
from innovation.score import group, select
from specialize.score import CHARGE


PREFIX = (25, 100, 200)
LABELS = ("pool", "delayed", "transfer", "cold", "fresh0", "fresh14", "neutral",
          "root", "one", "two", "three", "four", "support_set", "support_greedy",
          "support_tree", "foreign_set", "foreign_greedy", "adapt", "shuffle", "local",
          "best_set", "best_tree")
GROUPS = LABELS[7:20]
_FIXED = (7, 8, 9, 10, 11, 12, 15)

# The last two paths use the scored outcomes and never enter support selection.
MENUS = {name: [i] for i, name in enumerate(LABELS[:20])}
MENUS["native"] = range(7)
MENUS["suffix"] = range(7, 12)
MENUS["support"] = range(12, 15)
for prefix, end in (("", 15), ("restricted_", 12)):
    MENUS[prefix+"base"] = range(end)
    MENUS[prefix+"full"] = [*range(end), 17]
    MENUS[prefix+"null"] = [*range(end), 18]

PAIRS = (
    ("full", "base"), ("full", "null"), ("restricted_full", "restricted_base"),
    ("restricted_full", "restricted_null"), ("base", "restricted_base"),
    ("base", "native"), ("full", "native"), ("full", "pool"), ("full", "delayed"),
    ("adapt", "support_set"), ("adapt", "support_greedy"), ("adapt", "support_tree"),
    ("adapt", "foreign_set"), ("adapt", "foreign_greedy"), ("adapt", "shuffle"),
    ("adapt", "local"), ("adapt", "suffix"), ("adapt", "four"), ("adapt", "native"),
    ("foreign_greedy", "foreign_set"), ("support_greedy", "support_set"),
    ("support_tree", "support_set"), ("support_tree", "support_greedy"),
    ("foreign_set", "support_set"), ("foreign_greedy", "support_greedy"),
    ("one", "root"), ("two", "one"), ("three", "two"), ("four", "three"),
)


def _bound(query):
    """The seven existing paths are available for free on either side."""
    baseline = query[:, :7].min(axis=1)
    return np.minimum(baseline, query[:, 20]), np.minimum(baseline, query[:, 21])


def stats(c, h):
    """Positive comparison percentages favor the first member of a pair."""
    n = len(c)
    picks = {name: select(c, menu) for name, menu in MENUS.items()}
    raw = fsum(picks["pool"][0])
    paid = raw + n*CHARGE
    query = c[:, 1, :, 2]
    ref, expanded = _bound(query)
    gain = fsum(ref-expanded)
    isolated = fsum(query[:, 20]-query[:, 21])
    out = dict(pool_bits=raw, paid_bits=paid, ref_bits=fsum(ref), oracle_bits=fsum(expanded),
               gain_bits=gain, opportunity_pct=100*gain/paid, raw_opportunity_pct=100*gain/raw,
               isolated_bits=isolated, isolated_pct=100*isolated/paid,
               improved=int(np.count_nonzero(expanded < ref)))
    for prefix in ("", "restricted_"):
        for menu, rule in (("full", "adapt"), ("null", "shuffle")):
            out[f"{prefix}{menu}_{rule}_selected"] = int(
                np.isin(picks[prefix+menu][2], MENUS[rule]).sum())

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
    """Paired seed, panel and omission diagnostics, with one exact gate."""
    check(costs.shape == (16, 9, 2, 22, 3) and hashes.shape == costs.shape[:-1]
          and costs.dtype == np.float64 and hashes.dtype == np.dtype("S64"), "Incomplete panel")
    increments = np.diff(costs, axis=-1, prepend=0.)
    check(np.isfinite(costs).all() and np.all(increments > 0)
          and np.all(increments <= [3200, 9600, 12800]), "Invalid prefix costs")
    # The fragment-wide optimizations apply only to the complete trajectories.
    endpoints = costs[..., 2]
    check(np.all(endpoints[..., 20, None] <= endpoints[..., list(_FIXED)]),
          "Fixed path beats the optimal set")
    check(np.all(endpoints[..., 21, None] <= endpoints[..., 7:21]),
          "Path beats the optimal tree")

    def aggregate(c, h):
        return stats(c.reshape(-1, 2, 22, 3), h.reshape(-1, 2, 22))

    pooled = aggregate(costs, hashes)
    seeds = [aggregate(c, h) for c, h in zip(costs, hashes, strict=True)]
    homes = [aggregate(costs[:, w], hashes[:, w]) for w in range(9)]
    omit = [aggregate(np.delete(costs, w, axis=1), np.delete(hashes, w, axis=1))
            for w in range(9)]
    ci = {k: _interval([s[k] for s in seeds]) for k in pooled
          if k.endswith("_pct") or "_bpb" in k}
    trajectories = hashes.reshape(-1, 22)
    distinct = sum(len(set(row)) for row in trajectories)
    # Support fits are in-sample on support. Count eligible methods separately
    # on the query to avoid calling those training trajectories prequential.
    feasible = sum(len(set(row[:20])) for row in trajectories)
    query_distinct = sum(len(set(row[:20])) for row in hashes[:, :, 1].reshape(-1, 22))

    query = endpoints[:, :, 1].reshape(-1, 22)
    paid = len(query)*Fraction(CHARGE) + sum(Fraction(float(x)) for x in query[:, 0])
    ref, expanded = _bound(query)
    gain = sum(Fraction(float(a))-Fraction(float(b)) for a, b in zip(ref, expanded, strict=True))
    return dict(pooled=pooled, homes=homes, paired_95=ci,
                grouped_95={k: group(v["pairs"]) for k, v in ci.items()},
                omit_ranges={k: [min(r[k] for r in omit), max(r[k] for r in omit)] for k in ci},
                distinct_within=distinct, duplicate_within=hashes.size-distinct,
                distinct_causal=feasible, duplicate_causal=hashes[..., :20].size-feasible,
                distinct_query=query_distinct, duplicate_query=len(query)*20-query_distinct,
                decision="implement" if 50*gain >= paid else "omit")
