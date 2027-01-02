"""External, causal opportunity calculation for private recursive regression."""
import numpy as np

from interleave.mix import mixture
from judge.cycle import LOSS
from judge.novelty import _bits

_WIDTHS = np.arange(2,18)
_BASE = _WIDTHS*(_WIDTHS-1)//2-1
_ACTIONS = np.arange(17)
_GROUPS = np.array([0,1,1,2,2,2,3,3,3])
_PRECISION = np.full((17,10),8.,dtype=np.float64)
_PRECISION[1:,1:] = np.where((np.arange(16)[:,None]>>_GROUPS)&1,1.,64.)
_COST = np.zeros(65536,dtype=np.int64)
_COST[1:] = np.floor(LOSS[1:]*(1<<20)+.5).astype(np.int64)
_PENALTY = (_ACTIONS!=0).astype(np.int64)*(1<<20)
_ALTERNATIVES = ("displaced","diagonal","no_prefix","no_past","no_products","no_second")


def _locations(n):
    """One distinct position per width is active at each tick."""
    return _BASE + np.arange(n)[:,None]%_WIDTHS


def _design(y,mode):
    """Build historical features only. Missing bits map to the extra zero."""
    t = np.arange(len(y))[:,None]
    j = t%_WIDTHS
    lag = ((j+1)%_WIDTHS-j) if mode=="displaced" else 0
    signed = np.r_[2.*y-1.,0.]
    a = signed[np.where(t>=_WIDTHS,t-_WIDTHS+lag,-1)]
    b = signed[np.where(t>=2*_WIDTHS,t-2*_WIDTHS+lag,-1)]
    c = signed[np.where(j>=1,t-1,-1)]
    d = signed[np.where(j>=2,t-2,-1)]
    if mode=="no_prefix":
        c.fill(0)
        d.fill(0)
    if mode=="no_past":
        a.fill(0)
    if mode in ("no_second","no_past"):
        b.fill(0)
    x = np.stack((np.ones_like(a),a,b,a*b,c,d,c*d,a*c,b*c,a*d),axis=-1)
    if mode=="no_products":
        x[:,:,[3,6,7,8,9]] = 0
    return x


def _initial(diagonal):
    coeff = np.zeros((152,17,10))
    inv = np.broadcast_to(1./_PRECISION,coeff.shape)
    if diagonal:
        # Structural zeros are never allocated in the diagonal intervention.
        return coeff,inv.copy()
    return coeff,inv[...,None]*np.eye(10)


def _advance(state,locations,design,targets,diagonal):
    """Every active position sees the previous inverse and coefficients."""
    coeff,inverse = state
    raw = np.empty((len(targets),16,17))
    r = np.empty_like(raw)
    for t,(ix,x,y) in enumerate(zip(locations,design,targets,strict=True)):
        p,z = inverse[ix],coeff[ix]
        v = p*x[:,None,:] if diagonal else np.einsum("waij,wj->wai",p,x)
        r[t] = 1.+np.einsum("wai,wi->wa",v,x)
        raw[t] = np.einsum("wai,wi->wa",z,x)
        if r[t].min()<1.-1e-9:
            raise ArithmeticError("Ridge leverage below tolerance")
        # Only the update uses the disclosed target.
        coeff[ix] = z+v*((y-raw[t])/r[t])[...,None]
        if diagonal:
            p -= (v*v)/r[t,...,None]
        else:
            # The product is formed before division so both triangles
            # undergo the same floating point operations on every update.
            p -= (v[...,None]*v[...,None,:])/r[t,...,None,None]
        inverse[ix] = p
    if not all(np.isfinite(v).all() for v in (coeff,inverse,raw,r)):
        raise ArithmeticError("Nonfinite regression state")
    if not diagonal and np.max(np.abs(inverse-inverse.swapaxes(-2,-1)))>1e-8:
        raise ArithmeticError("Asymmetric inverse")
    return raw/r,raw


def _wire(m):
    return np.clip(np.floor(32768.*(1.+m)+.5+.00001),512,65024).astype(np.int32)


