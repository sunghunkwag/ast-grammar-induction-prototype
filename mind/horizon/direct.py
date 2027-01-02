"""Second, integer-count implementation of delayed subspace fitting and private replay."""
import numpy as np
from scipy.linalg import eigh

_WIDTH = np.arange(2,18)
_OFFSET = np.cumsum(_WIDTH)-_WIDTH
_SLOTS = int(_WIDTH.sum())
_BITS = np.array([8,4,2,1],np.int32)


def _bits(y):
    a = np.asarray(y)
    if (a.ndim!=1 or a.dtype.kind not in "biu" or not 1<=len(a)<=1600
            or not ((a==0)|(a==1)).all()):
        raise ValueError("Expected a bounded stream of bits")
    return a.astype(np.int32,copy=False)


def _lagged(y):
    lagged = np.zeros((len(y),16),np.int32)
    for k,w in enumerate(_WIDTH):
        lagged[w:,k] = y[:-w]
    return lagged


def _delta(y):
    return y[:,None]^_lagged(y)


def _scale(g):
    # Every covariance numerator fits in signed int64, as does its squared
    # sum. The product by 2^24 requires a wider integer before division.
    d = int(np.trace(g))
    if not d:
        return np.zeros_like(g)
    return np.array([((int(v)<<24)+d//2)//d for v in g.flat],np.int64).reshape(16,16)


def train(y):
    """Build simultaneous and temporally displaced products of fully closed windows."""
    y = _bits(y)
    n = len(y)-40
    grams = np.zeros((4,16,16),np.int64)
    if n<=0:
        return grams
    z = _delta(y).astype(np.int64)
    for k in range(16):
        # Window ending at t+7, history in most-recent-first order.
        r = np.lib.stride_tricks.sliding_window_view(z[17:,k],24)
        x,t = r[:,15::-1],r[:,16:]
        # For 0/1 input the centered signed cross-product is 4 times
        # the centered binary product. Circular pairing preserves both sums.
        means = np.outer(x.sum(axis=0),t.sum(axis=0))
        normal = 4*(n*(x.T@t)-means)
        shift = 4*(n*(x.T@np.roll(t,-(n//2),axis=0))-means)
        for g,c in zip(grams,(normal,shift,normal[:,:1],normal[:,1:]),strict=True):
            g += c@c.T
    return np.stack([_scale(g) for g in grams])


def _quantize(p):
    return np.floor(p*4096+.5).astype(np.int64)


def axis():
    return np.diag(np.array([4096]*4+[0]*12,dtype=np.int64))


def random_map():
    a = 2*np.random.default_rng(89431).integers(0,2,(16,4))-1
    return _quantize(a@np.linalg.solve(a.T@a,a.T))


def fit(stats):
    a = np.asarray(stats)
    if (a.ndim<2 or a.shape[-2:]!=(16,16) or a.dtype.kind not in "iu"
            or not np.array_equal(a,a.swapaxes(-1,-2))):
        raise ValueError("Expected symmetric Gram matrices")
    stabilizer = np.diag(np.arange(16,0,-1))/1024
    out = np.empty(a.shape,np.int64)
    for j in np.ndindex(a.shape[:-2]):
        eig,v = eigh(a[j]+stabilizer,driver="evr")
        if not eig[-4]>eig[-5]:
            raise ArithmeticError("Unresolved fourth eigenspace")
        out[j] = _quantize(v[:,-4:]@v[:,-4:].T)
    return out


def _history(z):
    # One row per tick. The running label at that row is excluded.
    padded = np.pad(z,((16,0),(0,0)))
    return np.lib.stride_tricks.sliding_window_view(padded,16,axis=0)[:-1,:,::-1]


def _project(x,maps):
    p = np.asarray(maps)
    if (p.ndim!=3 or not len(p) or p.shape[1:]!=(16,16) or p.dtype.kind not in "iu"
            or (p>4096).any() or (p< -4096).any()):
        raise ValueError("Invalid projection")
    rows = p[:,:4].astype(np.int32).reshape(-1,16)
    # The maximum absolute dot product is 16*4096.
    pred = (2*x.reshape(-1,16)-1)@rows.T
    keys = (pred.reshape(len(x),16,len(p),4)>0)@_BITS
    return keys.transpose(0,2,1).copy()


def addresses(y,maps):
    return _project(_history(_delta(_bits(y))),maps)


def _wire(a,b,lag):
    numerator = np.where(lag,b-a,a)
    return np.clip(((numerator<<16)+b//2)//b,512,65024)


def _counts(lag,z,read,write,slots,initial=None,t0=0):
    n = read.shape[1]
    if initial is None:
        # Row index = policy * slot count + local address at each position.
        state = (np.zeros((_SLOTS,2),np.int64),np.zeros((n*slots,2),np.int64))
    else:
        state = initial
    pos,local = state
    policies = np.arange(n,dtype=np.int64)[:,None]*slots
    codes = np.empty(read.shape,np.int32)
    for i,previous in enumerate(lag):
        p = _OFFSET+(i+t0)%_WIDTH
        total,sums = pos[p].T
        visits,changes = local[policies+read[i]].transpose(2,0,1)
        a = changes*(total+1)+2*sums+1
        b = (visits+2)*(total+1)
        codes[i] = _wire(a,b,previous)
        # The previous bit is known at issue time. Only now do we use z[i]
        # as an observation. All destination cells have distinct positions.
        update = policies+write[i]
        pos[p,0] += 1
        pos[p,1] += z[i]
        local[update,0] += 1
        local[update,1] += z[i]
    return codes,state


def _fragment(y,p,mode,offset=0,initial=None):
    z = _delta(y)
    keys = _project(_history(z),p)
    plain = (_history(z)[:,:,:4]@_BITS)[:,None,:]
    start = 0 if not offset else min(offset,33)
    rows = np.arange(offset,offset+len(y)-start)
    shift = 16*(_OFFSET+rows[:,None]%_WIDTH)[:,None,:]
    read = (plain if mode=="write" else keys)[start:]+shift
    write = (plain if mode=="read" else keys)[start:]+shift
    read,write = np.broadcast_arrays(read,write)
    return _counts(_lagged(y)[start:],z[start:],read,write,_SLOTS*16,initial,offset)


def members(y,maps,mode="horizon",wake=None):
    """Replay with an optional private count and 33-bit history round trip."""
    y = _bits(y)
    if mode not in ("horizon","read","write","permute","immediate","late"):
        raise ValueError("Unknown projection mode")
    if wake is None:
        return _fragment(y,maps,mode)[0]
    if not isinstance(wake,(int,np.integer)) or not 0<wake<len(y):
        raise ValueError("Invalid wake position")
    early,state = _fragment(y[:wake],maps,mode)
    packet = [a.astype("<i8").tobytes() for a in state]
    saved = y[max(0,wake-33):wake].astype("u1").tobytes()
    del state
    restored = tuple(np.frombuffer(buf,dtype="<i8").reshape(-1,2).copy() for buf in packet)
    tail = np.r_[np.frombuffer(saved,dtype="u1"),y[wake:]]
    late,_ = _fragment(tail,maps,mode,wake,restored)
    return np.concatenate([early,late])


def controls(y):
    y = _bits(y)
    t = np.arange(len(y))[:,None]
    pos = t%_WIDTH+_OFFSET
    z = _delta(y)
    history = _history(z)
    full = (history@(1<<np.arange(15,-1,-1)))+65536*pos
    # Bound the sparse full-address bank by its maximum possible visits.
    # Assign a new slot only the first time its past history is observed.
    cells = {}
    slots = [cells.setdefault(k,len(cells)) for k in full.ravel().tolist()]
    key = np.asarray(slots).reshape(len(y),1,16)
    q,_ = _counts(_lagged(y),z,key,key,16*len(y))
    visits = t//_WIDTH
    changes = np.zeros_like(visits)
    for k,w in enumerate(_WIDTH):
        for j in range(w):
            changes[j::w,k] = np.cumsum(z[j::w,k])-z[j::w,k]
    base = _wire(2*changes+1,2*(visits+1),_lagged(y))
    # Each refit has its own reconstructed counts from tick zero. Its
    # earlier forecasts are discarded, leaving the issued prefix unchanged.
    maps = [axis(),random_map()]+[fit(train(y[:n])[0]) for n in range(128,len(y),128)]
    bank = members(y,np.stack(maps))
    replay = bank[np.arange(len(y)),np.where(t[:,0]<128,0,t[:,0]//128+1)]
    return np.stack((replay,bank[:,0],bank[:,1],q[:,0],base),axis=1).astype(np.int32)
