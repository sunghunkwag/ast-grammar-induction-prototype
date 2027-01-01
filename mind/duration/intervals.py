"""Hindsight diagnostic for arbitrary contiguous partitions of capped run ages.

All interval predictions use only earlier outcomes. The two partitions use
the entire fragment and are for bounding opportunity, never for prediction.
"""
from operator import index

import numpy as np

from judge.duration import _wire
from pooling.tables import _PRICES, _UNIT


def _endpoints(mask):
    ages = (1, 2, 3, 4, 8, 16, 32, 64)
    cuts = [a for i, a in enumerate(ages) if (mask >> i) & 1]
    return [0, *cuts, 65] + [65] * (8 - len(cuts))


_EDGES = np.array([_endpoints(mask) for mask in range(256)])
_CUT = np.array([0] + [1 << i for i in range(64)], dtype=np.uint64)


def _histories(y, s):
    """Exclusive histories at one position, cumulative over ages 1 through k."""
    n = len(y)
    rows = (n + s - 1) // s
    changes = np.zeros(rows * s, bool)
    changes[s:n] = y[s:] != y[:-s]
    step = np.arange(rows)[:, None]
    start = np.maximum.accumulate(np.where(changes.reshape(rows, s), step, 0), axis=0)
    after = np.minimum(65, step - start + 1).ravel()[:n]
    age = np.zeros(n, dtype=np.int32)
    age[s:] = after[:-s]
    counts = np.zeros((rows * s, 2, 66), np.int32)
    ticks = np.arange(s, n)
    counts[ticks, 0, age[s:]] = 1
    counts[ticks, 1, age[s:]] = changes[s:n]
    columns = counts.reshape(rows, s, 2, 66)
    np.cumsum(columns, axis=0, dtype=np.int32, out=columns)
    np.cumsum(counts, axis=-1, dtype=np.int32, out=counts)
    return age, counts[:n][:-s]


def _costs(y, s):
    """Price every interval (lo, hi] on its own exposure ticks per position."""
    age, history = _histories(y, s)
    price = np.zeros((s, 66, 66), np.uint64)
    minimum = np.full(len(y), 32768, np.int32)
    terms = 0
    for a in range(1, 66):
        ticks = np.flatnonzero(age == a)
        if not len(ticks):
            continue
        ticks = ticks[np.argsort(ticks % s)]
        pos, start = np.unique(ticks % s, return_index=True)
        prefix = history[ticks - s]
        # At age a there are a possible left boundaries and 66-a right ones.
        counts = prefix[:, :, None, a:] - prefix[:, :, :a, None]
        forecast = _wire(y[ticks - s, None, None], 2 * counts[:, 1] + 1, 2 * counts[:, 0] + 2)
        observed = np.where(y[ticks, None, None], forecast, 65536 - forecast)
        minimum[ticks] = observed.min(axis=(1, 2))
        price[pos, :a, a:] += np.add.reduceat(_PRICES[observed], start, axis=0)
        terms += observed.size
    return price, minimum, terms


def _partition(price):
    """Simultaneously solve all rows. First argmin chooses the earliest last start."""
    rows = np.arange(len(price))
    best = np.zeros((len(price), 66), np.uint64)
    mask = np.zeros_like(best)
    for end in range(1, 66):
        candidates = best[:, :end] + price[:, :end, end]
        start = candidates.argmin(axis=1)
        best[:, end] = candidates[rows, start]
        mask[:, end] = mask[rows, start] | _CUT[start]
    return best[:, 65], mask[:, 65]


def _replay(y, masks, expected):
    """Independent literal replay of one selected mask per position."""
    path = np.full(len(y), 32768, np.int32)
    for p, bits in enumerate(masks.tolist()):
        age = 1
        counts = {}
        for t in range(p + len(masks), len(y), len(masks)):
            last = int(y[t - len(masks)])
            key = bits & ((1 << (age - 1)) - 1)
            n, e = counts.get(key, (0, 0))
            numerator = 2 * (n - e if last else e) + 1
            path[t] = min(65535, max(1, (numerator * 32768 + (n + 1) // 2) // (n + 1)))
            event = last != int(y[t])
            counts[key] = n + 1, e + event
            age = 1 if event else min(65, age + 1)
    if _PRICES[np.where(y, path, 65536 - path)].sum() != expected:
        raise ValueError("Partition optimum and chronological replay disagree")
    return path


def solve(y, s):
    """Bound one width. All costs include first visits and use 2^-49 bit units."""
    y = np.asarray(y)
    s = index(s)
    if (y.ndim != 1 or not 1 <= len(y) <= 1600 or y.dtype.kind not in 'biuf'
            or not np.all((y == 0) | (y == 1)) or not 2 <= s <= 33):
        raise ValueError("Expected 1 to 1600 raw bits and a width of 2 to 33")
    y = y.astype(np.int32, copy=False)
    price, minimum, terms = _costs(y, s)
    pooled = price.sum(axis=0)
    cost, masks = _partition(np.concatenate((pooled[None], price)))
    initial = np.uint64(min(len(y), s) * _UNIT)
    common = initial + cost[0]
    separate = initial + cost[1:].sum()
    restricted = initial + pooled[_EDGES[:, :-1], _EDGES[:, 1:]].sum(axis=1)
    common_path = _replay(y, np.full(s, masks[0], np.uint64), common)
    separate_path = _replay(y, masks[1:], separate)
    return dict(common=common, separate=separate, common_mask=masks[0],
                separate_masks=masks[1:].copy(), common_path=common_path,
                separate_path=separate_path, minimum=minimum, restricted=restricted,
                terms=terms)