def _regress(y,mode="",wake=None):
    diagonal = mode=="diagonal"
    state = _initial(diagonal)
    loc = _locations(len(y))
    design = _design(y,mode)
    target = 2.*y-1.
    if wake is None:
        return _advance(state,loc,design,target,diagonal)
    if not isinstance(wake,(int,np.integer)) or not 0<wake<len(y):
        raise ValueError("Invalid copy boundary")
    # Compute the opening exclusively from the prefix. A copied reader
    # rebuilds lag inputs from disclosed history as it resumes.
    head = _advance(state,loc[:wake],_design(y[:wake],mode),target[:wake],diagonal)
    copied = tuple(a.copy() for a in state)
    past = y[:wake].copy()
    tail = _advance(state,loc[wake:],design[wake:],target[wake:],diagonal)
    resumed = _design(np.r_[past,y[wake:]],mode)[wake:]
    check = _advance(copied,loc[wake:],resumed,target[wake:],diagonal)
    if not all(np.array_equal(a,b) for a,b in zip((*tail,*state),(*check,*copied),strict=True)):
        raise ArithmeticError("Private regression copy drift")
    return tuple(np.concatenate(pair) for pair in zip(head,tail,strict=True))


def normal(y,wake=None):
    """Raw wire codes and unclipped predictive means [tick, width, action]."""
    m,_ = _regress(_bits(y),wake=wake)
    return _wire(m),m


def counts(y):
    """Historical prequential loss from tick 256 through 1,023 inclusive."""
    y = _bits(y)[:1024]
    result = np.zeros((152,17),dtype=np.int64)
    q = normal(y)[0][256:]
    prices = _COST[np.where(y[256:,None,None],q,65536-q)]
    np.add.at(result,_locations(len(y))[256:],prices)
    return result


def normalize(counts,volume=1,omit=None):
    """Estimate the precision index, optionally sharing across a width."""
    a = np.asarray(counts)
    if (a.shape!=(152,17) or a.dtype.kind not in "iu" or (a<0).any()
            or (a>64*1024*7*(1<<20)).any()
            or not isinstance(volume,(int,np.integer)) or not 1<=volume<=8
            or omit not in (None,"position")):
        raise ValueError("Invalid price table, volume or projection")
    fees = a.astype(np.int64,copy=False)+int(volume)*_PENALTY
    if omit:
        # Each separate position already contributes one penalty.
        fees = np.repeat(np.add.reduceat(fees,_BASE,axis=0),_WIDTHS,axis=0)
    return fees.argmin(axis=1).astype(np.uint8)


def features(y):
    y = _bits(y).copy()
    m,raw = _regress(y)
    variants = [_wire(_regress(y,kind)[0]) for kind in _ALTERNATIVES]
    return dict(y=y,locations=_locations(len(y)),q=_wire(m),other=(*variants,_wire(raw)))


def _laws(laws):
    a = np.asarray(laws)
    if (a.ndim!=2 or a.shape[1]!=152 or a.dtype!=np.uint8
            or not 1<=len(a)<=140 or (a>16).any()):
        raise ValueError("Invalid bank of prior actions")
    return a


def members(f,laws):
    """Select the requested positions from the shared, independent histories."""
    laws = _laws(laws)
    idx = laws[:,f["locations"]].transpose(1,0,2)
    return f["q"][np.arange(len(idx))[:,None,None],np.arange(16),idx]


def fixed(f):
    """Isotropic, online action selection and Bayesian mixing within position."""
    y,q = f["y"],f["q"]
    out = np.empty((len(y),3,16),dtype=np.int32)
    out[:,0] = q[...,0]
    for i,w in enumerate(_WIDTHS):
        for j in range(min(w,len(y))):
            rows = slice(j,None,w)
            bits,codes = y[rows],np.ascontiguousarray(q[rows,i])
            price = _COST[np.where(bits[:,None],codes,65536-codes)]
            prior = np.empty_like(price)
            prior[0] = _PENALTY
            prior[1:] = np.cumsum(price[:-1],axis=0)+_PENALTY
            out[rows,1,i] = codes[np.arange(len(bits)),prior.argmin(axis=1)]
            out[rows,2,i] = mixture(bits,codes)
    return out


def control_members(f,panel,local,seed,cache=None):
    if np.shape(panel)!=(2,152) or np.shape(local)!=(152,):
        raise ValueError("Invalid paired prior inventory")
    laws = _laws(np.vstack((local,panel)))
    n = len(f["y"])
    out = np.empty((n,13,16),dtype=np.int32)
    out[:,[0,1,3]] = fixed(f) if cache is None else cache
    out[:,[2,4,10]] = members(f,laws)
    action = laws[1,f["locations"]]
    for col,codes in zip((5,6,7,8,9,11,12),f["other"],strict=True):
        out[:,col] = codes[np.arange(n)[:,None],np.arange(16),action]
    return out


def controls(f,panel,local,seed,cache=None):
    paths = control_members(f,panel,local,seed,cache)
    return np.column_stack([mixture(f["y"],np.ascontiguousarray(path))
                            for path in paths.transpose(1,0,2)]).astype(np.int32)
