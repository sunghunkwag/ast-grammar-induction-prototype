"""Delayed predictive subspaces and private change counts for the external judge."""
import numpy as np

from hiring.controls import check

WIDTHS = np.arange(2, 18)
# Position identifiers are disjoint across widths.
STARTS = WIDTHS.cumsum() - WIDTHS
POSITIONS = int(WIDTHS.sum())
Q = 4096
TRACE = 1 << 24
_LIMIT = 1600
# A centered cross-product is n^2 times a covariance of two signs.
# Its magnitude is at most n^2. This bounds even the full summed trace.
check(16 * 16 * 8 * (_LIMIT-40)**4 < 2**63, "Unsafe integer trace")


def _bits(y):
    a = np.asarray(y)
    check(a.ndim == 1 and 0 < a.size <= _LIMIT and a.dtype.kind in "biu" and
          ((a == 0) | (a == 1)).all(), "Expected a bounded raw-bit fragment")
    return a.astype(np.uint8, copy=False)


def _lagged(y):
    """The oldest missing bit and all other missing bits are zero."""
    history = np.pad(y, (17, 0))
    return history[np.arange(17, 17+len(y))[:, None] - WIDTHS]


class WindowQueue:
    """Bounded change log with an implicit queue of up to seven open windows.

    Only the last 17 raw observations are needed to continue the log. Closed
    windows are kept for permutation at segment close. The input cannot exceed
    1,600 bits even when using a full recipient prefix for replay.
    """
    def __init__(self):
        self.tail = np.zeros(17, np.uint8)
        self.changes = np.empty((_LIMIT, 16), np.uint8)
        self.size = 0

    def push(self, disclosed):
        part = _bits(disclosed)
        end = self.size + len(part)
        check(end <= _LIMIT, "Full historical segment")
        buf = np.concatenate((self.tail,part))
        previous = buf[np.arange(17, len(buf))[:, None]-WIDTHS]
        self.changes[self.size:end] = part[:, None] ^ previous
        self.tail = buf[-17:].copy()
        self.size = end

    @property
    def pending(self):
        return tuple(range(max(33,self.size-7),self.size))

    def save(self):
        return self.tail.tobytes() + self.changes[:self.size].tobytes()

    @classmethod
    def restore(cls, record):
        raw = np.frombuffer(record, dtype=np.uint8)
        size, extra = divmod(raw.size-17,16)
        check(not extra and 0 <= size <= _LIMIT and (raw <= 1).all(), "Invalid queue")
        q = cls()
        q.size = size
        q.tail[:] = raw[:17]
        q.changes[:size] = raw[17:].reshape(size,16)
        return q

    def examples(self):
        """Each row has 16 history bits and eight already disclosed outcomes."""
        check(self.size >= 41, "No complete window")
        z = 2*self.changes[17:self.size].T.astype(np.int64)-1
        rows = np.lib.stride_tricks.sliding_window_view(z,24,axis=1)
        check(rows.shape == (16,self.size-40,24), "Delayed enrollment")
        return rows[:,:,15::-1],rows[:,:,16:]


