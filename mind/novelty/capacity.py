"""Downward loss bounds for event hindsight, novelty hindsight and fixed cells."""
from decimal import Decimal, ROUND_FLOOR, localcontext
from fractions import Fraction
from math import prod

import numpy as np


_MICRO = 1_000_000
_GRID = 1 << 16
_SCALE = 10**15  # integer gradient units per nat


def _loss(num, den, gap=0):
    """Outward log of the exact product ratio, subtracting a tangent allowance."""
    if not (num > 0 and den > 0 and gap >= 0):
        raise ValueError("Invalid likelihood or tangent")
    if num >= den:
        return 0
    shift = den.bit_length() - num.bit_length()
    if gap == 0 and num << shift == den:
        return shift * _MICRO
    with localcontext() as ctx:
        ctx.prec = 48
        top = Decimal(den).ln().next_minus()
        bottom = Decimal(num).ln().next_plus()
        log_two = Decimal(2).ln().next_plus()
        # The gradient scale is a decimal power, so this division is exact.
        correction = Decimal(gap) / _SCALE
        ctx.rounding = ROUND_FLOOR
        low = max(Decimal(0), top - bottom - correction)
        return int((low * _MICRO / log_two).to_integral_value())


def _pair(factors, gap=0):
    """Each factor is a pair of Python integers representing a group mass."""
    a,b = zip(*factors, strict=True)
    den = prod(b)
    ideal = _loss(prod(a), den)
    shifted = prod(_GRID*n + d for n,d in zip(a,b,strict=True))
    rounded = _loss(shifted, den * _GRID**len(b), gap)
    # The first allowance covers within-group rounding factors. The second
    # covers the mixture output and 0.001 bits of independent tariff error.
    wire = max(0, (rounded - 37000)*15//16 - 38000)
    return ideal,wire


def _branches(a, b, q):
    if a and b:
        return q, 256-q
    return (256 if a else 0), (256 if b else 0)


def _return_weights(total, row):
    """Conditional probabilities on the four return leaves in 1/65536 units."""
    _, a,b,c,d = total
    young, old = _branches(a+b, c+d, row[1])
    last, other = _branches(a, b, row[2])
    frequent, once = _branches(c, d, row[3])
    return young*last, young*other, old*frequent, old*once


def _novelty(rows, table):
    """Choose the root after disclosure while preserving all return choices."""
    for event,mass,total,ctx in rows:
        if event == 0:
            yield mass[0], total[0]
            continue
        weights = _return_weights(total, table[ctx])
        if event > 0:
            yield mass[event] * weights[event-1], total[event] * _GRID
            continue
        # Partial tail can match both a novel value and several return leaves.
        new = Fraction(mass[0], total[0]) if total[0] else Fraction(0)
        ret = sum(Fraction(w*mass[j], _GRID*total[j])
                  for j,w in enumerate(weights,1) if w)
        best = max(new,ret)
        yield best.numerator, best.denominator


def _free(row):
    event,mass,total,_ = row
    if event >= 0:
        return mass[event], total[event]
    best = max(Fraction(n,d) for n,d in zip(mass,total,strict=True) if d)
    return best.numerator, best.denominator


def _categorical(rows):
    """Empirical complete-event frequencies, one simplex per context/mask.

    For a group of observed event j and conditional token fraction a/b,
    the shifted likelihood is (a/b)*p_j + 1/65536. Its log derivative at
    p_j = count_j/n is 65536*a*n / (65536*a*count_j + b*n).
    """
    cells = {}
    factors = []
    for row in rows:
        event,mass,total,ctx = row
        if event < 0:
            factors.append(_free(row))
        else:
            mask = sum(1 << j for j,x in enumerate(total) if x)
            cells.setdefault((ctx,mask), []).append((event,mass[event],total[event]))
    gap = 0
    for cell in cells.values():
        n = len(cell)
        counts = [0]*5
        for event,_,_ in cell:
            counts[event] += 1
        lo,hi = [0]*5, [0]*5
        for event,a,b in cell:
            num,den = a*counts[event], b*n
            factors.append((num,den))
            step,rem = divmod(_SCALE*_GRID*a*n, _GRID*num + den)
            lo[event] += step
            hi[event] += step + (rem > 0)
        # The tangent maximizes at a vertex. Subtract a lower bound on its
        # value at the empirical distribution from an upper vertex bound.
        dot = sum(c*g for c,g in zip(counts,lo,strict=True)) // n
        gap += max(hi) - dot
    return _pair(factors,gap)


def _rows(group, width):
    event,match,total,ctx = map(np.asarray,group)
    if (event.ndim != 1 or not 1 <= len(event) <= (1599+width)//width
            or match.shape != (len(event),5) or total.shape != match.shape
            or ctx.shape != event.shape
            or any(x.dtype.kind not in "iu" for x in (event,match,total,ctx))
            or (event < -1).any() or (event > 4).any() or (event[:-1] < 0).any()
            or (ctx < 0).any() or (ctx > 31).any()
            or (match < 0).any() or (total < match).any() or not match.any(axis=1).all()):
        raise ValueError("Invalid group ledger")
    rows = list(zip(event.tolist(),match.tolist(),total.tolist(),ctx.tolist(),strict=True))
    for leaf,weights,_,_ in rows:
        if leaf >= 0 and (not weights[leaf] or sum(weights) != weights[leaf]):
            raise ValueError("Complete observation must identify one leaf")
    return rows


def floors(groups,tables):
    """Return int64 microbit floors indexed by panel, width, relaxation, price.

    Relaxations are free event, free novelty and fixed categorical. Prices
    are ideal and wire. The wire column includes the mixture allowance.
    """
    tables = np.asarray(tables)
    if (len(groups) != 16 or tables.shape != (8,16,32,4)
            or tables.dtype != np.uint8 or not tables.all()):
        raise ValueError("Expected 16 group ledgers and eight positive uint8 fits")
    out = np.empty((8,16,3,2),dtype=np.int64)
    for k,group in enumerate(groups):
        rows = _rows(group,k+2)
        out[:,k,0] = _pair([_free(r) for r in rows])
        out[:,k,2] = _categorical(rows)
        for panel,table in enumerate(tables[:,k].tolist()):
            out[panel,k,1] = _pair(list(_novelty(rows,table)))
    return out
