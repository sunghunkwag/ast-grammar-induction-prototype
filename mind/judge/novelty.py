"""Home opportunity pricing for first appearances and dictionary returns."""
import numpy as np

from interleave.mix import mixture

_WIDTHS = range(2, 18)
_EXTRA = 1 << 20
# Leaf by node, columns for left (0) or right (1). -1 denotes an unvisited node.
_ROUTE = np.array([[0, -1, -1, -1],
                   [1,  0,  0, -1],
                   [1,  0,  1, -1],
                   [1,  1, -1,  0],
                   [1,  1, -1,  1]])


def _bits(y):
    y = np.asarray(y)
    if (y.ndim != 1 or not 1 <= y.size <= 1600 or y.dtype.kind not in "biuf"
            or not np.all((y == 0) | (y == 1))):
        raise ValueError("Expected 1 to 1600 raw bits")
    return y.astype(np.int64, copy=False)


def _events(y, w):
    """Parallel dictionary snapshots. A row uses only strictly earlier groups."""
    bits = np.pad(y, (0, -len(y) % w)).reshape(-1, w)
    n = len(bits)
    index = np.arange(n)
    shifts = np.arange(w-1, -1, -1)
    # The compressed column index is for storage only. Columns with zero past
    # occurrences never participate in the dictionary or its token allocation.
    words = bits @ (1 << shifts)
    entries, col = np.unique(words, return_inverse=True)
    hit = (words[:, None] == entries)
    times = hit*(index[:, None]+1)
    last = np.zeros_like(times)
    last[1:] = np.maximum.accumulate(times[:-1], axis=0)
    size = hit.cumsum(axis=0)-hit
    age = index[:, None]+1-last
    labels = np.select((size == 0, age == 1, age <= 4, size >= 2), (0, 1, 2, 3), default=4)
    event = labels[index, col]
    distinct = (size > 0).sum(axis=1)
    occupied = np.column_stack([distinct < 1 << w, *((labels == i).any(axis=1) for i in range(1,5))])
    new, now, recent, frequent, once = occupied.T
    left = np.column_stack((new, now | recent, now, frequent))
    right = np.column_stack((distinct > 0, frequent | once, recent, once))

    # Previous event and first appearances during the preceding eight groups.
    total = np.r_[0, (event == 0).cumsum()]
    b = np.searchsorted([1, 2, 4], total[index]-total[np.maximum(0, index-8)], side="right")
    e = np.minimum(3, np.r_[0, event[:-1]])
    f = (distinct > 0) & (2*(size >= 2).sum(axis=1) >= distinct)
    context = 8*b + 2*e + f
    updates = (_ROUTE[event, :, None] == np.arange(2)) & (left & right)[:, :, None]
    if len(y) % w:
        updates[-1] = False
    return dict(bits=bits, labels=labels, values=(entries[:, None] >> shifts) & 1,
                context=context, updates=updates, left=left, right=right)


def counts(y):
    """Count eligible decisions on realized paths in complete groups only."""
    y = _bits(y)
    table = np.zeros((16, 32, 4, 2), dtype=np.uint16)
    for r, w in enumerate(_WIDTHS):
        e = _events(y, w)
        np.add.at(table[r], e["context"], e["updates"])
    return table


