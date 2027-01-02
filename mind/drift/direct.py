"""Independent probit replay by local visit number.

Every position has its own clock. Group the first visits together, then the
second visits, and so on. A common time-varying policy is read at the original
global tick. Only immutable features and policy values cross these clocks.
"""
from itertools import product

import numpy as np
from scipy.special import erfcx, ndtr


GRID = 256*np.asarray(list(product((-4,-1,2),(-14,-9,-4),(-3,0,3))),dtype=np.int16)
GRID.flags.writeable = False
_MODES = ("standard","scramble","constant","static","fixed","scalar",
          "diagonal","point","error","isotropic","reverse")
_WIDTH = np.repeat(np.arange(2,18),np.arange(2,18))
_POSITION = np.concatenate([np.arange(w) for w in range(2,18)])
_I = np.eye(6)
_MILLS = np.sqrt(2/np.pi)
_SQRT2 = np.sqrt(2.)


def estimate(costs):
    """Return a rounded barycenter in the original integer parameter units."""
    loss = np.asarray(costs,dtype=np.float64)
    if (loss.ndim<1 or loss.shape[-1]!=27 or not np.isfinite(loss).all()
            or np.any(loss<0)):
        raise ValueError("Expected 27 finite nonnegative prices")
    loss = loss.astype(np.float64,copy=False)
    relative = loss-loss.min(axis=-1,keepdims=True)
    mass = np.exp2(-relative/4)
    total = np.einsum("...k,kj->...j",mass,GRID)
    return np.floor(total/mass.sum(axis=-1,keepdims=True)+.5).astype(np.int16)


def _layout(y):
    """Place the longest position streams first so each update uses a prefix."""
    counts = (len(y)+_WIDTH-1-_POSITION)//_WIDTH
    order = np.argsort(-counts,kind="stable")
    visit,lane = np.nonzero(np.arange(counts.max())[:,None]<counts[order])
    w,j = _WIDTH[order[lane]],_POSITION[order[lane]]
    tick = visit*w+j
    boundaries = np.bincount(visit).cumsum()
    signed = np.append(2.*y-1.,0.)
    x = np.ones((len(tick),6))
    for age in (1,2,3):
        x[:,age] = signed[np.where(visit>=age,tick-age*w,-1)]
    for lag in (1,2):
        x[:,3+lag] = signed[np.where(j>=lag,tick-lag,-1)]
    return boundaries,tick,w-2,x,signed[tick]


def _condition(m,P,s,x,h,point):
    """Emit current projections and condition the Gaussian in place.

    erfcx gives the inverse Mills ratio without a small denominator even for
    strongly contradicted predictions. Clip the mass before taking log2 to
    implement the surprise cap at three.
    """
    cov = np.einsum("nkij,nj->nki",P,x)
    variance = np.einsum("nki,ni->nk",cov,x)
    if not variance.min()>=-1e-10:
        raise ArithmeticError("Invalid predictive variance")
    scale = np.sqrt(1.+variance)
    center = np.einsum("nki,ni->nk",m,x)
    raw = center/scale
    issued = raw.copy() if point is not None else raw
    if point is not None:
        issued[:,point] = center[:,point]

    z = h[:,None]*raw
    ratio = _MILLS/erfcx(-z/_SQRT2)
    reduction = np.clip(ratio*(ratio+z),0.,1.)
    normalized = cov/scale[:,:,None]
    m += (h[:,None]*ratio)[:,:,None]*normalized
    P -= np.einsum("nk,nki,nkj->nkij",reduction,normalized,normalized)
    s[:] = (3*s-np.log2(np.maximum(ndtr(z),1/16))-1)/4
    return issued


def _drift(P,s,x,initial,b,c,index):
    """Apply a full rank-one diffusion or its registered interventions."""
    q = np.exp2(np.clip(b+c*s,-20.,-1.))
    if "static" in index:
        q[:,index["static"]] = 0.
    if "isotropic" in index:
        a = index["isotropic"]
        P[:,a] += (q[:,a]/6)[:,:,None,None]*_I
        q[:,a] = 0.
    unit = q/np.einsum("ni,ni->n",x,x)[:,None]
    P += np.einsum("nk,ni,nj->nkij",unit,x,x)
    if "scramble" in index:
        a = index["scramble"]
        P[:,a] = np.roll(P[:,a],1,axis=(-1,-2))
    if "fixed" in index:
        a = index["fixed"]
        P[:,a] = initial[a,None,None]*_I
    if "error" in index:
        a = index["error"]
        P[:,a] = (initial[a]+q[:,a])[:,:,None,None]*_I
    if "diagonal" in index:
        P[:,index["diagonal"]] *= _I
    if "scalar" in index:
        a = index["scalar"]
        scalar = np.einsum("nkii->nk",P[:,a])/6
        P[:,a] = scalar[:,:,None,None]*_I


def members(y,laws,mode="standard"):
    """Reconstruct the width wires for constant policies or an online schedule."""
    bits = np.asarray(y)
    laws = np.asarray(laws)
    if (bits.ndim!=1 or not 1<=len(bits)<=1600 or bits.dtype.kind not in "biuf"
            or not ((bits==0)|(bits==1)).all()):
        raise ValueError("Expected a binary fragment of up to 1600 ticks")
    if (laws.dtype!=np.int16 or laws.ndim not in (2,3) or laws.shape[-1]!=3
            or not 1<=laws.shape[-2]<=512 or (laws.ndim==3 and len(laws)!=len(bits))
            or (laws<GRID[0]).any() or (laws>GRID[-1]).any()):
        raise ValueError("Expected signed 16-bit dynamics in the registered box")
    k = laws.shape[-2]
    kinds = np.asarray([mode]*k if isinstance(mode,str) else mode)
    if kinds.shape!=(k,) or not np.isin(kinds,_MODES).all():
        raise ValueError("Invalid filter intervention")
    index = {name:np.flatnonzero(kinds==name) for name in set(kinds) if name!="standard"}
    params = laws/256.
    initial = np.exp2(params[...,0] if laws.ndim==2 else params[0,:,0])
    if "constant" in index:
        params[...,index["constant"],2] = 0.
    if "reverse" in index:
        params[...,index["reverse"],2] *= -1.

    ends,tick,width,x,h = _layout(bits)
    m = np.zeros((len(_WIDTH),k,6))
    s = np.zeros((len(_WIDTH),k))
    P = np.broadcast_to(initial[:,None,None]*_I,(*s.shape,6,6)).copy()
    projections = np.empty((len(tick),k))
    start = 0
    for end in ends:
        active = slice(end-start)
        rows = slice(start,end)
        coeff = params if laws.ndim==2 else params[tick[rows]]
        projections[rows] = _condition(m[active],P[active],s[active],x[rows],
                                       h[rows],index.get("point"))
        _drift(P[active],s[active],x[rows],initial,coeff[...,1],coeff[...,2],index)
        start = end
    if any(not np.isfinite(a).all() for a in (projections,m,P,s)):
        raise ArithmeticError("Nonfinite probit trajectory")
    out = np.empty((len(bits),k,16),dtype=np.int32)
    out[tick,:,width] = np.clip(np.floor(ndtr(projections)*65536+.5),512,65024)
    return out
