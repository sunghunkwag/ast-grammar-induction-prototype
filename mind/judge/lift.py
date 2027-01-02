"""Exact prequential coordinate models for the home-only lifting study."""
from functools import lru_cache

import numpy as np

from hiring.controls import check
from judge.cycle import LOSS


STEPS = ((0, 0), (1, 0), (1, 1), (1, -1), (-1, 0), (-1, -1))
WIDTHS = (2, 3, 4)
_F, _G = np.divmod(np.arange(36), 6)
_ZERO = np.array([0, 1, 1, 1, 4, 4])
_COST = np.floor(LOSS[1:] * (1 << 20) + 0.5).astype(np.int64)


def _bits(y):
    a = np.asarray(y)
    check(a.ndim == 1 and 1 <= len(a) <= 1600 and a.dtype.kind in "biu"
          and ((a == 0) | (a == 1)).all(), "Expected a bounded raw bit history")
    return a.astype(np.int64, copy=False)


@lru_cache(maxsize=3)
def _tables(w):
    """Maps from the raw pair number a*K+b to each lifted symbol."""
    k = 1 << w
    a, b = np.divmod(np.arange(k*k), k)
    m, u = np.asarray(STEPS).T
    d = (b - m[:, None]*a) % k
    signed = np.where(d < k//2, d, d-k)
    c = (a + (u[:, None]*signed)//2) % k
    return c, d


def _closed(pairs, w, cross):
    k = 1 << w
    c, d = _tables(w)
    left, right = pairs[:, 0, None], pairs[:, 1, None]
    a, first = c[_F, left], d[_F, left]
    b, last = c[_F, right], d[_F, right]
    if cross:
        b, last = last, b
    upper = a*k + b
    return np.stack((c[_G, upper], d[_G, upper], first, last), axis=-1)


def coordinates(y, w):
    """Return C,F,D,E for complete blocks, in program order."""
    check(w in WIDTHS, "Invalid symbol width")
    y = _bits(y)
    n = len(y)//(4*w)
    pairs = y[:n*4*w].reshape(n, 2, 2*w) @ (1 << np.arange(2*w-1, -1, -1))
    return _closed(pairs, w, False)


def _weights(history, k):
    """Predictive numerators before the first block and after each closed block."""
    symbol = np.arange(k)
    changes = history.copy()
    changes[1:] = (history[1:]-history[:-1]) % k
    out = np.ones((len(history)+1, 36, 4, k), np.int64)
    out[1:] += (history[..., None] == symbol).cumsum(axis=0)
    delta = (changes[..., None] == symbol).cumsum(axis=0)
    out[1:] += np.take_along_axis(delta, (symbol-history[..., None]) % k, axis=-1)
    return out


def _issue(mass, pair, w):
    """Condition a distribution over raw pairs on the strictly earlier prefix."""
    sums = np.zeros((*mass.shape[:-1], mass.shape[-1]+1), np.int64)
    mass.cumsum(axis=-1, out=sums[..., 1:])
    # Before each forecast, mask the current tick and every remaining bit.
    left = np.arange(2*w, 0, -1)
    start = (pair[:, None, None] >> left) << left
    def cumulative(boundary):
        return np.take_along_axis(sums, boundary, axis=-1)
    end = cumulative(start + (1 << left))
    total = end - cumulative(start)
    ones = end - cumulative(start + (1 << (left-1)))
    # Each pair sum is at most (K + 2*N)**3 <= 416**3 before wire scaling.
    q = ((ones << 16) + total//2)//total
    return np.clip(q, 128, 65408).astype(np.int32)


def _width(y, w, cross):
    k = 1 << w
    n = (len(y)+4*w-1)//(4*w)
    # Padding only creates array slots for a final partial block. It never
    # enters the completed coordinates, nor any prefix used for a real tick.
    raw = np.zeros(n*4*w, np.int64)
    raw[:len(y)] = y
    pairs = raw.reshape(n, 2, 2*w) @ (1 << np.arange(2*w-1, -1, -1))
    history = _closed(pairs[:-1], w, cross)
    p = _weights(history, k)
    c, d = _tables(w)
    def select(weights, labels):
        return np.take_along_axis(weights, labels[None], axis=-1)
    # H(A,B) = P(C) P(F). For Cross exchange B and E in this identity.
    h = select(p[:, :, 0], c[_G]) * select(p[:, :, 1], d[_G])
    h = h.reshape(n, 36, k, k)
    a, detail = c[_F], d[_F]
    # While predicting the first pair sum out B. The independent fourth
    # coordinate integrates to one. The remaining D has a private marginal.
    first = select(h.sum(axis=-1), a) * select(p[:, :, 2], detail)
    left = _issue(first, pairs[:, 0], w)
    # Only a completely disclosed first pair can condition the second.
    count = (len(y)+2*w-1)//(4*w)
    out = np.zeros((n, 36, 4*w), np.int32)
    out[:, :, :2*w] = left
    if count:
        actual = c[_F, pairs[:count, 0, None]]
        conditional = h[np.arange(count)[:, None], np.arange(36), actual]
        coarse, rest = (detail, a) if cross else (a, detail)
        second = select(conditional, coarse) * select(p[:count, :, 3], rest)
        out[:count, :, 2*w:] = _issue(second, pairs[:count, 1], w)
    return out.transpose(0, 2, 1).reshape(-1, 36)[:len(y)]


def bank(y, cross=False):
    """All 108 trajectories as [tick, width index, first*6+second]."""
    y = _bits(y)
    check(isinstance(cross, (bool, np.bool_)), "Invalid pairing")
    return np.stack([_width(y, w, cross) for w in WIDTHS], axis=1)


def train(y):
    y = _bits(y)
    q = bank(y)
    actual = np.where(y[:, None, None], q, 65536-q)
    return _COST[actual-1].sum(axis=0)


def _stats(stats):
    a = np.asarray(stats)
    check(a.ndim == 3 and a.shape[1:] == (3, 36) and len(a) > 0
          and a.dtype.kind in "iu" and (a >= 0).all(), "Invalid historical prices")
    return a


def fit(stats):
    """In a tie choose the first program in the registered order."""
    return _stats(stats).argmin(axis=-1).astype(np.int64)


def transform(stats, laws, mode):
    """Intervene on selected programs or refit over a restricted class."""
    stats = _stats(stats)
    picked = np.asarray(laws)
    check(picked.shape == stats.shape[:2] and picked.dtype.kind in "iu"
          and (picked >= 0).all() and (picked < 36).all(), "Invalid lifting programs")
    picked = picked.astype(np.int64)
    if mode == "cross":
        return picked
    if mode == "single":
        return picked//6*6
    if mode == "no_update":
        return 6*_ZERO[picked//6] + _ZERO[picked % 6]
    if mode == "shallow":
        keep = _G == 0
    elif mode == "detail":
        keep = (_ZERO[_F] == _F) & (_ZERO[_G] == _G)
    else:
        raise ValueError("Unregistered lifting control")
    return np.flatnonzero(keep)[stats[:, :, keep].argmin(axis=-1)]
