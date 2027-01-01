"""Pair forward span forecasts and keep both fixed-width searches out of support."""

from fractions import Fraction
from math import fsum

import numpy as np

from edges.score import LABELS as EDGES
from hiring.controls import check
from hiring.stats import _interval
from innovation.score import group, select
from specialize.score import CHARGE


PREFIX = (25, 100, 200)
GROUPS = EDGES[7:44] + ("static", "refit", "arrival", "reverse", "random", "independent",
                        "span", "shuffle_span", "local_span", "random_span",
                        "quarter", "half_strength", "three_quarters")
LABELS = EDGES[:7] + GROUPS + ("fixed", "optimal")
_FORWARD = LABELS.index("fixed")
WINDOWS = ("static", "refit", "independent", "local_span", "random_span")

MENUS = {name: [i] for i, name in enumerate(LABELS[:_FORWARD])}
MENUS["native"] = list(range(7))
MENUS["previous"] = list(range(44))
for prefix, start in (("", 0), ("restricted_", 6)):
    base = list(range(start, LABELS.index("span")))
    MENUS[prefix+"base"] = base
    MENUS[prefix+"full"] = [*base, *MENUS["span"]]
    MENUS[prefix+"null"] = [*base, *MENUS["shuffle_span"]]

PAIRS = (("full", "base"), ("full", "null"), ("null", "base"),
         ("restricted_full", "restricted_base"), ("restricted_full", "restricted_null"),
         ("restricted_null", "restricted_base"), ("previous", "native"),
         ("full", "pool"), ("full", "delayed"), ("span", "base"),
         ("static", "arrival"), ("static", "reverse"), ("static", "random"),
         ("refit", "static"), ("independent", "static"), ("random_span", "random")) + tuple(
    (a, b) for a in ("base", "full", "null", "span") for b in ("previous", "native")) + tuple(
    ("span", name) for name in LABELS[:_FORWARD] if name != "span")

# The four foreign strengths may compete in hindsight. Only full strength
# can enter Full on support. Neither fixed-width optimum can enter a menu.
_REFERENCE = [*MENUS["base"], LABELS.index("fixed")]
_EXPAND = [LABELS.index(k) for k in ("span", "quarter", "half_strength", "three_quarters", "optimal")]


def _bound(query):
    """Return original and expanded minima over complete query trajectories."""
    ref = query[:, _REFERENCE].min(axis=1)
    return ref, np.minimum(ref, query[:, _EXPAND].min(axis=1))


def stats(c, h):
    """Aggregate visits, keeping the support-selected path through all prefixes."""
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

    # This gap compares two disjoint sets of fixed-width paths. It can be
    # negative despite the free fallback in the registered opportunity.
    for key in ("fixed", "optimal"):
        bits = fsum(query[:, LABELS.index(key)])
        out[f"{key}_bits"] = bits
        out[f"{key}_bpb200"] = bits/(n*200)
    gap = fsum(query[:, LABELS.index("fixed")]-query[:, LABELS.index("optimal")])
    out.update(restriction_bits=gap, restriction_pct=100*gap/paid,
               restriction_bpb200=gap/(n*200))

    index = np.arange(n)
    chosen = {}
    for name, (_, costs, columns) in picks.items():
        chosen[name] = h[index, 1, columns]
        for j, size in enumerate(PREFIX):
            out[f"{name}_bpb{size}"] = fsum(costs[:, j])/(n*size)
    for prefix in ("", "restricted_"):
        for menu, rule in (("full", "span"), ("null", "shuffle_span")):
            out[f"{prefix}{menu}_{rule}_selected"] = int(
                np.count_nonzero(picks[prefix+menu][2] == LABELS.index(rule)))
    for a, b in PAIRS:
        out[f"oracle_{a}_vs_{b}_pct"] = 100*fsum(picks[b][0]-picks[a][0])/paid
        out[f"forward_{a}_vs_{b}_pct"] = 100*fsum(picks[b][1][:, 2]-picks[a][1][:, 2])/paid
        out[f"{a}_changed_{b}"] = int(np.count_nonzero(chosen[a] != chosen[b]))
    return out


def _windows(costs, control):
    """Raw bits per byte saved by Span in three nonoverlapping query windows."""
    delta = costs[:, :, 1, LABELS.index(control)] - costs[:, :, 1, LABELS.index("span")]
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
    """Report all 16 paired visits per home and apply the exact charged gate."""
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

    # Preserve every binary64 price exactly, even if the displayed ratio rounds to 2%.
    query = costs[:, :, 1, :, 2].reshape(-1, width)
    paid = len(query)*Fraction(CHARGE) + sum(map(Fraction, query[:, 0].tolist()))
    ref, expanded = _bound(query)
    gain = sum(map(Fraction, ref.tolist())) - sum(map(Fraction, expanded.tolist()))
    return dict(pooled=pooled, homes=homes, paired_95=ci,
                grouped_95={k: group(v["pairs"]) for k, v in ci.items()},
                omit_ranges={k: [min(r[k] for r in omit), max(r[k] for r in omit)] for k in ci},
                distinct_within=distinct, duplicate_within=hashes.size-distinct,
                distinct_causal=causal, duplicate_causal=len(visits)*_FORWARD-causal,
                distinct_query=query_distinct, duplicate_query=len(query)*_FORWARD-query_distinct,
                windows={k: _windows(costs, k) for k in WINDOWS},
                decision="implement" if 50*gain >= paid else "omit")
