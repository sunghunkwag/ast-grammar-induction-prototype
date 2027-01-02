"""External prequential prices for the law in displacement/SCREEN.md."""
import numpy as np

from interleave.mix import mixture

_REPS = tuple((w, low) for w in range(2, 18) for low in (False, True))
_SHAPE = (32, 5, 34)


def _bits(y):
    y = np.asarray(y)
    if (y.ndim != 1 or not 1 <= y.size <= 1600 or y.dtype.kind not in "biuf"
            or not np.all((y == 0) | (y == 1))):
        raise ValueError("Expected one fragment of 1 to 1600 bits")
    return y.astype(np.int64, copy=False)


def _groups(y, w, low):
    """Completed groups only. A displacement can affect the following group."""
    bits = y[:len(y)//w*w].reshape(-1, w)
    weights = 1 << np.arange(w)
    words = bits @ (weights if low else weights[::-1])
    half = 1 << (w-1)
    delta = (np.diff(words) + half) % (2*half) - half
    length = np.searchsorted(weights, np.abs(delta), side="right")
    band = length + (w-1)*(delta < 0)
    context = (4*length + w-1)//w
    # Entry zero governs the second group. The first group has no law.
    return words, np.r_[0, context], band


def counts(y):
    """Fit one fragment. Incomplete final groups never affect the tables."""
    y = _bits(y)
    result = np.zeros(_SHAPE, dtype=np.uint16)
    for m, (w, low) in enumerate(_REPS):
        _, context, band = _groups(y, w, low)
        np.add.at(result[m], (context[:-1], band), 1)
    return result


def _masses(w, low, previous, prefix, length):
    """Return both candidate masses by band in units of 2^-(w-2).

    prefix contains only the previously disclosed bits at their positions
    in the integer. length includes the bit being priced.
    """
    modulus = 1 << w
    sizes = 1 << np.arange(w-1)
    start = np.r_[0, sizes, 1-2*sizes, -modulus//2]
    size = np.r_[1, sizes, sizes, 1]
    left = (previous[:, None] + start) % modulus
    right = left + size
    if low:
        # Count the residue of each candidate in [left,right). A wrap by
        # the modulus leaves both residues unchanged.
        step = 1 << length[:, None]

        def mass(x):
            return (right-1-x)//step - (left-1-x)//step

        high = step//2
    else:
        # A prefix is one interval. A band crossing zero can overlap
        # that interval and its translation by the modulus.
        high = 1 << (w-length[:, None])

        def overlap(x):
            return np.maximum(0, np.minimum(right, x+high)-np.maximum(left, x))

        def mass(x):
            return overlap(x) + overlap(x+modulus)

    first = prefix[:, None]
    unit = (modulus//4)//size
    return np.stack((mass(first), mass(first+high))) * unit


def _record(y, w, low):
    words, contexts, bands = _groups(y, w, low)
    # Exclude the first group and extract only earlier bits of this group.
    raw = y[w:]
    position = np.arange(len(raw)) % w
    group = np.arange(len(raw)) // w
    shift = position if low else w-1-position
    partial = np.pad(raw << shift, (0, (-len(raw)) % w)).reshape(-1, w)
    before = np.zeros_like(partial)
    partial[:, :-1].cumsum(axis=1, out=before[:, 1:])
    prefix = before.ravel()[:len(raw)]
    masses = _masses(w, low, words[group], prefix, position+1).astype(np.uint16)
    index = tuple(np.flatnonzero(contexts[group] == c) for c in range(5))
    return dict(masses=masses, index=index, context=contexts, band=bands, group=group)


def features(y):
    """Cache only geometry and the private history needed for Online."""
    y = _bits(y)
    return dict(y=y, rows=[_record(y, w, low) for w, low in _REPS])


def _tables(x):
    x = np.asarray(x)
    if (x.ndim != 4 or x.shape[1:] != _SHAPE or x.dtype.kind not in "iu"
            or not 1 <= len(x) <= 136 or not np.all((x >= 0) & (x <= 327680))):
        raise ValueError("Expected a batch of bounded displacement tables")
    return x.astype(np.int64, copy=False)


def marginal(counts):
    """Pool observations before smoothing and share the result across rows."""
    table = _tables(np.asarray(counts)[None])[0]
    pooled = table.sum(axis=1, keepdims=True, dtype=np.uint32)
    return np.broadcast_to(pooled, _SHAPE).copy()


def _wire(total):
    # With at most 34 bands, weights <= 655361, units <= 32768,
    # even the shifted numerator is smaller than 2^56.
    den = total[0] + total[1]
    return np.clip(((total[1] << 16) + den//2)//den, 1, 65535).astype(np.int32)


def _members(f, weights):
    n, k = len(f["y"]), len(weights)
    out = np.full((n, k, 32), 32768, dtype=np.int32)
    for m, ((w, _), row) in enumerate(zip(_REPS, f["rows"], strict=True)):
        for c, ix in enumerate(row["index"]):
            if not len(ix):
                continue
            coefficients = np.ascontiguousarray(weights[:, m, c, :2*w])
            masses = np.ascontiguousarray(row["masses"][:, ix], dtype=np.int64)
            out[w+ix, :, m] = _wire(masses @ coefficients.T)
    return out


def members(f, counts):
    """Wire codes for each width and order, indexed by tick, fit, member."""
    return _members(f, 2*_tables(counts)+1)


def _mix(y, q):
    return mixture(y, np.ascontiguousarray(q)).astype(np.int32)


def paths(f, counts):
    """Fixed tables with a fresh private mixture on each path."""
    bank = members(f, counts)
    return np.column_stack([_mix(f["y"], bank[:, j]) for j in range(bank.shape[1])])


def fixed(f):
    """Flat and private online learning, both freshly initialized."""
    y = f["y"]
    online = np.full((len(y), 32), 32768, dtype=np.int32)
    flat = online.copy()
    for m, ((w, _), row) in enumerate(zip(_REPS, f["rows"], strict=True)):
        context, band = row["context"], row["band"]
        history = np.zeros((len(context), 5, 2*w), dtype=np.int64)
        # After group i has finished, its cell is available in row i+1.
        history[np.arange(1, len(context)), context[:-1], band] = 1
        history.cumsum(axis=0, out=history)
        group = row["group"]
        law = 2*history[group, context[group]]+1
        masses = row["masses"].astype(np.int64)
        flat[w:, m] = _wire(masses.sum(axis=2))
        online[w:, m] = _wire(np.einsum("atb,tb->at", masses, law))
    return np.column_stack((_mix(y, flat), _mix(y, online)))


def controls(f, foreign, local, seed, cache=None):
    """Columns 137 through 146 of the registered study."""
    y = f["y"]
    fixed_paths = fixed(f) if cache is None else cache
    foreign, local = _tables(np.stack((foreign, local)))
    perm = np.random.Generator(np.random.PCG64(seed)).permutation(5)
    zero = np.broadcast_to(foreign[:, :1], _SHAPE)
    tables = np.stack((local, marginal(foreign), foreign, foreign[:, perm], foreign, zero))
    weights = 2*tables+1
    for m, (w, _) in enumerate(_REPS):
        # Half the sum of two odd integers is exact. Leave the two
        # singleton masses (zero and the half-turn) unchanged.
        pair = foreign[m, :, 1:w] + foreign[m, :, w:2*w-1] + 1
        weights[4, m, :, 1:w] = pair
        weights[4, m, :, w:2*w-1] = pair
    bank = _members(f, weights)
    high = _mix(y, bank[:, 2, ::2])
    low = _mix(y, bank[:, 2, 1::2])
    paths = [_mix(y, bank[:, j]) for j in range(bank.shape[1])]
    return np.column_stack((fixed_paths, *paths[:5], high, low, paths[5]))
