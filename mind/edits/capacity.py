"""Sample-specific likelihood bounds for the private predictor grammar.

This code belongs only to the external judge. It retains neither optimal
programs nor their decision sequences. All dynamic programs use integers.
"""
from decimal import Decimal, localcontext
from fractions import Fraction
from math import comb, nextafter, prod

import numpy as np

TICKS = 1600
BLOCK = 128
WIDTHS = 16
LIMITS = (1, 9, 73, 585)
NAMES = ("Root", "Depth ≤1", "Depth ≤2", "Depth ≤3", "Free blocks")
HOMES = ("Speech", "ECG", "EEG", "Weather", "Microscopy", "Astronomy",
         "Seismogram", "Satellite", "Multilingual")
CHARGE = 5504 + Fraction(51200, 65536)


def _forward(rows):
    """Maximum prefix product ending at each node. Unreachable values stay zero."""
    best = [rows[0][0]] + [0]*(LIMITS[-1]-1)
    for row in rows[1:]:
        new = [row[0]*best[0]]
        for v in range(1, LIMITS[-1]):
            new.append(row[v]*max(best[v], best[(v-1)//8]))
        best = new
    # Depth cannot decrease. Every path ending below a cap obeyed it throughout.
    return tuple(max(best[:limit]) for limit in LIMITS) + (prod(map(max, rows)),)


def _backward(rows):
    """Solve each restricted suffix problem directly, starting at the last block."""
    totals = []
    for limit in LIMITS:
        suffix = rows[-1][:limit]
        for row in reversed(rows[:-1]):
            nxt = []
            for p in range(limit):
                first = 8*p+1
                future = suffix[p]
                if first < limit:
                    future = max(future, *suffix[first:first+8])
                nxt.append(row[p]*future)
            suffix = nxt
        totals.append(suffix[0])
    # Free blocks allow even the initial block to use an arbitrary program.
    free = 1
    for row in reversed(rows):
        free = max(row)*free
    return (*totals, free)


def _products(bits, codes):
    """Integer numerator for each width path before the common denominator."""
    # Widen before taking complements. The literal 65536 exceeds uint16.
    p = codes.astype(np.int32)
    paid = np.where(bits[:, None], p, 65536-p)
    rows = [[prod(col.tolist()) for col in paid[i:i+BLOCK].T]
            for i in range(0, len(bits), BLOCK)]
    result = _forward(rows)
    if _backward(rows) != result:
        raise ArithmeticError("Forward and backward grammar products disagree")
    return result


def _floor(total):
    """Lower binary64 endpoint after width mixing and both registered allowances."""
    unit = WIDTHS << (16*TICKS)
    if not isinstance(total, int) or not 0 < total <= unit:
        raise ValueError("Invalid sum of width likelihood numerators")
    # log2(unit / total) - TICKS*log2(513/512), with exact ratio arithmetic.
    n = unit * 512**TICKS
    d = total * 513**TICKS
    if n <= d:
        return 0.
    with localcontext() as ctx:
        # Decimal(int) is exact. Both ln arguments have fewer than 41,000
        # bits. The correctly rounded logs, subtraction, division and final
        # subtraction have combined absolute error < 1e-60 at this precision.
        ctx.prec = 70
        price = (Decimal(n).ln()-Decimal(d).ln())/Decimal(2).ln()
        floor = price - Decimal("0.002") - Decimal("1e-55")
        if floor <= 0:
            return 0.
        f = float(floor)
        return nextafter(f, 0.) if Decimal(f) > floor else f


def measure(y, q):
    """Five complete-query price floors in bits from the raw private trajectories."""
    y, q = np.asarray(y), np.asarray(q)
    if (y.shape != (TICKS,) or y.dtype.kind not in "biuf"
            or not ((y == 0) | (y == 1)).all()):
        raise ValueError("Expected one binary query")
    if (q.shape != (TICKS, WIDTHS, LIMITS[-1]) or q.dtype != np.uint16
            or q.min() < 512 or q.max() > 65024):
        raise ValueError("Expected 16 width banks of 585 bounded codes")
    paths = [_products(y, q[:, w]) for w in range(WIDTHS)]
    return np.array([_floor(sum(v)) for v in zip(*paths, strict=True)], dtype=np.float64)


def analyze(bounds, query):
    """Use exact binary64 fractions for per-visit fallback and the pooled decision."""
    bounds, query = np.asarray(bounds), np.asarray(query)
    if (bounds.shape != (9, 5) or bounds.dtype != np.float64
            or not np.isfinite(bounds).all() or np.any(bounds < 0)
            or np.any(bounds > TICKS*7) or np.any(np.diff(bounds, axis=1) > 0)):
        raise ValueError("Invalid grammar price floors")
    if (query.shape != (16, 9, 299) or query.dtype != np.float64
            or not np.isfinite(query).all() or np.any(query <= 0)
            or np.any(query > TICKS*16)):
        raise ValueError("Invalid original 299 prices")
    paid, gains = [], []
    for w, prices in enumerate(bounds):
        paid.append(16*CHARGE + sum(map(Fraction, query[:, w, 0].tolist())))
        baseline = list(map(Fraction, query[:, w].min(axis=1).tolist()))
        gains.append([sum(max(0, b-p) for b in baseline)
                      for p in map(Fraction, prices.tolist())])
    denominators, totals, percentages, missed = [], [], [], []
    for omit in (None, *range(9)):
        keep = [w for w in range(9) if w != omit]
        charge = sum(paid[w] for w in keep)
        saved = [sum(gains[w][j] for w in keep) for j in range(5)]
        missed.append(50*saved[3] < charge)
        denominators.append(float(charge))
        totals.append(list(map(float, saved)))
        percentages.append([float(100*x/charge) for x in saved])
    return dict(names=list(NAMES), below=missed[0], all_omissions_below=all(missed[1:]),
                bounds=percentages, paid_bits=denominators, gain_bits=totals)


def render(bounds, query):
    """Reproduce the public report using only the aggregate bounds and prices."""
    d = analyze(bounds, query)
    verdict = ("The depth-three upper estimate is below 2%. Omit this family."
               if d["below"] else
               "The depth-three ceiling does not rule out 2%. The result is inconclusive.")
    blocks = (TICKS+BLOCK-1)//BLOCK
    counts = [sum(comb(blocks-1, k)*8**k for k in range(depth+1)) for depth in range(4)]
    lines = ["# How far could perfect program editing go?", "",
             f"**{verdict}** The judge granted advance knowledge of the complete query "
             f"and free independent schedules for all 16 widths. The primary ceiling saved "
             f"at most {d['gain_bits'][0][3]:,.6f} bits out of {d['paid_bits'][0]:,.6f} "
             f"charged bits across 144 visits, or {d['bounds'][0][3]:.8f}% before allowing "
             "for additional search or training. Display values are rounded. This "
             "[registered calculation](../SCREEN.md) reuses the nine previously examined "
             "[Set queries](../../setread/SCREEN.md). It cannot qualify a learner.", "",
             "## Upper estimates of charged savings", "",
             "Each visit receives the cheaper of the grammar price floor and the lowest "
             "complete query cost among the original 299 paths. The denominator includes "
             "the original column-zero loss plus 5,504 + 51,200 / 65,536 bits per visit. "
             "Each omission removes that destination’s prices from both totals. Repeating "
             "the same nine floors across 16 seeds provides no independent replication.", "",
             "| Omitted | " + " | ".join(NAMES) + " |",
             "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for name, row in zip(("None", *HOMES), d["bounds"], strict=True):
        lines.append(f"| {name} | " + " | ".join(f"{x:.8f}%" for x in row) + " |")
    lines += ["", "## Lower bounds on complete query cost", "",
              "All values use bits for 200 bytes. The reference averages the cheapest "
              "original path for each seed. Fallback is applied separately for each seed "
              "before summing savings.", "",
              "| Destination | Reference | " + " | ".join(NAMES) + " |",
              "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    best = np.asarray(query).min(axis=2).mean(axis=0)
    for name, ref, row in zip(HOMES, best, bounds, strict=True):
        lines.append(f"| {name} | {ref:.6f} | " + " | ".join(f"{x:.6f}" for x in row) + " |")
    lines += ["", "## Why the bound holds", "",
              "Each width has 585 programs. The judge prices every block under every "
              "program using counts from the entire disclosed prefix. Promotion timing "
              "therefore cannot change a program’s forecasts. There are twelve 128-bit "
              "blocks and one 64-bit tail. Start at root. Each boundary permits staying "
              "or adding one of eight children, even without proposal or validation. "
              "For k edits there are C(12,k) × 8ᵏ schedules. Through depth three the "
              f"cumulative counts per width are {', '.join(f'{n:,}' for n in counts)}. "
              "These count instructions including aliases. Free blocks may instead use "
              "any program on every block including the first. Only depth three under "
              "extension controls the capacity decision.", "",
              "Use exact products of integer outcome codes. For each node the best prefix "
              "product equals its current block product times the larger preceding product "
              "at that node or its parent, with zero for unreachable states. A backward "
              "recursion independently checks each depth cap by starting at the last block "
              "and considering staying or moving to each child. For free blocks take the "
              "product of the largest block products.", "",
              "The exact Bayesian mixture likelihood telescopes to the mean of the sixteen "
              "width likelihoods, even when edits depend on observations. Let S be the sum "
              "of maximum width products. The ideal mixed cost is at least "
              "log₂(16 × 65536¹⁶⁰⁰ / S). With mixture error bounded by one code and outcome "
              "codes at least 512, the emitted likelihood can grow by a factor of at most "
              "513/512 per bit. Subtract 1,600 log₂(513/512) and 0.002 bits, then clamp at "
              "zero. Conservative price floors and exact rational arithmetic protect the "
              "threshold comparison.", "",
              "Across nine queries this prices 134,784,000 program ticks in 1,095,120 "
              "block products. No chosen schedules or answers enter the learner. This "
              "sample-specific result leaves different edit clocks, history updates, "
              "grammars and width rules open.", ""]
    return "\n".join(lines)
