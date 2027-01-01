"""External, fragment-local cursor events and pre-reveal reliability counts."""
import numpy as np

AGES = (0, 1, 2, 4, 8, 16, 32, 64)


def _bits(y):
    bits = np.asarray(y)
    if (bits.ndim != 1 or not 1 <= len(bits) <= 1600 or bits.dtype.kind not in "biuf"
            or not np.all((bits == 0) | (bits == 1))):
        raise ValueError("Expected 1 to 1600 binary observations")
    return bits.astype(np.int64, copy=False)


def _births(bits):
    """Intersect sets of earlier positions in parallel, newest lag first."""
    lag = np.zeros(len(bits), dtype=np.int64)
    length = np.zeros_like(lag)
    seen = [0, 0]
    for s in range(1, len(bits)):
        seen[bits[s-1]] |= 1 << (s-1)
        matches = seen[0] | seen[1]  # Every j < s is legal at length zero.
        size = 0
        for k in range(1, min(64, s-1) + 1):
            # Bit j survives iff j >= k and bits[j-k] == bits[s-k].
            longer = matches & (seen[bits[s-k]] << k)
            if not longer:
                break
            matches, size = longer, k
        newest = matches.bit_length() - 1
        lag[s], length[s] = s - newest, size
    return lag, length


def events(y):
    """Return cell codes and private proposed bits, youngest pointer first."""
    bits = _bits(y)
    lag, length = _births(bits.tolist())
    bins = np.searchsorted([4, 8, 16], length, side="right")
    cells = np.full((len(bits), len(AGES)), -1, dtype=np.int64)
    proposals = np.zeros_like(cells)
    for column, age in enumerate(AGES):
        tick = np.arange(age + 1, len(bits))
        birth = tick - age
        cursor = tick - lag[birth]
        proposals[tick, column] = bits[cursor]
        past = np.arange(1, min(age, 8) + 1)
        errors = (bits[tick[:, None] - past] != bits[cursor[:, None] - past]).sum(axis=1)
        cells[tick, column] = 12 * column + 3 * bins[birth] + np.minimum(errors, 2)
    return cells, proposals


def _observations(cells, proposals, y):
    bits = _bits(y)
    cells, proposals = np.asarray(cells), np.asarray(proposals)
    if (cells.shape != (len(bits), len(AGES)) or cells.dtype.kind != "i"
            or proposals.shape != cells.shape or not np.all((proposals == 0) | (proposals == 1))
            or not np.all((cells == -1) | (cells // 12 == np.arange(len(AGES))))):
        raise ValueError("Invalid cursor events")
    return cells, proposals == bits[:, None]


def counts(cells, proposals, y):
    """Aggregate hits and trials after disclosure for the 96 training cells."""
    cells, correct = _observations(cells, proposals, y)
    valid = cells >= 0
    return np.stack((np.bincount(cells[valid & correct], minlength=96),
                     np.bincount(cells[valid], minlength=96)))


def private(cells, proposals, y):
    """Return hits and trials strictly before each active event, zero elsewhere."""
    cells, correct = _observations(cells, proposals, y)
    valid = np.flatnonzero(cells >= 0)
    # Each age has disjoint cells. Stable grouping preserves chronological order.
    order = valid[np.argsort(cells.ravel()[valid], kind="stable")]
    group = cells.ravel()[order]
    starts = np.zeros(len(order), dtype=np.int64)
    changes = np.flatnonzero(group[1:] != group[:-1]) + 1
    starts[changes] = changes
    np.maximum.accumulate(starts, out=starts)
    cumulative = np.zeros(len(order) + 1, dtype=np.int64)
    np.cumsum(correct.ravel()[order], out=cumulative[1:])
    h = np.zeros(cells.shape, dtype=np.int64)
    n = np.zeros_like(h)
    h.ravel()[order] = cumulative[:-1] - cumulative[starts]
    n.ravel()[order] = np.arange(len(order)) - starts
    return h, n
