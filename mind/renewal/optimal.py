"""Retrospective segment pricing for the renewal screen. No learner interface."""
from math import fsum

import numpy as np

from judge.cycle import LOSS
from judge.renewal import wire

# Binary64 wire losses from the referee all lie on this grid. Check this
# property and the largest possible sum before comparing costs as integers.
_UNIT = 1 << 49
_PRICES = np.zeros(65536, dtype=np.uint64)
_PRICES[1:] = LOSS[1:] * _UNIT
if (not np.array_equal(_PRICES[1:] / _UNIT, LOSS[1:])
        or 1600 * int(_PRICES.max()) > np.iinfo(np.uint64).max):
    raise ValueError("Cannot accumulate these wire losses exactly")


def _segments(y, p, native):
    """Loss[:, a, b-1] prices [a,b) using only counts from a onward."""
    blocks = len(p)
    a, last = np.triu_indices(blocks)
    ticks = 16 * last[:, None] + np.arange(16)
    raw = p[a[:, None], ticks]
    codes = wire(np.stack((raw, (raw + native[ticks, 1]/65536) * .5,
                           (raw + native[ticks, 5]/65536) * .5)))
    costs = np.zeros((3, blocks, blocks), dtype=np.uint64)
    costs[:, a, last] = _PRICES[np.where(y[ticks], codes, 65536-codes)].sum(axis=2)
    return np.cumsum(costs, axis=2, out=costs)


def optimal(y, p, native):
    """Return the three hindsight wire paths, reset masks and minimum losses.

    Each row of p gives the predicted probabilities starting from that
    block's reset. The three objectives have separate backpointers, so
    the mixture stays fixed on every segment of a path.
    """
    y, p, native = np.asarray(y), np.asarray(p, dtype=np.float64), np.asarray(native)
    if (y.ndim != 1 or not 0 < y.size <= 1600 or y.size % 16
            or not np.all((y == 0) | (y == 1))):
        raise ValueError("Expected 1 to 100 whole blocks of binary observations")
    blocks = y.size // 16
    if (p.shape != (blocks, y.size) or not np.all((p >= 0) & (p <= 1))
            or native.shape != (y.size, 6) or native.dtype.kind not in "iu"
            or not np.all((native > 0) & (native < 65536))):
        raise ValueError("Invalid reset estimates or native packets")

    segment = _segments(y, p, native)
    best = np.zeros((3, blocks+1), dtype=np.uint64)
    previous = np.zeros_like(best, dtype=np.int64)
    for b in range(1, blocks+1):
        candidates = best[:, :b] + segment[:, :b, b-1]
        previous[:, b] = candidates.argmin(axis=1)  # first exact tie = smaller a
        best[:, b] = candidates[np.arange(3), previous[:, b]]

    q = np.empty((y.size, 3), dtype=np.int64)
    masks = np.zeros((3, blocks-1), dtype=bool)
    minima = np.empty(3)
    for k, slot in enumerate((None, 1, 5)):
        b = blocks
        while b:
            a = previous[k, b]
            interval = slice(16*a, 16*b)
            prob = p[a, interval]
            if slot is not None:
                prob = (prob + native[interval, slot]/65536) * .5
            q[interval, k] = wire(prob)
            if a:
                masks[k, a-1] = True
            b = a
        prices = LOSS[np.where(y, q[:, k], 65536-q[:, k])]
        minima[k] = fsum(prices.tolist())
        if minima[k] != int(best[k, blocks]) / _UNIT:
            raise ValueError("Reconstructed path differs from the exact optimum")
    return q, masks, minima
