"""Private suffix counts at every possible reset and their delayed evidence."""
from math import fsum

import numpy as np

from judge.cycle import LOSS


def _bits(y):
    y = np.asarray(y)
    if (y.ndim != 1 or not 0 < len(y) <= 1600 or len(y) % 16 or
            y.dtype.kind not in "biuf" or not np.all((y == 0) | (y == 1))):
        raise ValueError("Expected complete binary blocks of 16 bits, up to 1600 bits")
    return y.astype(np.int64, copy=False)


def estimates(y):
    """Mean KT probability at each tick for each last reset block.

    The prefix counts at a block boundary are subtracted without changing
    any suffix keys. Unused entries before that boundary return one half.
    """
    y = _bits(y)
    tick = np.arange(len(y))
    start = tick[::16, None]
    # For unused entries take a difference of identical prefix counts.
    first = np.minimum(start, tick)
    keys = np.zeros_like(tick)
    for lag in range(1, 10):
        keys[lag:] |= y[:-lag] << (lag-1)
    p = np.zeros(first.shape, dtype=np.float64)
    for depth in (0, 3, 6, 9):
        key = keys & ((1 << depth)-1)
        # Each observation becomes available in row tick+1. For a prediction
        # at tick t, use row t minus the row at the reset boundary.
        counts = np.zeros((len(y)+1, 1 << depth, 2), dtype=np.int32)
        counts[tick+1, key, 0] = 1
        counts[tick+1, key, 1] = y
        np.cumsum(counts, axis=0, out=counts)
        delta = counts[tick, key] - counts[first, key]
        p += (delta[..., 1] + .5) / (delta[..., 0] + 1)
    return p * .25


def wire(p):
    """Round the final probabilities to valid 16-bit codes, ties upward."""
    p = np.asarray(p, dtype=np.float64)
    if not np.all((p >= 0) & (p <= 1)):
        raise ValueError("Expected probabilities")
    return np.clip(np.floor(65536*p + .5), 1, 65535).astype(np.int64)


def signals(y, p):
    """Return previous-block feature cells and *post*-block responses for b >= 1."""
    y = _bits(y)
    p = np.asarray(p, dtype=np.float64)
    if p.shape != (len(y)//16, len(y)):
        raise ValueError("Expected one row per possible reset boundary")
    tick = np.arange(len(y))
    block = tick // 16
    # On price block j = b-1, the four-block start is max(0, j-3).
    starts = np.stack((np.zeros_like(block), block, np.maximum(0, block-3)))
    codes = wire(p[starts, tick])
    losses = LOSS[np.where(y, codes, 65536-codes)]
    never, short, long = np.array([[fsum(row) for row in seq.reshape(-1, 16)]
                                   for seq in losses])
    benefit = never - short
    bins = np.searchsorted([-2., 0., 2.],
                           [benefit[:-1], (never-long)[:-1]], side="right")
    cells = 4*bins[0]+bins[1]
    return cells.astype(np.int64), np.clip(benefit[1:], -8., 8.)
