"""Independent hindsight prices for the registered repeatable routing test.

Regroup actual observations for every subset. Hard choices minimize sums of
individual wire losses. Soft choices use discrete convex search over the full
integer interval without computing an empirical probability.
"""
import numpy as np

from judge.referee import _LOSS


# Only probabilities from 1/64 through 63/64 can be issued. All costs in this
# range are exactly representable multiples of 2^-49 in the judge's table.
_FEE = np.zeros(65536, np.int64)
_wire = np.asarray(_LOSS[1024:64513])
_FEE[1024:64513] = _wire * (1 << 49)
if not np.array_equal(_FEE[1024:64513] / (1 << 49), _wire):
    raise ArithmeticError("inexact wire prices")
# A legal tick costs at most six bits. Use Python integers for larger groups.
_SAFE = np.iinfo(np.int64).max // (6 << 49)


def _inputs(y, q):
    y = np.asarray(y)
    q = np.asarray(q, np.int64)
    if (q.shape != y.shape + (4,) or not np.all((y == 0) | (y == 1))
            or np.any(q < 1) or np.any(q > 63)):
        raise ValueError("invalid routing observations")
    return y.astype(np.int64), q


def _pack(q, depth):
    # Distinguish the prefix lengths even when all four prefixes are zero.
    return (q >> (6 - depth)) @ np.array([1, 64, 4096, 262144]) + (depth << 24)


def _starts(keys):
    return np.flatnonzero(np.r_[True, keys[1:] != keys[:-1]])


def _hard(loss, starts, sizes):
    # The same key can represent different terminal values at coarse depths.
    # Minimize after summing by terminal identity, even in that case.
    dtype = object if sizes.max() > _SAFE else np.int64
    totals = np.add.reduceat(loss, starts, axis=0, dtype=dtype)
    return sum(totals.min(axis=1).tolist())


def _soft(wire, ones, sizes):
    # The curvature of -log2(p) and -log2(1-p) in wire units exceeds
    # 1/65536**2 bits per observation. Binary64 rounding is too small to
    # reverse discrete convexity. Compare successive stored prices exactly.
    lo = wire.min(axis=1)
    hi = wire.max(axis=1)
    zeros = sizes - ones
    lo[zeros == 0] = hi[zeros == 0]
    hi[ones == 0] = lo[ones == 0]
    if sizes.max() > _SAFE:
        zeros = zeros.astype(object)
        ones = ones.astype(object)

    def price(p, i):
        return _FEE[p] * ones[i] + _FEE[65536 - p] * zeros[i]

    active = np.flatnonzero(lo < hi)
    while active.size:
        mid = (lo[active] + hi[active]) // 2
        left = price(mid, active) <= price(mid + 1, active)
        hi[active[left]] = mid[left]
        lo[active[~left]] = mid[~left] + 1
        active = active[lo[active] < hi[active]]
    return sum(price(lo, slice(None)).tolist())


def _exact(keys, y, wire, loss):
    starts = _starts(keys)
    sizes = np.diff(np.r_[starts, len(y)])
    ones = np.add.reduceat(y, starts)
    return _hard(loss, starts, sizes), _soft(wire[starts], ones, sizes)


def one(y, q, train):
    """Price one home and count distinct keys and donor coverage by depth."""
    y, q = _inputs(y, q)
    train = np.asarray(train, np.int64)
    if (y.ndim != 1 or not len(y) or len(y) > _SAFE or train.ndim != 2
            or train.shape[1] != 4 or np.any(train < 1) or np.any(train > 63)):
        raise ValueError("invalid home or donor shape")
    wire = q * 1024
    loss = _FEE[np.where(y[:, None], wire, 65536 - wire)]
    prices = np.zeros(10, np.int64)
    occupied = np.zeros(8, np.int64)
    single = np.zeros(8, np.int64)
    history = np.zeros(len(y), np.int64)
    depth = np.zeros(len(y), np.int64)

    def grouped(keys, i):
        order = np.argsort(keys)
        starts = _starts(keys[order])
        sizes = np.diff(np.r_[starts, len(y)])
        prices[i] = _hard(loss[order], starts, sizes)
        occupied[i] = len(starts)
        single[i] = np.count_nonzero(sizes == 1)
        if i == 6:
            prices[9] = _soft(wire[order[starts]], np.add.reduceat(y[order], starts), sizes)

    for k in range(7):
        keys = _pack(q, k)
        grouped(keys, k)
        donors = np.unique(_pack(train, k))
        hit = np.isin(keys, donors, kind="sort")
        depth[hit] = k
        history[hit] = keys[hit]
    distinct = np.array([len(donors), len(np.unique(keys[hit]))], np.int64)
    grouped(history, 7)
    prices[8] = loss.min(axis=1).sum()
    return dict(prices=prices, occupied=occupied, single=single,
                coverage=np.bincount(depth, minlength=7), distinct=distinct)


def joint(ys, qs):
    """For each home subset recompute the runs of equal forecasts from scratch."""
    ys, qs = _inputs(ys, qs)
    if ys.ndim != 2 or not 1 <= len(ys) <= 9 or not ys.shape[1]:
        raise ValueError("invalid home panel")
    h, ticks = ys.shape
    wire = qs.reshape(-1, 4) * 1024
    # Sort lexicographically without relying on the home-level key packing.
    order = np.lexsort(wire.T)
    wire = wire[order]
    y = ys.ravel()[order]
    home = order // ticks
    loss = _FEE[np.where(y[:, None], wire, 65536 - wire)]
    keys = np.r_[0, np.any(wire[1:] != wire[:-1], axis=1).cumsum()]
    result = np.zeros((1 << h, 2), object)
    for mask in range(1, 1 << h):
        members = np.array([bool(mask & (1 << j)) for j in range(h)])
        use = members[home]
        result[mask] = _exact(keys[use], y[use], wire[use], loss[use])
    return result