def _normalize(matrix):
    trace = int(matrix.trace())
    if not trace:
        return np.zeros((16,16), np.int64)
    # Widen before multiplying by the quantization scale.
    return np.array([(int(v)*TRACE + trace//2)//trace for v in matrix.flat],
                    dtype=np.int64).reshape(16,16)


def _gram(cross):
    return (cross @ cross.swapaxes(1,2)).sum(axis=0)


def train(y,wake=None):
    """Historical statistics in Horizon, Permute, Immediate, Late order."""
    y = _bits(y)
    queue = WindowQueue()
    if wake is not None:
        check(0 < wake < len(y), "Invalid training restart")
        queue.push(y[:wake])
        queue = WindowQueue.restore(queue.save())
        y = y[wake:]
    queue.push(y)
    if queue.size < 41:
        return np.zeros((4,16,16),np.int64)
    x,targets = queue.examples()
    n = x.shape[1]
    offset = x.sum(axis=1)[:,:,None] * targets.sum(axis=1)[:,None,:]
    xt = x.swapaxes(1,2)
    c = n*(xt @ targets)-offset
    shifted = n*(xt @ np.roll(targets,-(n//2),axis=1))-offset
    first,late = _gram(c[:,:,:1]),_gram(c[:,:,1:])
    return np.stack([_normalize(a) for a in (first+late,_gram(shifted),first,late)])


def _project(v):
    return np.floor(Q*(v @ v.swapaxes(-1,-2)) + .5).astype(np.int64)


def fit(stats):
    a = np.asarray(stats)
    check(a.shape[-2:] == (16,16) and a.dtype.kind in "iu" and
          np.array_equal(a,a.swapaxes(-1,-2)) and
          ((a >= -64*TRACE) & (a <= 64*TRACE)).all(), "Invalid historical matrix")
    b = a.astype(np.float64) + np.diag(np.arange(16,0,-1)/1024)
    eig,v = np.linalg.eigh(b)
    tolerance = 64*np.finfo(float).eps*np.maximum(1.,np.max(np.abs(eig),axis=-1))
    check(np.all(eig[...,-4]-eig[...,-5] > tolerance), "Unresolved rank-four eigengap")
    return _project(v[...,-4:])


def axis():
    return np.diag(np.r_[np.full(4,Q,dtype=np.int64),np.zeros(12,np.int64)])


def random_map():
    draw = 2*np.random.default_rng(89431).integers(0,2,(16,4))-1
    vectors,r = np.linalg.qr(draw)
    check(np.all(np.abs(r.diagonal()) > 1e-10), "Degenerate random subspace")
    return _project(vectors)


def _maps(maps):
    a = np.asarray(maps)
    check(a.ndim == 3 and a.shape[1:] == (16,16) and 0 < len(a) <= 136
          and a.dtype.kind in "iu" and ((a >= -Q) & (a <= Q)).all(), "Invalid maps")
    return a.astype(np.int32,copy=False)


def _history(z):
    """Pack recent changes low bit first, excluding the current change."""
    past = np.lib.stride_tricks.sliding_window_view(np.pad(z,((16,0),(0,0))),16,axis=0)
    return past[:-1] @ (1 << np.arange(15,-1,-1))


_SIGNS = (2*((np.arange(256)[:,None] >> np.arange(8)) & 1)-1).astype(np.int32)


def _addresses(keys,p):
    # Split dot products into signed low and high byte contributions. Only
    # reconstructed coordinates 0 to 3 enter the four-bit memory address.
    result = np.zeros((len(keys),len(p),16),dtype=np.uint8)
    lo,hi = keys & 255,keys >> 8
    for j in range(4):
        left = _SIGNS @ p[:,j,:8].T
        right = _SIGNS @ p[:,j,8:].T
        result *= 2
        result += (left[lo]+right[hi] > 0).transpose(0,2,1)
    return result


def addresses(y,maps):
    x = _bits(y)
    return _addresses(_history(x[:,None]^_lagged(x)),_maps(maps))


def _issue(numerator,denominator,previous):
    # Complement before rounding so ties on the raw bit round upwards.
    value = np.where(previous,denominator-numerator,numerator)
    return np.clip((65536*value + denominator//2)//denominator,512,65024)


def _bank(x,p,mode,wake=None):
    """Advance recipients on the same observations, keeping counts separate."""
    exact = mode == "full"
    size = 65536 if exact else 16
    # Two private counters per width, position and address. Full runs once.
    count = np.zeros((2,len(p)*POSITIONS*size),np.uint16)
    position = np.zeros((2,POSITIONS),np.int64)
    out = np.empty((len(x),len(p),16),np.int32)
    prior = np.empty((len(x),16),np.int32)
    prefix = np.empty(0,np.uint8)
    panel = np.arange(len(p))[:,None]*POSITIONS
    start = 0
    for end in ([len(x)] if wake is None else [wake,len(x)]):
        buf = np.concatenate((prefix,x[start:end]))
        earlier = _lagged(buf)
        z = buf[:,None]^earlier
        key = _history(z)[len(prefix):]
        table = key[:,None] if exact else _addresses(key,p)
        if mode in ("read","write"):
            plain = _addresses(key,axis()[None].astype(np.int32))
        read = plain if mode == "write" else table
        write = plain if mode == "read" else table
        for j,t in enumerate(range(start,end)):
            where = STARTS + t % WIDTHS
            base = size*(panel+where)
            S,N = position[:,where]
            s,n = count[:,base+read[j]]
            source = earlier[len(prefix)+j]
            out[t] = _issue(s*(N+1)+2*S+1,(n+2)*(N+1),source)
            prior[t] = _issue(2*S+1,2*(N+1),source)
            # Each address is unique within a tick by panel and width.
            update = base+write[j]
            bit = z[len(prefix)+j]
            count[0,update] += bit
            count[1,update] += 1
            position[0,where] += bit
            position[1,where] += 1
        if end != len(x):
            # Boundary holes are represented by the shorter prefix itself.
            prefix = np.frombuffer(buf[-33:].tobytes(),np.uint8).copy()
            count = np.frombuffer(count.astype("<u2").tobytes(),"<u2").reshape(count.shape).copy()
            position = np.frombuffer(position.astype("<i8").tobytes(),"<i8").reshape(2,-1).copy()
            start = end
    return out,prior


def members(y,maps,mode="horizon",wake=None):
    x = _bits(y)
    check(mode in ("horizon","permute","immediate","late","read","write"), "Invalid mode")
    check(wake is None or 0 < wake < len(x), "Invalid forecast restart")
    return _bank(x,_maps(maps),mode,wake)[0]


def controls(y):
    """Replay, Axis, Random, Full and Position, before causal width mixing."""
    x = _bits(y)
    plain,random = members(x,np.stack([axis(),random_map()])).transpose(1,0,2)
    full,prior = _bank(x,axis()[None],"full")
    replay = plain.copy()
    for t in range(128,len(x),128):
        projection = fit(train(x[:t])[0])
        end = min(t+128,len(x))
        replay[t:end] = members(x[:end],projection[None])[t:end,0]
    return np.stack([replay,plain,random,full[:,0],prior],axis=1)
