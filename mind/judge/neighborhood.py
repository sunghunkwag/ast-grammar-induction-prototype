"""External, causal retrieval over one recipient's disclosed bits."""
import numpy as np

_BLOCK = 200
_LAGS = 64
_MASS = 256
_BINS = _MASS + 1
_BYTE_BITS = np.unpackbits(np.arange(256, dtype=np.uint8)[:, None],
                           axis=1, bitorder="little").astype(np.uint16)


def _bits(y):
    y = np.asarray(y)
    if (y.ndim != 1 or y.dtype.kind not in "biuf"
            or not np.all((y == 0) | (y == 1))):
        raise ValueError("Expected a vector of binary outcomes")
    return y.astype(np.uint8, copy=False)


def _histories(y):
    """Row t contains lags 1 through 64, excluding y[t]."""
    windows = np.lib.stride_tricks.sliding_window_view(np.pad(y, (_LAGS, 0)), _LAGS)
    return windows[:-1, ::-1]


def histogram(y, metrics):
    """Count visits and ones at each distance, using the query block's metric."""
    y = _bits(y)
    weights = np.asarray(metrics)
    blocks = (len(y) + _BLOCK - 1) // _BLOCK
    if (weights.shape != (blocks, _LAGS) or weights.dtype.kind not in "iuf"
            or not np.all((weights >= 0) & (weights <= _MASS))
            or (weights.dtype.kind == "f" and not np.all(weights == np.floor(weights)))):
        raise ValueError("Expected one row of 64 nonnegative integer weights per block")
    weights = weights.astype(np.uint16, copy=False)
    if not np.all(weights.sum(axis=1) == _MASS):
        raise ValueError("Each metric must sum to 256")

    # Each byte of a key XOR selects the sum of its differing lag weights.
    keys = np.packbits(_histories(y), axis=1, bitorder="little").T.copy()
    tables = weights.reshape(blocks, 8, 8) @ _BYTE_BITS.T
    n = np.empty((len(y), _BINS), dtype=np.int64)
    k = np.empty_like(n)
    for block, table in enumerate(tables):
        start = _BLOCK * block
        end = min(start + _BLOCK, len(y))
        rows = end - start
        distances = np.zeros((rows, end - 1), dtype=np.uint16)
        for byte, lookup in zip(keys, table):
            distances += lookup[byte[start:end, None] ^ byte[None, :end-1]]

        # Bin only pairs (query, key) with key < query, including within a block.
        past = np.arange(end - 1)[None, :] < np.arange(start, end)[:, None]
        bins = distances + _BINS * np.arange(rows)[:, None]
        ones = past & (y[None, :end-1] == 1)
        n[start:end] = np.bincount(bins[past], minlength=rows*_BINS).reshape(rows, _BINS)
        k[start:end] = np.bincount(bins[ones], minlength=rows*_BINS).reshape(rows, _BINS)
    return n, k


def local(y):
    """Squared lag correlations at each block start, using complete past keys."""
    y = _bits(y)
    histories = _histories(y)
    out = np.zeros(((len(y) + _BLOCK - 1) // _BLOCK, _LAGS), dtype=np.float64)
    sx = np.zeros(_LAGS, dtype=np.float64)
    sxy = np.zeros_like(sx)
    sy = 0
    start = _LAGS
    for block in range(1, len(out)):
        end = block * _BLOCK
        x = histories[start:end]
        labels = y[start:end]
        sx += x.sum(axis=0, dtype=np.int64)
        sxy += (x * labels[:, None]).sum(axis=0, dtype=np.int64)
        sy += int(labels.sum())
        count = end - _LAGS
        cov = count * sxy - sx * sy
        den = sx * (count - sx) * (sy * (count - sy))
        np.divide(cov * cov, den, out=out[block], where=den > 0)
        start = end
    return out
