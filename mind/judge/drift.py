"""External opportunity calculation for private probit filters with learned process noise."""
from itertools import product
from numbers import Integral

import numpy as np
from scipy.special import log_ndtr,ndtr

from judge.novelty import _bits

GRID = 256*np.array(list(product((-4,-1,2),(-14,-9,-4),(-3,0,3))),dtype=np.int16)
GRID.flags.writeable = False
MODES = ("standard","scramble","constant","static","fixed","scalar","diagonal",
         "point","error","isotropic","reverse")
_WIDTHS = np.arange(2,18)
_BASE = _WIDTHS*(_WIDTHS-1)//2-1
_EYE = np.eye(6)
_LOG_NORMALIZER = .5*np.log(2*np.pi)
_INV_LOG2 = 1/np.log(2.)


def estimate(costs):
    """Fit log parameters from 27 historical or disclosed-prefix wire costs in bits."""
    loss = np.asarray(costs)
    if (loss.shape[-1:]!=(27,) or loss.dtype.kind not in "iuf" or not loss.size
            or not np.isfinite(loss).all() or np.any(loss<0)):
        raise ValueError("Expected finite nonnegative grid costs")
    loss = loss.astype(np.float64,copy=False)
    weights = np.exp2((loss.min(axis=-1,keepdims=True)-loss)*.25)
    weights /= weights.sum(axis=-1,keepdims=True)
    return np.floor(np.einsum("...k,kd->...d",weights,GRID)+.5).astype(np.int16)


def _policies(laws,ticks):
    a = np.asarray(laws)
    if (a.ndim not in (2,3) or (a.ndim==3 and len(a)!=ticks)
            or a.dtype!=np.int16 or a.shape[-1]!=3 or not 1<=a.shape[-2]<=512
            or np.any(a<GRID[0]) or np.any(a>GRID[-1])):
        raise ValueError("Expected bounded signed int16 log parameters")
    return a


