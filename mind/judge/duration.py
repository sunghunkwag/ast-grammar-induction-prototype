"""External home screen for censored run lengths. No state crosses fragments."""
from operator import index

import numpy as np

from interleave.mix import mixture

WIDTHS = range(2, 34)
_BOUNDS = (1, 2, 3, 4, 8, 16, 32, 64)
_INTERVALS = [(i, j) for i in range(9) for j in range(i + 1, 10)]


def _partition(m):
    cuts = [0] + [i + 1 for i in range(8) if m >> i & 1] + [9]
    return [_INTERVALS.index((a, b))
            for a, b in zip(cuts, cuts[1:]) for _ in range(a, b)]


_MAP = np.array([_partition(m) for m in range(256)], dtype=np.intp)
_SCRAMBLE = np.stack([np.random.Generator(np.random.PCG64(97000 + s)).permutation(9)
                      for s in WIDTHS])


def _check(mask):
    mask = index(mask)
    if not 0 <= mask < 256:
        raise ValueError("Expected an eight-bit cut mask")
    return mask


def _wire(last, events, total):
    """Convert a change probability to a raw forecast, then round once."""
    ones = np.where(last == 1, total - events, events)
    rounded = (ones * 65536 + total // 2) // total
    return np.where(last < 0, 32768, np.clip(rounded, 1, 65535)).astype(np.int32)


def _hazard(last, counts):
    return _wire(last, 2 * counts[..., 1] + 1, 2 * counts[..., 0] + 2)


def _history(y, pooled=False):
    n = len(y)
    last = np.full((n, 32), -1, np.int32)
    age = np.ones_like(last)
    groups = np.empty_like(last)
    # Every prefix count fits into int16 even after pooling. Promote before pricing.
    before = np.zeros((n, 32, 9, 2), np.int16)
    stats = np.zeros((32, 9, 2), np.int64)
    tails = np.zeros((32, 9), np.int64)
    for w, s in enumerate(WIDTHS):
        # Each column is a single position, with the final row padded on the right.
        rows = (n + s - 1) // s
        current = np.zeros(rows * s, np.int32)
        current[:n] = y
        change = np.ones(rows * s, bool)
        change[s:] = current[s:] != current[:-s]
        step = np.arange(rows)[:, None]
        start = np.maximum.accumulate(np.where(change.reshape(rows, s), step, 0), axis=0)
        after = np.minimum(65, step - start + 1).ravel()[:n]
        last[s:, w] = y[:-s]
        age[s:, w] = after[:-s]
        groups[:, w] = np.searchsorted(_BOUNDS, age[:, w])
        tails[w] = np.bincount(np.searchsorted(_BOUNDS, after[-s:]), minlength=9)

        # Insert an exposure only on the next visit. No padding or final run
        # contributes a fictional observation. Shift the sum by one visit.
        increments = np.zeros((rows * s, 9, 2), np.int16)
        ticks = np.arange(s, n)
        increments[ticks, groups[s:, w], 0] = 1
        increments[ticks, groups[s:, w], 1] = change[s:n]
        stats[w] = increments.sum(axis=0, dtype=np.int64)
        spacing = 1 if pooled else s
        columns = increments.reshape(-1, spacing, 9, 2)
        np.cumsum(columns, axis=0, dtype=np.int16, out=columns)
        before[spacing:, w] = increments[:n][:-spacing]
    return last, age, groups, before, stats, tails


def _interval_codes(last, before):
    # Compute the 45 possible intervals once per width and time. A partition
    # only needs the one interval containing the current pre-outcome age.
    prefix = np.zeros((*last.shape, 10, 2), np.int32)
    np.cumsum(before, axis=2, dtype=np.int32, out=prefix[:, :, 1:])
    codes = np.empty((45, last.size), dtype=np.int32)
    for k, (a, b) in enumerate(_INTERVALS):
        counts = prefix[:, :, b] - prefix[:, :, a]
        codes[k] = _hazard(last, counts).ravel()
    return codes


def member(row, mask):
    """Unmixed wire forecasts in ascending width order for a retained bank."""
    k = _MAP[_check(mask), row['_groups'].ravel()]
    return row['_codes'][k, row['_ticks']].reshape(-1, 32)


def bank(y, training=False):
    """Price all cut masks online. Training rows discard private histories."""
    y = np.asarray(y)
    if (y.ndim != 1 or not 1 <= len(y) <= 1600 or y.dtype.kind not in 'biuf'
            or not np.all((y == 0) | (y == 1))):
        raise ValueError("Expected a fragment of 1 to 1600 raw bits")
    y = y.astype(np.int32)
    last, age, groups, before, stats, tails = _history(y)
    private = dict(_groups=groups, _ticks=np.arange(last.size),
                   _codes=_interval_codes(last, before))
    table = np.empty((len(y), 256), np.int32)
    for mask in range(256):
        table[:, mask] = mixture(y, member(private, mask))
    result = dict(table=table, stats=stats, tails=tails)
    if not training:
        curves = ((1, 4), (1, age + 1), (age, age + 4))
        fixed = np.column_stack([mixture(y, _wire(last, a, b))
                                 for a, b in curves]).astype(np.int32)
        result.update(private, fixed=fixed, _bits=y, _last=last, _before=before)
    return result


def _control(y, last, groups, before, mask):
    # Pool by the interval of the queried age. All nine past group counts
    # belong to this position unless the caller supplied the pooled history.
    labels = _MAP[mask]
    keep = labels[groups][..., None] == labels
    counts = (before * keep[..., None]).sum(axis=2, dtype=np.int32)
    return mixture(y, _hazard(last, counts))


def ablate(y, row, mask):
    """Keep the cut bits fixed while changing rank, position or age memory."""
    mask = _check(mask)
    if not np.array_equal(y, row['_bits']):
        raise ValueError("The bank and control must use the same fragment")
    y, last, groups, before = (row[k] for k in ('_bits', '_last', '_groups', '_before'))
    shuffled = _SCRAMBLE[np.arange(32), groups]
    reordered = np.take_along_axis(before, _SCRAMBLE.argsort(axis=1)[None, :, :, None], axis=2)
    short = before.copy()
    short[:, :, 3] = before[:, :, 3:].sum(axis=2, dtype=np.int16)
    short[:, :, 4:] = 0
    if '_pooled' not in row:
        row['_pooled'] = _history(y, pooled=True)[3]
    return np.column_stack((
        _control(y, last, shuffled, reordered, mask),
        _control(y, last, groups, row['_pooled'], mask),
        _control(y, last, np.minimum(3, groups), short, mask),
    )).astype(np.int32)
