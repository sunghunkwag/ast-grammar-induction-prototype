"""External estimates of lag reliability from independent half-segments."""
from operator import index

import numpy as np


def _products(bits, half):
    # Keep each half's first 64 bits only as history. Lag 1 is the newest.
    signed = 2 * bits.astype(np.int8).reshape(-1, 2, half) - 1
    windows = np.lib.stride_tricks.sliding_window_view(signed, 65, axis=-1)
    x = windows[..., 63::-1]
    y = windows[..., 64:]
    sx = x.sum(axis=-2, dtype=np.int64)
    sy = y.sum(axis=-2, dtype=np.int64)
    sxy = (x * y).sum(axis=-2, dtype=np.int64)
    cov = (half - 64) * sxy - sx * sy
    return cov[:, 0] * cov[:, 1]


def _scales(totals):
    # Opposite signs can cancel across segments before rectification.
    scores = np.maximum(totals, 0)
    mass = scores.sum(axis=-1, keepdims=True)
    extra = np.full(scores.shape, 0.75, dtype=np.float64)
    np.divide(48.0 * scores, mass, out=extra, where=mass > 0)
    return 0.25 + extra


def bank(data, w, seed):
    """Return foreign, long local and permuted foreign multipliers, in that order."""
    w, seed = index(w), index(seed)
    if (w not in range(9) or seed < 1 or len(data) != 9
            or any(not isinstance(d, bytes) or len(d) < 1024 for d in data)):
        raise ValueError("Expected a home index, a positive seed and nine home streams")
    start = 128 * ((seed - 1) % 8)
    foreign = b"".join(d[start:start+128] for i, d in enumerate(data) if i != w)
    bits = np.unpackbits(np.frombuffer(foreign + data[w][:1024], dtype=np.uint8), bitorder="big")
    totals = _products(bits, 512).reshape(2, 8, 64).sum(axis=1)
    other, local = _scales(totals)
    permutation = np.random.default_rng(seed).permutation(64)
    return np.stack((other, local, other[permutation]))


def adaptive(y):
    """Use only complete 256-bit blocks disclosed before the current tick."""
    y = np.asarray(y)
    if y.shape != (1600,) or not np.all((y == 0) | (y == 1)):
        raise ValueError("Expected 1600 binary outcomes")
    complete = len(y) // 256
    products = _products(y[:256*complete], 128)
    totals = np.zeros((complete + 1, 64), dtype=np.int64)
    np.cumsum(products, axis=0, out=totals[1:])
    return _scales(totals)[np.arange(len(y)) // 256]
