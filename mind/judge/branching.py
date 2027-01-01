"""External prequential costs for lag assignments and fixed question trees."""
from functools import lru_cache

import numpy as np

from judge.cycle import LOSS, codes


UNIT = 1 << 49
PRICES = np.zeros(65536,dtype=np.uint64)
PRICES[1:] = LOSS[1:]*UNIT
if (not np.array_equal(PRICES[1:]/UNIT,LOSS[1:])
        or 1600*int(PRICES.max()) > np.iinfo(np.uint64).max):
    raise ValueError("Inexact single-fragment wire costs")
PRICES.flags.writeable = False


def _bits(y):
    y = np.asarray(y)
    if (y.ndim != 1 or not 0 < len(y) <= 1600 or y.dtype.kind not in "biuf"
            or not np.all((y==0)|(y==1))):
        raise ValueError("Expected 1 to 1600 binary observations")
    return y.astype(np.int64,copy=False)


@lru_cache(maxsize=2)
def _tables(subsets):
    # Each subset packs its assignments in increasing lag order. Contributions
    # from the high and low eight history bits always use disjoint output bits.
    weights = np.zeros((16,len(subsets)),dtype=np.uint8)
    for i,subset in enumerate(subsets):
        if (len(subset)>4 or tuple(sorted(set(subset)))!=subset
                or any(lag<1 or lag>16 for lag in subset)):
            raise ValueError("Bad lag subset")
        for j,lag in enumerate(subset):
            weights[lag-1,i] = 1 << j
    byte = ((np.arange(256)[:,None] >> np.arange(8)) & 1).astype(np.uint8)
    return byte @ weights[:8], byte @ weights[8:]


def costs(y,layout):
    """Single-fragment stop losses on the integer grid, one per assignment.

    For pooled costs, widen these integers before summing multiple fragments.
    """
    y = _bits(y)
    low,high = _tables(layout.subsets)
    start = np.asarray(layout.starts,dtype=np.int64)
    if (len(start)!=len(layout.subsets) or start[0]!=0 or
            not np.array_equal(np.diff(np.r_[start,layout.size]),
                               [1 << len(s) for s in layout.subsets])):
        raise ValueError("Noncontiguous subset assignment layout")
    loss = np.zeros(layout.size,dtype=np.uint64)
    # Numerator is (ones+1/2)*65536, denominator is visits+1. For at
    # most 1600 observations, even the extreme rounded codes lie in range.
    numerator = np.full(layout.size,32768,dtype=np.int32)
    denominator = np.ones(layout.size,dtype=np.int32)
    history = 0
    for bit in y.tolist():
        state = start + low[history & 255] + high[history >> 8]
        d = denominator[state]
        q = (numerator[state] + d//2)//d
        # Ranges are disjoint, so every active state is updated exactly once.
        loss[state] += PRICES[q if bit else 65536-q]
        denominator[state] = d+1
        if bit:
            numerator[state] += 65536
        history = ((history << 1) | bit) & 65535
    return loss


def forecast(y,program):
    """Return 16-bit forecasts and left-to-right leaf IDs, including empty leaves."""
    y = _bits(y)
    padded = np.pad(y,(16,0))
    leaf = np.empty_like(y)

    def traverse(node,ticks,used,index):
        if not isinstance(node,tuple):
            raise ValueError("Expected a tuple program")
        if not node:
            leaf[ticks] = index
            return index+1
        if len(node)!=3 or len(used)>=4:
            raise ValueError("Bad branching structure or depth")
        lag,left,right = node
        if (not isinstance(lag,(int,np.integer)) or isinstance(lag,bool)
                or not 1<=lag<=16 or lag in used):
            raise ValueError("Invalid or repeated question")
        one = padded[ticks+16-int(lag)]==1
        questions = used+(lag,)
        middle = traverse(left,ticks[~one],questions,index)
        return traverse(right,ticks[one],questions,middle)

    traverse(program,np.arange(len(y)),(),0)
    # The stable grouping in codes only counts earlier visits to each leaf.
    return codes(leaf,y),leaf
