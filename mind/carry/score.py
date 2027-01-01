"""Separate deployable carry priors from the retrospective program and width grid."""

from fractions import Fraction
from math import fsum

import numpy as np

from hiring.controls import check
from hiring.stats import _interval
from innovation.score import group, select
from specialize.score import CHARGE


PREFIX = (25, 100, 200)
GROUPS = ("top4", "phase", "shared", "split", "xor", "sub", "add",
          *(f"memory{i}" for i in range(16)), "small_private", "small", "uniform", "private",
          "adapt", "shuffle", "local", "frozen", "hard", "displaced", "displaced_private")
_BASE = ("pool", "delayed", "transfer", "cold", "fresh0", "fresh14", "neutral")
LABELS = _BASE + GROUPS + ("control", "grid", "widths", "xor_fixed")
_FORWARD = len(_BASE) + len(GROUPS)

# All four retrospective searches stay out of every support decision.
MENUS = {name: [i] for i, name in enumerate(LABELS[:_FORWARD])}
MENUS["native"] = range(7)
for prefix, start in (("", 0), ("restricted_", 6)):
    base = list(range(start, MENUS["adapt"][0]))
    MENUS[prefix+"base"] = base
    MENUS[prefix+"full"] = [*base, *MENUS["adapt"]]
    MENUS[prefix+"null"] = [*base, *MENUS["shuffle"]]

PAIRS = (("full", "base"), ("full", "null"), ("restricted_full", "restricted_base"),
         ("restricted_full", "restricted_null"), ("base", "native"),
         ("full", "pool"), ("full", "delayed"), ("adapt", "native"),
         ("null", "base"), ("restricted_null", "restricted_base"),
         ("sub", "xor"), ("add", "xor"), ("small", "small_private"),
         ("private", "small_private"), ("displaced", "displaced_private"),
         ("small", "xor"), ("small", "sub"), ("small", "add")) + tuple(
    ("adapt", k) for k in GROUPS if k != "adapt")

# Hindsight grants the reference its best arithmetic or memoryless rule at
# any fixed width. Even that control cannot set the feasible Base index.
_REFERENCE = [*MENUS["base"], LABELS.index("control")]
_EXPAND = [*MENUS["adapt"], *MENUS["frozen"], LABELS.index("grid"), LABELS.index("widths")]


def _bound(query):
    """One entire trajectory per visit, with free fallback to the reference."""
    ref = query[:, _REFERENCE].min(axis=1)
    return ref, np.minimum(ref, query[:, _EXPAND].min(axis=1))


def stats(c, h):
    """Aggregate paired visits. Positive savings favor the first menu."""
    n = len(c)
    picks = {name: select(c, menu) for name, menu in MENUS.items()}
    raw = fsum(picks["pool"][0])
    paid = raw + n*CHARGE
    query = c[:, 1, :, 2]
    ref, expanded = _bound(query)
    gain = fsum(ref-expanded)
    out = dict(pool_bits=raw, paid_bits=paid, ref_bits=fsum(ref), oracle_bits=fsum(expanded),
               gain_bits=gain, opportunity_pct=100*gain/paid, raw_opportunity_pct=100*gain/raw,
               improved=int(np.count_nonzero(expanded < ref)))
    # The raw grid gap ignores native fallback. It quantifies how much
    # restricting the programs costs at the same retrospective width budget.
    for key in ("control", "grid", "widths", "xor_fixed"):
        values = query[:, LABELS.index(key)]
        out[f"{key}_bits"] = fsum(values)
        out[f"{key}_bpb200"] = fsum(values)/(n*200)
    gap = query[:, LABELS.index("control")]-query[:, LABELS.index("grid")]
    out["restriction_bits"] = fsum(gap)
    out["restriction_pct"] = 100*fsum(gap)/paid
    out["restriction_bpb200"] = fsum(gap)/(n*200)
    for prefix in ("", "restricted_"):
        for menu, rule in (("full", "adapt"), ("null", "shuffle")):
            out[f"{prefix}{menu}_{rule}_selected"] = int(
                np.isin(picks[prefix+menu][2], MENUS[rule]).sum())

    # The minimum on support fixes one path for every query prefix.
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


def _windows(costs, control):
    """Raw bits saved per byte by foreign adaptation, standalone throughout."""
    a, b = (MENUS[k][0] for k in ("adapt", control))
    delta = costs[:, :, 1, b] - costs[:, :, 1, a]
    values = np.diff(delta, axis=-1, prepend=0.) / [25, 75, 100]
    rows = []
    for x in values.transpose(2, 0, 1):
        seed = _interval(x.mean(axis=1).tolist())
        homes = x.mean(axis=0)
        omit = (homes.sum()-homes)/8
        rows.append(dict(seed=seed, panel=group(seed["pairs"]), homes=homes.tolist(),
                         omit=[float(omit.min()), float(omit.max())]))
    return rows


def summarize(costs, hashes):
    """Decide on the complete panel and report seed, panel and home sensitivity."""
    width = len(LABELS)
    check(costs.shape == (16, 9, 2, width, 3) and hashes.shape == costs.shape[:-1]
          and costs.dtype == np.float64 and hashes.dtype == np.dtype("S64"), "Incomplete panel")
    increments = np.diff(costs, axis=-1, prepend=0.)
    check(np.isfinite(costs).all() and np.all(increments > 0)
          and np.all(increments <= [3200, 9600, 12800]), "Invalid prefix prices")

    def aggregate(c, h):
        return stats(c.reshape(-1, 2, width, 3), h.reshape(-1, 2, width))

    pooled = aggregate(costs, hashes)
    seeds = [aggregate(c, h) for c, h in zip(costs, hashes, strict=True)]
    homes = [aggregate(costs[:, w], hashes[:, w]) for w in range(9)]
    omit = [aggregate(np.delete(costs, w, axis=1), np.delete(hashes, w, axis=1))
            for w in range(9)]
    ci = {k: _interval([s[k] for s in seeds]) for k in pooled
          if k.endswith("_pct") or "_bpb" in k}
    visits = hashes.reshape(-1, width)
    distinct = sum(len(set(row)) for row in visits)
    causal = sum(len(set(row[:_FORWARD])) for row in visits)
    query_distinct = sum(len(set(row[:_FORWARD])) for row in hashes[:, :, 1].reshape(-1, width))

    # Use the exact sum of stored binary64 prices for the decision.
    query = costs[:, :, 1, :, 2].reshape(-1, width)
    paid = len(query)*Fraction(CHARGE) + sum(Fraction(float(x)) for x in query[:, 0])
    ref, expanded = _bound(query)
    gain = sum(Fraction(float(a))-Fraction(float(b)) for a, b in zip(ref, expanded, strict=True))
    return dict(pooled=pooled, homes=homes, paired_95=ci,
                grouped_95={k: group(v["pairs"]) for k, v in ci.items()},
                omit_ranges={k: [min(r[k] for r in omit), max(r[k] for r in omit)] for k in ci},
                distinct_within=distinct, duplicate_within=hashes.size-distinct,
                distinct_causal=causal, duplicate_causal=len(visits)*_FORWARD-causal,
                distinct_query=query_distinct, duplicate_query=len(query)*_FORWARD-query_distinct,
                windows={k: _windows(costs, k) for k in ("private", "small", "sub", "displaced")},
                decision="implement" if 50*gain >= paid else "omit")
