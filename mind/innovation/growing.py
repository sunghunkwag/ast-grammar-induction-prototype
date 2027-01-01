"""Exact foreign lag filters over successive prefixes of the home streams."""
import numpy as np


def _moment(segment):
    """Gram matrix of the target and lags 1..64 on 960 complete histories."""
    word = int.from_bytes(segment, "big")
    mask = (1 << 960) - 1
    columns = [(word >> lag) & mask for lag in range(65)]
    gram = [[960] * 65 for _ in columns]
    for i, x in enumerate(columns):
        for j in range(i):
            # A signed product is +1 for a match and -1 for a mismatch.
            gram[i][j] = gram[j][i] = 960 - 2 * (x ^ columns[j]).bit_count()
    return np.asarray(gram, dtype=np.int64)


def _pool(data):
    # Build each segment once, with no lag spanning the segment boundary.
    prefixes = np.empty((9, 4, 65, 65), dtype=np.int64)
    for home, stream in enumerate(data):
        running = np.zeros((65, 65), dtype=np.int64)
        for segment in range(8):
            running += _moment(stream[128*segment:128*(segment+1)])
            if segment % 2:
                prefixes[home, segment//2] = running
    return np.stack([prefixes[np.arange(9) != w].sum(axis=0) for w in range(9)])


def _rounded(numerator, denominator):
    q, r = divmod(4096 * numerator, denominator)
    return q + int(2*r > denominator or (2*r == denominator and q % 2))


def _fit(moment):
    """Grow the exact inverse of the selected ridge system by one border at a time."""
    gram = moment[1:, 1:].astype(object)
    gram[np.diag_indices(64)] += 64
    rhs = moment[1:, 0].astype(object)
    selected = []
    scores = abs(rhs)
    result = np.zeros((3, 64), dtype=np.int64)
    depths = (1, 4, 16)

    # The current inverse is adj / det. All entries are Python integers.
    adj = np.empty((0, 0), dtype=object)
    det = 1
    for depth in range(1, 17):
        j = int(scores.argmax())
        side = gram[selected, j]
        v = adj @ side
        next_det = det * gram[j, j] - sum(side * v)
        enlarged = np.empty((depth, depth), dtype=object)
        enlarged[:-1, :-1] = (next_det * adj + np.outer(v, v)) // det
        enlarged[:-1, -1] = enlarged[-1, :-1] = -v
        enlarged[-1, -1] = det
        adj, det = enlarged, next_det
        selected.append(j)
        coefficients = adj @ rhs[selected]
        if depth in depths:
            result[depths.index(depth), selected] = [_rounded(c, det) for c in coefficients]
        if depth < 16:
            # Unused coordinates have no ridge penalty in the cross term.
            scores = abs(det * rhs - gram[:, selected] @ coefficients)
            scores[selected] = -1
    return result


def growing(data):
    """Return int64 weights indexed by destination, generation, depth and lag."""
    if len(data) != 9 or any(not isinstance(d, bytes) or len(d) < 1024 for d in data):
        raise ValueError("Expected nine home streams of at least 1024 bytes each")
    return np.asarray([[_fit(moment) for moment in home] for home in _pool(data)])
