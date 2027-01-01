"""External, per-fragment calibration of native pre-reveal wire forecasts."""
import numpy as np

_NATIVE = ("pooled/0", "pooled/14", "pooled/7", "pooled/8", "fresh/0", "fresh/14")
_HEADS = (0, 1, 4, 5)
_BINS = (4, 16)
_STRENGTHS = (1, 8, 64)
# Indices into the sign bank, in registered grouping and depth order.
_GROUPS = (
    ("local", ((1,), (2,), (3,))),
    ("two-local", ((1, 2), (2, 3), (3, 1))),
    ("foreign", ((4,), (5,), (6,))),
    ("both", ((1, 4), (2, 5), (3, 6))),
    ("shuffled", ((7,), (8,), (9,))),
    ("local-plus-shuffled", ((1, 7), (2, 8), (3, 9))),
)
_SCHEDULES = (("bins", 0, ()),) + tuple(
    (group, depth, indices) for group, triples in _GROUPS
    for depth, indices in zip((1, 4, 16), triples, strict=True))
LABELS = tuple(f"native/{name}" for name in _NATIVE) + tuple(
    f"{group}/{depth}/{_NATIVE[h]}/{bins}/{m}"
    for group, depth, _ in _SCHEDULES for h in _HEADS for bins in _BINS for m in _STRENGTHS)


def _earlier(keys, correct):
    """Stable sorting keeps chronological order within each reliability bucket."""
    order = np.argsort(keys, axis=-1, kind="stable")
    buckets = np.take_along_axis(keys, order, axis=-1)
    ticks = np.arange(keys.shape[-1])
    starts = np.zeros_like(order)
    starts[..., 1:] = np.where(buckets[..., 1:] != buckets[..., :-1], ticks[1:], 0)
    np.maximum.accumulate(starts, axis=-1, out=starts)
    hits = np.take_along_axis(correct[None, :, None, :], order, axis=-1)
    prefix = np.zeros_like(order)
    np.cumsum(hits[..., :-1], axis=-1, out=prefix[..., 1:])
    n, k = np.empty_like(order), np.empty_like(order)
    np.put_along_axis(n, order, ticks - starts, axis=-1)
    np.put_along_axis(k, order, prefix - np.take_along_axis(prefix, starts, axis=-1), axis=-1)
    return n, k


def paths(native, signs, y):
    """Return all 462 wire-code trajectories in the tie order given by LABELS."""
    native, signs, y = map(np.asarray, (native, signs, y))
    if (native.shape != (1600, 6) or native.dtype.kind not in "iu"
            or np.any((native < 1) | (native > 65535))):
        raise ValueError("Expected six valid wire forecasts per tick")
    if (signs.shape != (10, 1600) or y.shape != (1600,)
            or not np.all((signs == 0) | (signs == 1)) or not np.all((y == 0) | (y == 1))):
        raise ValueError("Expected ten binary sign paths and one binary outcome path")

    heads = native[:, _HEADS].T.astype(np.int64, copy=False)
    guess = heads > 32768
    confidence = np.maximum(heads, 65536 - heads)
    agreement = signs[:, None, :] == guess[None, :, :]
    groups = np.zeros((len(_SCHEDULES), *guess.shape), dtype=np.uint8)
    for row, (_, _, indices) in zip(groups, _SCHEDULES, strict=True):
        for index in indices:
            row <<= 1
            row |= agreement[index]
    bins = np.stack([(confidence - 32768) // (32768 // b) for b in _BINS], axis=1)
    keys = 4 * bins.astype(np.uint8)[None, ...] + groups[:, :, None, :]
    n, k = _earlier(keys, guess == y)

    out = np.empty((len(LABELS), 1600), dtype=np.int64)
    out[:6] = native.T
    calibrated = out[6:].reshape(*keys.shape[:-1], len(_STRENGTHS), 1600)
    correct_mass = 65536 * k
    for j, m in enumerate(_STRENGTHS):
        den = n + m
        wire = (correct_mass + m * confidence[None, :, None, :] + den // 2) // den
        np.clip(wire, 1, 65535, out=wire)
        calibrated[..., j, :] = np.where(guess[None, :, None, :], wire, 65536 - wire)
    return out.T