def average(rows):
    """Quantized fusion with a single integer rounding toward +∞ on ties."""
    a = _policies(rows,None)
    return ((2*a.sum(axis=0,dtype=np.int64)+len(a))//(2*len(a))).astype(np.int16)


def _design(y):
    t = np.arange(len(y))[:,None]
    j = t%_WIDTHS
    signed = np.r_[2.*y-1.,0.]
    x = np.ones((len(y),16,6))
    for age in (1,2,3):
        x[:,:,age] = signed[np.maximum(t-age*_WIDTHS,-1)]
    for lag in (1,2):
        x[:,:,3+lag] = signed[np.where(j>=lag,t-lag,-1)]
    return _BASE+j,x


def _setup(laws,mode,ticks):
    a = _policies(laws,ticks).astype(np.float64)/256.
    n = a.shape[-2]
    names = np.asarray(mode)
    if names.ndim==0:
        names = np.repeat(names,n)
    if names.shape!=(n,) or not np.isin(names,MODES).all():
        raise ValueError("Unknown filter intervention")
    indices = {key:np.flatnonzero(names==key) for key in MODES if key in names}
    if "constant" in indices:
        a[...,indices["constant"],2] = 0.
    if "reverse" in indices:
        a[...,indices["reverse"],2] *= -1.
    params = np.broadcast_to(a,(ticks,n,3))
    initial = np.exp2(params[0,:,0])
    state = (np.zeros((152,n,6)), np.broadcast_to(initial[:,None,None]*_EYE,
             (152,n,6,6)).copy(), np.zeros((152,n)))
    return params,indices,initial,state


def _intervene(updated,posterior,noise,initial,ix):
    """Each intervention touches only the nominated policies in the current slots."""
    if "scramble" in ix:
        i = ix["scramble"]
        updated[:,i] = np.roll(updated[:,i],1,axis=(-2,-1))
    if "fixed" in ix:
        i = ix["fixed"]
        updated[:,i] = initial[i,None,None]*_EYE
    if "scalar" in ix:
        i = ix["scalar"]
        scale = updated[:,i].diagonal(axis1=-2,axis2=-1).mean(axis=-1)
        updated[:,i] = scale[...,None,None]*_EYE
    if "diagonal" in ix:
        updated[:,ix["diagonal"]] *= _EYE
    if "error" in ix:
        i = ix["error"]
        updated[:,i] = (initial[i]+noise[:,i])[...,None,None]*_EYE
    if "isotropic" in ix:
        i = ix["isotropic"]
        updated[:,i] = posterior[:,i]+(noise[:,i]/6.)[...,None,None]*_EYE


def _advance(y,loc,features,params,ix,initial,state):
    mean,cov,surprise = state
    codes = np.empty((len(y),16,len(initial)))
    for t,slots in enumerate(loc):
        x = features[t]
        m,P = mean[slots],cov[slots]
        u = np.einsum("wkij,wj->wki",P,x)
        variance = np.einsum("wki,wi->wk",u,x)
        if not (variance.min()>=-1.e-10):
            raise ArithmeticError("Invalid projected variance")
        sd = np.sqrt(1.+variance)
        score = np.einsum("wki,wi->wk",m,x)
        r = score/sd
        codes[t] = ndtr(r)
        if "point" in ix:
            i = ix["point"]
            codes[t][:,i] = ndtr(score[:,i])

        # Only the update below consumes this tick's bit. The point forecast
        # intervention leaves the full predictive distribution in the update.
        h = 2.*y[t]-1.
        z = h*r
        logp = log_ndtr(z)
        lam = np.exp(-.5*z*z-_LOG_NORMALIZER-logp)
        mean[slots] = m+(h*lam/sd)[...,None]*u
        scale = np.clip(lam*(lam+z),0.,1.)/(1.+variance)
        P -= scale[...,None,None]*(u[...,None]*u[...,None,:])

        s = (3*surprise[slots]+np.clip(-logp*_INV_LOG2-1.,-1.,3.))*.25
        surprise[slots] = s
        noise = np.exp2(np.clip(params[t,:,1]+params[t,:,2]*s,-20.,-1.))
        if "static" in ix:
            noise[:,ix["static"]] = 0.
        unit = x[:,:,None]*x[:,None,:]/np.einsum("wi,wi->w",x,x)[:,None,None]
        updated = P+noise[...,None,None]*unit[:,None]
        _intervene(updated,P,noise,initial,ix)
        cov[slots] = updated

    if not all(np.isfinite(a).all() for a in (*state,codes)):
        raise ArithmeticError("Nonfinite filter calculation")
    return np.clip(np.floor(65536.*codes+.5),512,65024).transpose(0,2,1).astype(np.int32)


def members(y,laws,mode="standard",wake=None):
    """Return [tick, policy, width] codes, with optional private restart verification.

    Supply a static bank [policy, 3] or a causal schedule [tick, policy, 3].
    The first parameter sets the initial covariance once. Moving policies retain
    their private state. Replay starts a new bank on the disclosed prefix.
    """
    y = _bits(y)
    params,ix,initial,state = _setup(laws,mode,len(y))
    loc,x = _design(y)
    with np.errstate(invalid="raise",divide="raise",over="raise"):
        if wake is None:
            return _advance(y,loc,x,params,ix,initial,state)
        if not isinstance(wake,Integral) or not 0<wake<len(y):
            raise ValueError("Invalid filter wake boundary")
        past = y[:wake].copy()
        first = _advance(past,*_design(past),params[:wake],ix,initial,state)
        saved = tuple(a.copy() for a in state)
        tail = _advance(y[wake:],loc[wake:],x[wake:],params[wake:],ix,initial,state)
        # Only phase and at most three of the longest words must be retained.
        past[:max(0,wake-51)] = 0
        slots,design = _design(np.r_[past,y[wake:]])
        resumed = _advance(y[wake:],slots[wake:],design[wake:],params[wake:],ix,initial,saved)
        if not np.array_equal(tail,resumed) or any(
                not np.array_equal(a,b) for a,b in zip(saved,state,strict=True)):
            raise ArithmeticError("Filter restart drift")
        return np.concatenate((first,tail))
