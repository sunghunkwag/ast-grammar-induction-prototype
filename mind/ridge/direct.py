"""Independent ridge replay by solving normal equations at each prediction.

The Gram matrix and response sums at a tick use only rows strictly before
that tick at the same position. No inverse or recursively derived coefficient
enters a direct solve. Diagonal uses its own scalar variance recurrence as
discarding covariance each step changes the estimator.
"""
from math import log2

import numpy as np

from interleave.mix import mixture


_WIDTHS = range(2,18)
_COST = np.array([0]+[int((16-log2(i))*(1<<20)+.5) for i in range(1,65536)],
                 dtype=np.int64)
_ACTIONS = np.array([[8.]*10]+[
    [8.]+[1. if mask&(1<<g) else 64. for g in (0,1,1,2,2,2,3,3,3)]
    for mask in range(16)])
_KEEP = {"standard":tuple(range(10)), "displaced":tuple(range(10)),
         "no_prefix":(0,1,2,3), "no_past":(0,4,5,6),
         "no_products":(0,1,2,4,5), "no_second":(0,1,4,5,6,7,9)}
_CHUNK = 256


def _bits(y):
    y = np.asarray(y)
    if (y.ndim!=1 or not 1<=len(y)<=1600 or y.dtype.kind not in "biuf"
            or not np.all((y==0)|(y==1))):
        raise ValueError("Expected 1 through 1600 binary observations")
    return y.astype(np.int64,copy=False)


def _laws(laws):
    t = np.asarray(laws)
    if (t.ndim!=2 or t.shape[1]!=152 or not 1<=len(t)<=256
            or t.dtype.kind not in "iu" or not np.all((t>=0)&(t<=16))):
        raise ValueError("Expected a bank of 152 position-specific actions")
    return t.astype(np.int64,copy=False)


def _bank(y,q):
    q = np.asarray(q)
    if (q.shape!=(len(y),16,17) or q.dtype.kind not in "iu"
            or not np.all((q>=512)&(q<=65024))):
        raise ValueError("Invalid direct forecast bank")
    return q.astype(np.int32,copy=False)


def _slots(n):
    widths = np.arange(2,18)
    offsets = np.cumsum(widths)-widths
    return offsets+np.arange(n)[:,None]%widths


def _design(s,w,mode):
    """Design for signed bits s. Missing bits are zero, never signed −1."""
    t = np.arange(len(s))
    j = t%w
    earlier = np.pad(s,(2*w,0))
    pos = (j+1)%w if mode=="displaced" else j
    previous = t-j+pos
    a,b = earlier[previous+w],earlier[previous]
    c = np.where(j>=1,earlier[t+2*w-1],0.)
    d = np.where(j>=2,earlier[t+2*w-2],0.)
    full = np.column_stack((np.ones(len(s)),a,b,a*b,c,d,c*d,a*c,b*c,a*d))
    return full[:,_KEEP[mode]]


def _past(rows,w):
    """At t return the sum over indices t−w, t−2w, ... ."""
    n = len(rows)
    tmp = np.zeros((w+n+(-n)%w,*rows.shape[1:]),dtype=np.float64)
    tmp[w:w+n] = rows
    view = tmp.reshape(-1,w,*rows.shape[1:])
    np.cumsum(view,axis=0,out=view)
    return tmp[:n]


def _predict(s,w,mode):
    x = _design(s,w,mode)
    gram = _past(x[:,:,None]*x[:,None,:],w)
    response = _past(s[:,None]*x,w)
    rhs = np.stack((response,x),axis=-1)
    prior = np.stack([np.diag(p) for p in _ACTIONS[:,_KEEP[mode]]])
    results = np.empty((len(s),17,2))
    for start in range(0,len(s),_CHUNK):
        ix = slice(start,start+_CHUNK)
        a = gram[ix,None,:,:]+prior
        solutions = np.linalg.solve(a,rhs[ix,None,:,:])
        results[ix] = np.einsum("td,tkdv->tkv",x[ix],solutions)
    raw = results[:,:,0]
    r = 1+results[:,:,1]
    if np.any(r<1-1e-9) or not np.isfinite(results).all():
        raise ArithmeticError("Unstable direct solve")
    return raw/r,raw


def _wire(m):
    return np.clip(np.floor(32768*(1+m)+.5+.00001),512,65024).astype(np.int32)


def _solve(y,mode="standard"):
    s = 2.*y-1
    m = np.empty((len(y),16,17))
    raw = np.empty_like(m)
    for i,w in enumerate(_WIDTHS):
        m[:,i],raw[:,i] = _predict(s,w,mode)
    return _wire(m),m,_wire(raw)


def normal(y):
    """Raw wire codes and normalized, unclipped means for all widths and actions."""
    return _solve(_bits(y))[:2]


