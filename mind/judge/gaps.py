"""Independent, batched raw-bit judge for competing return clocks."""
import numpy as np

from interleave.mix import mixture
from judge.novelty import _bits, _WIDTHS, _EXTRA
from judge.spectrum import _tree


def normalize(counts, volume=1, omit=None):
    """Shrink rates to the corresponding parent after projecting both counts."""
    x = np.asarray(counts)
    if (x.shape[-2:] != (151, 2) or x.dtype.kind not in 'iu'
            or (x < 0).any() or (x > 64*800*114).any() or x[..., 150, :].any()
            or (x[..., 0] > x[..., 1]).any()
            or not isinstance(volume, (int, np.integer)) or not 1 <= volume <= 8
            or omit not in (None, 'age', 'spread', 'relative')):
        raise ValueError("Invalid hazard table, volume or projection")
    v = int(volume)
    x = x[..., :150, :].astype(np.int64).reshape(*x.shape[:-2], 2, 5, 3, 5, 2)
    if ((x[..., 0].sum(axis=(-4,-3,-2,-1)) > 64*800).any()
            or (x[..., 1].sum(axis=(-4,-3,-2,-1)) > 64*800*114).any()):
        raise ValueError("Counts exceed the registered historical budget")
    if omit is not None:
        axis = {'age': -4, 'spread': -3, 'relative': -2}[omit]
        x = x.sum(axis=axis, keepdims=True)
    h, n = x[..., 0], x[..., 1]
    H = h.sum(axis=(-2,-1), keepdims=True) + v
    N = n.sum(axis=(-2,-1), keepdims=True) + 4*v
    # (51200 * (5836800+32) + 64 * 51208) * 2048 fits int64.
    top = 2048*(h*N + 8*v*H)
    bot = (n + 8*v)*H
    out = np.full((*x.shape[:-5], 151), 2048, dtype=np.uint16)
    out[..., :150].reshape(*x.shape[:-5], 2, 5, 3, 5)[...] = np.clip(
        (top + bot//2)//bot, 128, 32768)
    return out


def _snapshot(y, w, fit_only=False):
    bits = np.pad(y, (0, -len(y) % w)).reshape(-1, w)
    n = len(bits)
    t = np.arange(n)
    shifts = np.arange(w-1, -1, -1)
    # Dictionary columns reserve space only. The occurrence rank guards every
    # read. Unseen values cannot contribute to any sum or ordering.
    entries, words = np.unique(bits @ (1 << shifts), return_inverse=True)
    col = np.arange(len(entries))
    events = words[:, None] == col
    r = events.cumsum(axis=0) - events
    eligible = r >= 2
    positions = np.full((len(entries), int(r.max())+1), -1)
    positions[words, r[t, words]] = t
    def past(i):
        return np.where(r >= i, positions[col, np.maximum(0, r-i)], -1)
    last = past(1)
    age = t[:, None] - last
    intervals = np.stack([np.where(r > i, past(i)-past(i+1), 801)
                          for i in range(1,4)], axis=-1)
    intervals.sort(axis=-1)
    g = np.where(r >= 3, intervals[..., 1], intervals[..., 0])
    lo = intervals[..., 0]
    hi = intervals[t[:, None], col, np.clip(r-2, 0, 2)]
    s = (hi != lo).astype(int) + (hi > 2*lo)
    d = np.searchsorted([2,4,8,16], age, side='right')
    def classify(median, spread):
        u = ((2*age >= median).astype(int) + (age >= median)
             + (age > median) + (age > 2*median))
        return np.where(eligible, 75*(r >= 4) + 15*d + 5*spread + u, 150)
    cells = classify(g, s)
    credit = np.zeros((n, 151, 2), dtype=np.uint32)
    credit[t, cells[t, words], 0] = 1
    np.add.at(credit[:, :, 1], (t[:, None], cells), 1)
    credit[:, 150] = 0
    if len(y) % w:
        credit[-1] = 0
    if fit_only:
        return credit

    # Restrict order to eligible words. Sort each equal-count block by first
    # disclosure and wrap its last donor onto its first recipient.
    i, k = np.nonzero(eligible)
    order = np.lexsort((positions[k, 0], r[i, k], i))
    i, k = i[order], k[order]
    rotated = cells.copy()
    if len(i):
        starts = np.flatnonzero(np.r_[True, (np.diff(i) != 0) | (np.diff(r[i,k]) != 0)])
        donor = np.roll(k, 1)
        donor[starts] = k[np.r_[starts[1:], len(i)] - 1]
        mg, sp = g.copy(), s.copy()
        mg[i,k], sp[i,k] = g[i,donor], s[i,donor]
        rotated = classify(mg, sp)

    values = (entries[:, None] >> shifts) & 1
    direct = np.zeros_like(r)
    adj = np.zeros((len(entries), len(entries)), dtype=np.int64)
    for j in range(1, n):
        if j > 1:
            adj[words[j-2], words[j-1]] += 1
        direct[j] = adj[words[j-1]]
    tree, leaf = _tree(bits, values)
    return credit, bits, values, r, age, cells, rotated, direct, tree, leaf


def counts(y):
    y = _bits(y)
    return np.stack([_snapshot(y, w, True).sum(axis=0, dtype=np.uint32)
                     for w in _WIDTHS])


def _wire(z, o):
    total = z + o
    if (total <= 0).any() or total.max() > np.iinfo(np.int64).max // 65537:
        raise ArithmeticError("Invalid mass for wire conversion")
    return np.clip((65536*o + total//2)//total, 1, 65535).astype(np.int32)


def _record(y, w):
    credit, bits, values, r, age, cells, rotated, direct, tree, leaf = _snapshot(y,w)
    n = len(bits)
    t = np.arange(n)
    # Pack repeated words into slots 1..m-1. Slot zero is the combined mass
    # of unseen values and singletons, always multiplied by the neutral factor.
    eligible = r >= 2
    slot = eligible.cumsum(axis=1)
    m = int(slot.max()) + 1
    i, k = np.nonzero(eligible)
    def packed(a):
        out = np.full((n,m), 150, dtype=np.uint8)
        out[i,slot[i,k]] = a[i,k]
        return out
    c, rot = packed(cells), packed(rotated)
    paths = np.zeros((3,2,n,w,m), dtype=np.int64)
    simple = np.zeros((2,2,n,w), dtype=np.int64)
    mask = r > 0
    for j in range(w):
        half = 1 << (w-j-1)
        for bit in (0,1):
            i0, k0 = np.nonzero(mask & (values[:,j] == bit))
            freq = r[i0,k0]
            extra = 4096*freq + 16384*direct[i0,k0]
            simple[:,bit,:,j] = half
            np.add.at(simple[0,bit,:,j], i0, (1<<w)*(1024//age[i0,k0]))
            np.add.at(simple[1,bit,:,j], i0, (1<<w)*freq)
            # Start with the complete alphabet totals, then subtract the
            # eligible portion as it is moved to individual slots.
            mass = paths[:,bit,:,j]
            mass[:2,:,0] = tree[bit,:,j]
            mass[2,:,0] = half*(1+(_EXTRA>>w))
            np.add.at(mass[0,:,0], i0, extra)
            np.add.at(mass[1,:,0], i0, 4096*freq)
            np.add.at(mass[2,:,0], i0, extra)
            use = freq >= 2
            a, b = i0[use], k0[use]
            ix = slot[a,b]
            mass[0,a,ix] = leaf[a,b]+extra[use]
            mass[1,a,ix] = leaf[a,b]+4096*r[a,b]
            mass[2,a,ix] = 1+(_EXTRA>>w)+extra[use]
            mass[:,:,0] -= mass[:,:,1:].sum(axis=2)
        mask &= bits[:,j,None] == values[:,j]
    if paths.min() < 0 or m > 115:
        raise ArithmeticError("Inconsistent private masses or clock bounds")
    prior = credit.cumsum(axis=0, dtype=np.int64) - credit
    return dict(cells=c, rotated=rot, group=np.arange(len(y))//w,
                online=normalize(prior)[t[:,None],c],
                paths=paths.reshape(3,2,-1,m)[:,:,:len(y)],
                simple=_wire(simple[:,0],simple[:,1]).reshape(2,-1).T[:len(y)])


def features(y):
    y = _bits(y)
    return dict(y=y, rows=[_record(y,w) for w in _WIDTHS])


def _predict(row, weights, mode=0):
    # At most (2^20+2^17+4096*5*800) tokens times 32768 per group.
    z, o = (np.einsum('ij,ikj->ik', a, weights[row['group']], dtype=np.int64)
            for a in row['paths'][mode])
    return _wire(z,o)


def _laws(laws):
    a = np.asarray(laws)
    if (a.ndim != 3 or a.dtype != np.uint16 or a.shape[1:] != (16,151)
            or not 1 <= len(a) <= 140 or (a < 128).any() or (a > 32768).any()
            or (a[...,150] != 2048).any()):
        raise ValueError("Invalid return clock laws")
    return a


def members(f, laws):
    laws = _laws(laws)
    out = np.empty((len(f['y']),len(laws),16), dtype=np.int32)
    for k, row in enumerate(f['rows']):
        for start in range(0,len(laws),32):
            batch = laws[start:start+32,k]
            out[:,start:start+32,k] = _predict(row,batch[:,row['cells']].transpose(1,0,2))
    return out


def fixed(f):
    out = np.empty((len(f['y']),4,16), dtype=np.int32)
    for k, row in enumerate(f['rows']):
        out[:,[0,3],k] = row['simple']
        online = row['online']
        out[:,1:3,k] = _predict(row,np.stack([online,np.full_like(online,2048)],axis=1))
    return out


def control_members(f, foreign, local, seed, cache=None):
    if np.shape(foreign) != (4,16,151) or np.shape(local) != (16,151):
        raise ValueError("Unexpected control inventory")
    laws = _laws(np.concatenate((np.asarray(local)[None],foreign),axis=0))
    out = np.empty((len(f['y']),12,16), dtype=np.int32)
    out[:,[0,1,3,11]] = fixed(f) if cache is None else cache
    for k, row in enumerate(f['rows']):
        c = row['cells']
        bank = np.stack([laws[0,k,c], laws[1,k,c], laws[1,k,row['rotated']],
                         *(laws[j,k,c] for j in range(2,5))],axis=1)
        out[:,[2,4,5,6,7,8],k] = _predict(row,bank)
        for i in (1,2):
            out[:,8+i,k] = _predict(row,bank[:,1:2],i)[:,0]
    return out


def controls(f, foreign, local, seed, cache=None):
    bank = control_members(f,foreign,local,seed,cache)
    return np.column_stack([mixture(f['y'],np.ascontiguousarray(path))
                            for path in bank.transpose(1,0,2)]).astype(np.int32)
