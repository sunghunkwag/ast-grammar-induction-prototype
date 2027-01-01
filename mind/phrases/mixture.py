"""Transfer only a distribution over dictionary admission rules."""
from math import fsum
from operator import index

import numpy as np

from judge.cycle import LOSS
from judge.pooling import wire


def _costs(y,p1):
    y = np.asarray(y)
    if (y.ndim!=1 or not 1<=len(y)<=1600 or y.dtype.kind not in "biuf"
            or not np.all((y==0)|(y==1)) or np.shape(p1)!=(len(y),64)):
        raise ValueError("Expected binary observations and 64 probabilities per tick")
    codes = wire(p1)
    return LOSS[np.where(y[:,None],codes,65536-codes)]


def prices(y,p1):
    """Standalone historical wire loss for each complete mask trajectory."""
    return np.array([fsum(col.tolist()) for col in _costs(y,p1).T])


def prior(losses):
    """Temper total historical evidence by the same divisor at every round."""
    a = np.asarray(losses,dtype=np.float64)
    if (a.ndim!=2 or a.shape[1]!=64 or not 1<=len(a)<=64 or
            not np.all(np.isfinite(a)&(a>=0))):
        raise ValueError("Expected up to 64 historical segments of finite mask prices")
    cost = np.array([fsum(col.tolist()) for col in a.T])
    mass = np.exp2((cost.min()-cost)/128.)
    return mass/mass.sum()


def initial_weights(losses,w,seed):
    """Return foreign, shuffled and historical local rule distributions."""
    w,seed = index(w),index(seed)
    a = np.asarray(losses)
    if a.shape!=(9,8,64) or not 0<=w<9 or not 1<=seed<=16:
        raise ValueError("Invalid home, seed or historical panel")
    other = a[np.arange(9)!=w,(seed-1)%8]
    foreign = prior(other)
    rng = np.random.Generator(np.random.PCG64(seed))
    return np.stack((foreign,rng.permutation(foreign),prior(a[w])))


def posterior(y,p1,weights):
    """Compute each private distribution from earlier wire losses only."""
    w = np.asarray(weights,dtype=np.float64)
    if (w.shape!=(64,) or not np.all(np.isfinite(w)&(w>=0)) or
            not np.isclose(w.sum(),1.,rtol=1e-12,atol=1e-12)):
        raise ValueError("Expected a distribution over the 64 admission rules")
    cost = _costs(y,p1)
    out = np.empty_like(cost)
    out[0] = w
    if len(out)>1:
        # Log space retains evidence for a rule even if its probability
        # underflows to zero on an earlier tick and then recovers.
        log_mass = np.full(64,-np.inf)
        np.log2(w,out=log_mass,where=w>0)
        before = log_mass-np.cumsum(cost[:-1],axis=0)
        mass = np.exp2(before-before.max(axis=1,keepdims=True))
        out[1:] = mass/mass.sum(axis=1,keepdims=True)
    return out
