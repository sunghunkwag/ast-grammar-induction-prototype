"""Sparse lag filters for the external home-only opportunity screen."""
from fractions import Fraction
from operator import index

import numpy as np


def _signed(data):
    bits = np.unpackbits(np.frombuffer(data, dtype=np.uint8), bitorder="big")
    return 2 * bits.astype(np.int64) - 1


def _fit(data):
    # Separate segments before windowing so every row has 64 in-segment lags.
    segments = _signed(data).reshape(8, 1024)
    windows = np.lib.stride_tricks.sliding_window_view(segments, 65, axis=1)
    rows = np.ascontiguousarray(windows[..., ::-1], dtype=np.float64).reshape(-1, 65)
    # Columns are y, lag 1, ..., lag 64. All sums of 7680 signs are exact.
    matrix = (rows[:, 1:].T @ rows).astype(np.int64)
    matrix[:, 1:] += 64 * np.eye(64, dtype=np.int64)
    matrix = matrix.astype(object)  # Python integers for fraction-free elimination

    selected = []
    result = np.zeros((3, 64), dtype=np.int64)
    denominator = 1
    depths = (1, 4, 16)
    for depth in range(1, 17):
        # Column zero holds a common denominator times X.T @ (y - Xb)
        # on unused rows and times the ridge solution b on selected rows.
        scores = abs(matrix[:, 0])
        scores[selected] = -1
        j = int(scores.argmax())
        selected.append(j)
        pivot = matrix[j, j+1]
        updated = (pivot * matrix - matrix[:, j+1:j+2] * matrix[j]) // denominator
        updated[j] = matrix[j]
        matrix, denominator = updated, pivot
        if depth in depths:
            for i in selected:
                result[depths.index(depth), i] = round(Fraction(4096 * matrix[i, 0], denominator))
    return result


def bank(data, w, seed):
    """Return identity, local, foreign and permuted foreign filters in depth order."""
    w, seed = index(w), index(seed)
    if (w not in range(9) or seed < 1 or len(data) != 9
            or any(not isinstance(d, bytes) or len(d) < 1024 for d in data)):
        raise ValueError("Expected a home index, a positive seed and nine home streams")
    start = 128 * ((seed - 1) % 8)
    local = _fit(data[w][:1024])
    foreign = _fit(b"".join(d[start:start+128] for i, d in enumerate(data) if i != w))
    permutation = np.random.default_rng(seed).permutation(64)
    return np.vstack((np.zeros(64, dtype=np.int64), local, foreign, foreign[:, permutation]))


def switches(data_bytes, weights):
    """Switch on positive evidence from strictly earlier signed bits."""
    weights = np.asarray(weights)
    if weights.shape != (64,) or weights.dtype.kind not in "iuf" or not np.isfinite(weights).all():
        raise ValueError("Expected 64 finite lag weights")
    padded = np.pad(_signed(data_bytes), (64, 0))
    history = np.lib.stride_tricks.sliding_window_view(padded, 64)[:-1, ::-1]
    return (history @ weights > 0).astype(np.uint8)
