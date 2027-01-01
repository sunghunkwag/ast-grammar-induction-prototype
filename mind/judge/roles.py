"""Chronological candidate forecasts for private reassignment of lag ranks."""
from fractions import Fraction

import numpy as np

from judge.phrases import _suffixes
from judge.pooling import wire


BLOCK = 128
_ABSOLUTE = (1,2,4,8,16,32)
_MASKS = np.arange(64,dtype=np.int64)
_RANK_BITS = 1 << np.arange(6,dtype=np.int64)


def _strengths(x,y):
    """Use rational comparisons for ties and cell cut points."""
    t = len(y)
    sy = int(y.sum())
    sx = x.sum(axis=0).tolist()
    sxy = (y @ x).tolist()
    result = []
    for i,j in zip(sx,sxy,strict=True):
        den = i*(t-i)*sy*(t-sy)
        result.append(Fraction(t*(t*j-i*sy)**2,den) if den else Fraction(0))
    return result


def _choose(strength,t,exclude=False):
    # Ascending lag order is retained when the strengths tie.
    allowed = [lag for lag in range(1,65) if not exclude or lag%8]
    lags = sorted(allowed,key=lambda lag: -strength[lag-1])[:6]
    a,b = (strength[i-1] for i in lags[:2])
    cell = 4*sum(a>=v for v in (4,16,64))+2*(2*b>=a)+(t>=512)
    return lags,cell


def _block(x,y,lags,start,stop):
    """Rebuild every mask's counts, including all past positions under this ranking."""
    code = x[:stop,lags-1] @ _RANK_BITS
    # Each pair (mask, selected bits) gets a separate count. Precompute only
    # the mapping of preceding bits, never a count containing the current y.
    keys = (code[:,None] & _MASKS) + 64*_MASKS
    earlier = keys[:start]
    visits = np.bincount(earlier.ravel(),minlength=4096)
    ones = np.bincount(earlier[y[:start]==1].ravel(),minlength=4096)
    p = np.empty((stop-start,64))
    for i,k in enumerate(keys[start:]):
        p[i] = (ones[k]+.5)/(visits[k]+1)
        # Each mask occupies a distinct range of keys within a tick.
        visits[k] += 1
        ones[k] += y[start+i]
    return wire(p)


def bank(y):
    """Return mask forecasts, cells, one-based lags and the four suffix controls.

    Bank order is dynamic, absolute, anchored and excluded. Every block is
    indexed afresh even if the chosen identities happen to stay the same.
    """
    y = np.asarray(y)
    if (y.ndim!=1 or not 1<=len(y)<=1600 or y.dtype.kind not in "biuf"
            or not np.all((y==0)|(y==1))):
        raise ValueError("Expected 1 to 1600 binary observations")
    y = y.astype(np.int64,copy=False)
    n = len(y)
    x = np.zeros((n,64),dtype=np.int64)
    for lag in range(1,65):
        x[lag:,lag-1] = y[:-lag]
    steps = range(0,n,BLOCK)
    lags = np.empty((4,len(steps),6),dtype=np.int64)
    cells = np.empty((4,len(steps)),dtype=np.int64)
    q = np.empty((4,n,64),dtype=np.int64)
    for b,start in enumerate(steps):
        strength = _strengths(x[:start],y[:start])
        ranked,cell = _choose(strength,start)
        reduced,other = _choose(strength,start,exclude=True)
        anchored = ranked if b<=1 else lags[0,1]
        lags[:,b] = ranked,_ABSOLUTE,anchored,reduced
        cells[:,b] = cell,cell,cell,other
        stop = min(n,start+BLOCK)
        for j in range(4):
            q[j,start:stop] = _block(x,y,lags[j,b],start,stop)
    return q,cells,lags,wire(_suffixes(y.tolist())[0])