def _diagonal(y):
    """Apply the specified diagonal truncation directly to scalar variances."""
    out = np.empty((len(y),16,17))
    s = 2.*y-1
    for i,w in enumerate(_WIDTHS):
        x = _design(s,w,"standard")
        p = np.broadcast_to(1/_ACTIONS,(w,17,10)).copy()
        z = np.zeros_like(p)
        for start in range(0,len(y),w):
            k = min(w,len(y)-start)
            period = slice(start,start+k)
            rows = x[period,None,:]
            raw = (z[:k]*rows).sum(axis=-1)
            v = p[:k]*rows
            denom = 1+(v*rows).sum(axis=-1)
            if np.any(denom<1-1e-9):
                raise ArithmeticError("Invalid variance")
            out[period,i] = raw/denom
            z[:k] += v*((s[period,None]-raw)/denom)[:,:,None]
            p[:k] -= v*v/denom[:,:,None]
    if not np.isfinite(out).all():
        raise ArithmeticError("Unstable diagonal replay")
    return _wire(out)


def counts(y,bank=None):
    """Historical post-warmup action costs, including a final incomplete word."""
    y = _bits(y)
    if len(y)>1024:
        raise ValueError("History exceeds 1024 bits")
    q = normal(y)[0] if bank is None else _bank(y,bank)
    fees = _COST[np.where(y[256:,None,None],q[256:],65536-q[256:])]
    sums = np.zeros((152,17),dtype=np.int64)
    np.add.at(sums,_slots(len(y))[256:],fees)
    return sums


def _forecast(q,law,slots):
    return np.take_along_axis(q,law[slots,None],axis=2)[:,:,0]


def replay(y,laws,bank=None):
    """Select direct forecasts by historical policy and mix only by past losses."""
    y,laws = _bits(y),_laws(laws)
    q = normal(y)[0] if bank is None else _bank(y,bank)
    slots = _slots(len(y))
    members = np.stack([_forecast(q,law,slots) for law in laws],axis=1)
    codes = np.column_stack([mixture(y,np.ascontiguousarray(m))
                             for m in members.transpose(1,0,2)]).astype(np.int32)
    return dict(members=members,codes=codes)


def posterior(y,members,codes):
    """Check exact posterior means against the final output to within one unit."""
    y = _bits(y)
    q,p = np.asarray(members),np.asarray(codes)
    if (p.ndim!=2 or len(p)!=len(y) or not p.shape[1] or q.shape!=(*p.shape,16)
            or any(v.dtype.kind not in "iu" or not np.all((v>0)&(v<65536)) for v in (p,q))):
        raise ValueError("Invalid posterior paths")
    for j in range(p.shape[1]):
        mass = [1]*16
        for bit,row,actual in zip(y.tolist(),q[:,j].tolist(),p[:,j].tolist(),strict=True):
            total = sum(mass)
            right = [v*x for v,x in zip(mass,row,strict=True)]
            if abs(sum(right)-actual*total)>total:
                raise ArithmeticError("Final code outside one unit of the exact posterior")
            mass = right if bit else [(v<<16)-r for v,r in zip(mass,right,strict=True)]
    return p.size


def _online(y,q):
    """Each position pays the penalty once and accumulates previous losses."""
    online = np.empty(q.shape[:2],dtype=np.int32)
    uniform = np.empty_like(online)
    for i,w in enumerate(_WIDTHS):
        for j in range(min(w,len(y))):
            bits = y[j::w]
            codes = np.ascontiguousarray(q[j::w,i])
            uniform[j::w,i] = mixture(bits,codes)
            fees = _COST[np.where(bits[:,None],codes,65536-codes)]
            paid = np.cumsum(fees,axis=0)-fees
            paid[:,1:] += 1<<20
            online[j::w,i] = codes[np.arange(len(codes)),paid.argmin(axis=1)]
    return online,uniform


def prepare(y,q=None):
    """Rebuild all affected trajectories once for a recipient fragment."""
    y = _bits(y).copy()
    standard,_,raw = _solve(y)
    if q is not None and not np.array_equal(_bank(y,q),standard):
        raise ValueError("Unexpected standard bank")
    bank = {"standard":standard, "diagonal":_diagonal(y), "no_shrinkage":raw}
    for mode in _KEEP:
        if mode!="standard":
            bank[mode] = _solve(y,mode)[0]
    return y,bank,_online(y,standard)


def controls(y,laws,local,cache=None):
    """Independent unmixed forecasts for columns 229 through 241."""
    y = _bits(y)
    laws = _laws(laws)
    local = _laws(np.asarray(local)[None])[0]
    if len(laws)!=2:
        raise ValueError("Expected Ridge and Shared")
    stream,bank,(online,uniform) = prepare(y) if cache is None else cache
    if not np.array_equal(stream,y):
        raise ValueError("Changed fragment")
    slots = _slots(len(y))
    standard = bank["standard"]
    primary,shared = laws
    rows = [standard[:,:,0],online,_forecast(standard,local,slots),uniform,
            _forecast(standard,primary,slots)]
    for mode in ("displaced","diagonal","no_prefix","no_past","no_products"):
        rows.append(_forecast(bank[mode],primary,slots))
    rows.append(_forecast(standard,shared,slots))
    for mode in ("no_second","no_shrinkage"):
        rows.append(_forecast(bank[mode],primary,slots))
    return np.stack(rows,axis=1)