def normalize(counts, volume=1):
    """Quantize smoothed left probabilities by exact integer round-half-up."""
    x = np.asarray(counts)
    if (x.shape[-2:] != (4, 2) or x.dtype.kind not in "iu" or np.any(x < 0)
            or np.any(x > 65535) or np.ndim(volume) or not 0 < volume <= 8
            or 8*volume != int(8*volume)):
        raise ValueError("Unexpected node counts or training volume")
    left, right = (x.astype(np.int64)*8 + int(8*volume)).transpose(-1, *range(x.ndim-1))
    total = left+right
    return np.clip((256*left + total//2)//total, 1, 255).astype(np.uint8)


def _geometry(e, ticks):
    """Full candidate masses minus observed entries give the novel component."""
    bits, values, labels = e["bits"], e["values"], e["labels"]
    n, w = bits.shape
    prior = np.zeros_like(bits)
    prior[1:] = bits[:-1]
    changes = np.zeros_like(bits)
    changes[2:] = np.cumsum(bits[1:-1] != bits[:-2], axis=0)
    transitions = np.maximum(np.arange(n)-1, 0)[:, None]
    a = 2*np.where(prior, transitions-changes, changes)+1
    den = 2*transitions+2
    # Track token allocation down the realized prefixes and down the paths
    # of dictionary entries. There is no need to enumerate unseen words.
    extra = np.full(n, _EXTRA)
    leaf_extra = np.full(labels.shape, _EXTRA)
    candidate = np.zeros((2, 2, n, w, 5), dtype=np.int64)
    for j in range(w):
        one = (extra*a[:, j] + den[:, 0]//2)//den[:, 0]
        half = 1 << (w-1-j)
        candidate[0, 0, :, j, 0] = half+extra-one
        candidate[0, 1, :, j, 0] = half+one
        candidate[1, :, :, j, 0] = half
        extra = np.where(bits[:, j], one, extra-one)
        mass = (leaf_extra*a[:, j, None] + den//2)//den
        leaf_extra = np.where(values[:, j], mass, leaf_extra-mass)
    weights = leaf_extra+1
    # The first axis selects the learned private distribution or a flat one.
    # Split the mass of matching entries off from the full prefix total.
    matches = labels > 0
    for j in range(w):
        for k in range(1, 5):
            belongs = matches & (labels == k)
            for bit in (0, 1):
                keep = belongs & (values[:, j] == bit)
                candidate[0, bit, :, j, k] = (keep*weights).sum(axis=1)
                candidate[1, bit, :, j, k] = keep.sum(axis=1)
        matches &= bits[:, j, None] == values[:, j]
    candidate[..., 0] -= candidate[..., 1:].sum(axis=-1)
    if np.any(candidate < 0):
        raise ArithmeticError("Inconsistent prefix mass")
    totals = candidate[:, :, :, 0, :].sum(axis=1)
    group = np.arange(ticks)//w
    return dict(mass=candidate.reshape(2, 2, n*w, 5)[:, :, :ticks], group=group,
                total=totals[:, group])


def _record(y, w):
    e = _events(y, w)
    ctx = e["context"]
    index = np.arange(len(ctx))
    past = np.zeros((len(ctx)+1, 32, 4, 2), dtype=np.uint16)
    past[index+1, ctx] = e["updates"]
    online = normalize(past.cumsum(axis=0)[index, ctx])
    return dict(**_geometry(e, len(y)), online=online, context=ctx,
                left=e["left"], right=e["right"])


def features(y):
    """Cache private geometry separately for all 16 clocks."""
    y = _bits(y)
    return dict(y=y, rows=[_record(y, w) for w in _WIDTHS])


def _laws(tables):
    q = np.asarray(tables)
    if (q.ndim != 4 or not 1 <= len(q) <= 140 or q.shape[1:] != (16, 32, 4)
            or q.dtype != np.uint8 or np.any(q == 0)):
        raise ValueError("Expected positive uint8 event laws")
    return q


def _leaves(row, codes):
    """Left/right choices include only occupied children."""
    left, right = row["left"][:, None], row["right"][:, None]
    l = np.where(left, np.where(right, codes/256., 1.), 0.)
    r = np.where(right, 1.-l, 0.)
    recent = r[..., 0]*l[..., 1]
    older = r[..., 0]*r[..., 1]
    return (l[..., 0], recent*l[..., 2], recent*r[..., 2],
            older*l[..., 3], older*r[..., 3])


def _wire(zero, one):
    return np.floor((one/(zero+one))*65536 + .5).clip(1, 65535).astype(np.int32)


def _predict(row, codes, flat=False):
    weights = _leaves(row, codes)
    group = row["group"]
    mass = row["mass"][int(flat)]
    total = np.maximum(1, row["total"][int(flat)])
    accum = np.zeros((2, len(group), len(codes[0])))
    for k, p in enumerate(weights):
        # Preserve the registered operation order even at half-wire ties.
        accum += p[group]*mass[:, :, k, None]/total[:, k, None]
    return _wire(*accum)


def members(f, laws):
    """Member wire codes indexed by tick, historical fit and width."""
    laws = _laws(laws)
    q = np.empty((len(f["y"]), len(laws), 16), dtype=np.int32)
    for k, row in enumerate(f["rows"]):
        q[:, :, k] = _predict(row, laws[:, k].transpose(1, 0, 2)[row["context"]])
    return q


def fixed(f):
    """Prefix, online, fixed recency and fair branch member codes."""
    q = np.empty((len(f["y"]), 4, 16), dtype=np.int32)
    for k, row in enumerate(f["rows"]):
        q[:, 0, k] = _wire(*row["mass"][0].sum(axis=-1))
        online = row["online"]
        fixed_recency = np.broadcast_to([128, 192, 192, 128], online.shape)
        codes = np.stack((online, fixed_recency, np.full_like(online, 128)), axis=1)
        q[:, 1:, k] = _predict(row, codes)
    return q


def control_members(f, foreign, local, seed, cache=None):
    """The ten width banks in registered order for a single paired visit."""
    tables = _laws(np.stack((foreign, local)))
    shuffle = np.random.Generator(np.random.PCG64(seed)).permutation(32)
    q = np.empty((len(f["y"]), 10, 16), dtype=np.int32)
    q[:, [0, 1, 3, 9]] = fixed(f) if cache is None else cache
    for k, row in enumerate(f["rows"]):
        ctx = row["context"]
        orig = tables[0, k, ctx]
        shuffled = tables[0, k, shuffle[ctx]]
        first = np.arange(4) == 0
        online = row["online"]
        codes = np.stack((tables[1, k, ctx], orig, shuffled,
                          np.where(first, online, orig), np.where(first, orig, online)), axis=1)
        q[:, [2, 4, 5, 6, 7], k] = _predict(row, codes)
        q[:, 8, k] = _predict(row, orig[:, None], flat=True)[:, 0]
    return q


def controls(f, foreign, local, seed, cache=None):
    bank = control_members(f, foreign, local, seed, cache)
    return np.column_stack([mixture(f["y"], np.ascontiguousarray(q))
                            for q in bank.transpose(1, 0, 2)]).astype(np.int32)
