"""Independent home pricing of rank dependence with evolving private marginals."""
import numpy as np

from interleave.mix import mixture

_REPS = tuple((w, low) for w in range(2, 18) for low in (False, True))
_RANK = np.arange(8)
_SCALE = 16384


def _bits(y):
    y = np.asarray(y)
    if (y.ndim != 1 or not 1 <= y.size <= 1600 or y.dtype.kind not in "biuf"
            or not np.all((y == 0) | (y == 1))):
        raise ValueError("Expected one fragment of 1 to 1600 bits")
    return y.astype(np.int64, copy=False)


def _words(y, w, low):
    powers = 1 << np.arange(w)
    return y[:len(y)//w*w].reshape(-1, w) @ (powers if low else powers[::-1])


def _rank(words, w, private):
    """Each completed word uses the distribution frozen at the start of that group."""
    size = 1 << w
    unit = max(8, size//4)
    base = 4*unit//size
    n = np.arange(len(words))
    if private:
        past = n[None, :] < n[:, None]
        less = np.count_nonzero(past & (words[None, :] < words[:, None]), axis=1)
        ties = np.count_nonzero(past & (words[None, :] == words[:, None]), axis=1)
    else:
        n = less = ties = np.zeros_like(n)
    left = (words*base + less*unit)[:, None]
    mass = (base + ties*unit)[:, None]
    step = ((n+4)*unit//8)[:, None]
    overlaps = np.maximum(0, np.minimum(left+mass, (_RANK+1)*step) - np.maximum(left, _RANK*step))
    a, rest = np.divmod(256*overlaps, mass)
    order = np.argsort(-rest, axis=1, kind="stable")
    a += np.argsort(order, axis=1) < (256-a.sum(axis=1, keepdims=True))
    return a


def counts(y):
    """Integer event totals in units of 1/65536. Exclude partial groups."""
    y = _bits(y)
    result = np.empty((32, 8, 8), dtype=np.uint32)
    for m, (w, low) in enumerate(_REPS):
        a = _rank(_words(y, w, low), w, True)
        result[m] = a[:-1].T @ a[1:]
    return result


def normalize(counts, volume=1):
    """Complete both margins, smooth and quantize independently for each table."""
    x = np.asarray(counts)
    if (x.shape[-2:] != (8, 8) or x.dtype.kind not in "iu" or np.any(x < 0)
            or np.any(x > 65536*32768) or np.ndim(volume) or not 0 < volume <= 8):
        raise ValueError("Invalid event statistics or volume")
    c = x.astype(np.float64)/65536/volume
    r, s = c.sum(axis=-1, keepdims=True), c.sum(axis=-2, keepdims=True)
    m = np.maximum(r.max(axis=-2, keepdims=True), s.max(axis=-1, keepdims=True))
    deficit = (m-r).sum(axis=-2, keepdims=True)
    c += (m-r)*(m-s)/np.where(deficit > 0, deficit, 1)
    weights = (c+1/8)/(m+1)*(15/16)+1/128
    return _quantize(weights)


def _quantize(weights):
    q = np.empty(weights.shape, dtype=np.int64)
    block = np.floor(_SCALE*weights[..., :7, :7]).astype(np.int64)
    q[..., :7, :7] = block
    q[..., 7, :7] = _SCALE-block.sum(axis=-2)
    q[..., :7, 7] = _SCALE-block.sum(axis=-1)
    q[..., 7, 7] = _SCALE-q[..., 7, :7].sum(axis=-1)
    if (np.any(q <= 0) or np.any(q.sum(axis=-1) != _SCALE)
            or np.any(q.sum(axis=-2) != _SCALE)):
        raise ArithmeticError("Rank table lost positive uniform margins")
    return q.astype(np.uint16)


def _masses(words, w, low, private, group, pos, prefix):
    """Integrate each candidate over rank bins without expanding the alphabet.

    Concatenate uniform prior mass and one spike per previous observation in
    value order. Put spikes at each value before its uniform contribution.
    At each bin edge count matching completed spikes, any partial spike and
    the matching portion of uniform mass. The latter is periodic in value.
    """
    size = 1 << w
    unit = max(8, size//4)
    base = 4*unit//size
    n = np.arange(group[-1]+1) if private else np.zeros(1, dtype=np.int64)
    g = group if private else np.zeros_like(group)
    edge = (n[:, None]+4)*(unit//8)*np.arange(9)
    if private:
        index = np.arange(len(words)+1)
        earlier = np.sort(np.where(index < n[:, None], np.r_[words, size], size), axis=1)
        starts = base*earlier+index*unit
        # A sentinel at S may begin at the last edge but never contributes.
        done = np.count_nonzero(starts[:, :, None]+unit <= edge[:, None, :], axis=1)
        partial = np.clip(edge-np.take_along_axis(starts, done, axis=1), 0, unit)
        uniform = edge-done*unit-partial
    else:
        uniform = edge
    period = (1 << (pos+1)) if low else np.full_like(pos, size)
    length = np.ones_like(pos) if low else (1 << (w-pos-1))
    offset = (1 << pos) if low else length
    blocks, tail = np.divmod(uniform[g], base*period[:, None])
    complete = blocks*(length*base)[:, None]
    if private:
        residues = earlier[g] % period[:, None]

    def candidate(first):
        mass = complete + np.clip(tail-first[:, None]*base, 0, (length*base)[:, None])
        if private:
            matched = (residues >= first[:, None]) & (residues < (first+length)[:, None])
            history = np.pad(np.cumsum(matched, axis=1), ((0, 0), (1, 0)))
            mass += unit*np.take_along_axis(history, done[g], axis=1)
            mass += partial[g]*np.take_along_axis(matched, done[g], axis=1)
        return np.diff(mass, axis=1)

    return np.stack((candidate(prefix), candidate(prefix+offset)))


def _record(y, w, low, private):
    words = _words(y, w, low)
    a = _rank(words, w, private)
    group, pos = np.divmod(np.arange(len(y)), w)
    shift = pos if low else w-1-pos
    placed = y << shift
    parts = np.pad(placed, (0, (-len(y)) % w)).reshape(-1, w)
    prefix = parts.cumsum(axis=1).ravel()[:len(y)]-placed
    masses = _masses(words, w, low, private, group, pos, prefix)
    return dict(masses=masses, group=group, prior=np.vstack((np.full(8, 32), a)))


def features(y):
    """Cache exact private geometry for each visit and its uniform ablation."""
    y = _bits(y)
    return dict(y=y, rows=[_record(y, w, low, True) for w, low in _REPS],
                uniform=[_record(y, w, low, False) for w, low in _REPS])


def _tables(tables):
    q = np.asarray(tables)
    if (q.ndim != 4 or not 1 <= len(q) <= 140 or q.shape[1:] != (32, 8, 8)
            or q.dtype != np.uint16 or not np.all(q > 0)
            or np.any(q.sum(axis=-1) != _SCALE) or np.any(q.sum(axis=-2) != _SCALE)):
        raise ValueError("Expected a batch of positive uint16 copula tables")
    return q.astype(np.int64)


def _wire(pair):
    # Total mass < 3.3M * 256 * 16384. Even after shifting it fits in int64.
    den = pair[0]+pair[1]
    return np.clip(((pair[1] << 16)+den//2)//den, 1, 65535).astype(np.int32)


def _members(rows, tables):
    result = np.empty((len(rows[0]["group"]), len(tables), 32), dtype=np.int32)
    for m, row in enumerate(rows):
        prediction = row["prior"] @ tables[:, m]
        values = np.einsum("bti,kti->btk", row["masses"], prediction[:, row["group"]])
        result[:, :, m] = _wire(values)
    return result


def members(f, tables):
    """All wire paths indexed by tick, historical law, representation."""
    return _members(f["rows"], _tables(tables))


def _mix(y, q):
    return mixture(y, np.ascontiguousarray(q)).astype(np.int32)


def paths(f, tables):
    q = members(f, tables)
    return np.column_stack([_mix(f["y"], row) for row in q.transpose(1, 0, 2)])


def fixed(f):
    """Independence and an online law using only earlier completed pairs."""
    y = f["y"]
    independent = np.empty((len(y), 32), dtype=np.int32)
    online = np.empty_like(independent)
    for m, row in enumerate(f["rows"]):
        prior, group, masses = row["prior"], row["group"], row["masses"]
        independent[:, m] = _wire(masses.sum(axis=-1))
        history = np.zeros((len(prior), 8, 8), dtype=np.int64)
        history[2:] = prior[1:-1, :, None]*prior[2:, None, :]
        tables = normalize(history.cumsum(axis=0)).astype(np.int64)
        prediction = np.einsum("gi,gij->gj", prior, tables)
        online[:, m] = _wire(np.einsum("bti,ti->bt", masses, prediction[group]))
    return np.column_stack((_mix(y, independent), _mix(y, online)))


def controls(f, foreign, local, seed, cache=None):
    """Columns 147–156, with identical fitted tables wherever specified."""
    y = f["y"]
    fixed_paths = fixed(f) if cache is None else cache
    perm = np.random.Generator(np.random.PCG64(seed)).permutation(8)
    tables = np.stack((local, foreign, foreign[:, perm], foreign.swapaxes(1, 2)))
    bank = members(f, tables)
    local_path, original, shuffled, transposed = [_mix(y, r) for r in bank.transpose(1, 0, 2)]
    uniform = _mix(y, _members(f["uniform"], _tables(foreign[None]))[:, 0])
    high = _mix(y, bank[:, 1, ::2])
    low = _mix(y, bank[:, 1, 1::2])
    return np.column_stack((fixed_paths, local_path, uniform, original, shuffled,
                            transposed, high, low, np.full(len(y), 32768, dtype=np.int32)))
