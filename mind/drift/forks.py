"""Independent single-update interventions, grouped by position visit.

Keep the post-observation, pre-diffusion snapshots on the unmodified path.
The counterfactual batch reads those snapshots only after factual replay.
No intervention can enter another trigger's history.
"""
from numbers import Integral

import numpy as np
from scipy.special import ndtr

from drift.direct import GRID, _condition, _drift


def _design(h,w):
    """Signed lag rows with zeros at missing or cross-word references."""
    t = np.arange(len(h))
    x = np.zeros((len(h),6))
    x[:,0] = 1.
    for age in (1,2,3):
        lag = age*w
        x[lag:,age] = h[:-lag]
    for lag in (1,2):
        inside = t[t%w>=lag]
        x[inside,3+lag] = h[inside-lag]
    return x


def _codes(r):
    if not np.isfinite(r).all():
        raise ArithmeticError("Nonfinite intervention projection")
    return np.clip(np.floor(65536*ndtr(r)+.5),512,65024).astype(np.int32)


def probe(y,theta,width):
    """Return factual wires, then [trigger, skip/isotropic/constant, horizon]."""
    if not isinstance(width,Integral) or not 2<=width<=17:
        raise ValueError("Expected an integer width from 2 to 17")
    w = int(width)
    y,theta = np.asarray(y),np.asarray(theta)
    if (y.ndim!=1 or not 2*w<len(y)<=1600 or y.dtype.kind not in "biuf"
            or not ((y==0)|(y==1)).all()):
        raise ValueError("Expected a bounded binary fragment with two revisits")
    if (theta.shape!=(3,) or theta.dtype!=np.int16 or np.any(theta<GRID[0])
            or np.any(theta>GRID[-1])):
        raise ValueError("Expected one registered signed 16-bit policy")
    a,b,c = theta/256.
    initial = np.exp2(a)
    h = 2.*y-1.
    x = _design(h,w)
    n = len(y)-2*w
    issued = np.empty(len(y))
    state = (np.zeros((w,1,6)), np.tile(initial*np.eye(6),(w,1,1,1)), np.zeros((w,1)))
    snapshots = tuple(np.empty((n,3,*v.shape[2:])) for v in state)

    # Process each word's positions in parallel. The final word may be partial.
    for start in range(0,len(y),w):
        block = slice(start,start+w)
        m,P,s = (v[:len(h[block])] for v in state)
        issued[block] = _condition(m,P,s,x[block],h[block],None)[:,0]
        if start<n:
            count = min(w,n-start)
            for dest,src in zip(snapshots,state,strict=True):
                dest[block] = src[:count]
        _drift(P,s,x[block],initial,b,c,{})

    # Fork once. Each branch gets the same conditioned mean and surprise.
    m,P,s = snapshots
    modes = {"static":[0],"isotropic":[1]}
    _drift(P,s,x[:n],initial,b,np.array([c,c,0.]),modes)
    first = _condition(m,P,s,x[w:w+n],h[w:w+n],None)
    # All three branches resume the original dynamics at the next disclosure.
    _drift(P,s,x[w:w+n],initial,b,c,{})
    last = x[2*w:]
    variance = np.einsum("ni,nkij,nj->nk",last,P,last)
    if not variance.min()>=-1e-10 or any(not np.isfinite(v).all() for v in (*state,*snapshots)):
        raise ArithmeticError("Invalid intervention state")
    second = np.einsum("nki,ni->nk",m,last)/np.sqrt(1.+variance)
    return _codes(issued),_codes(np.stack([first,second],axis=-1))
