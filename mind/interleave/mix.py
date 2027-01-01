"""External Bayesian pricing, integer switching, and transfer of switch-rate mass."""
from math import fsum
from operator import index

import numpy as np

from judge.cycle import LOSS

_STEPS = (0,1,8,64,256)
GRID = tuple(k/256 for k in _STEPS)


def _codes(q):
    q = np.asarray(q)
    if (q.ndim!=2 or not 1<=len(q)<=1600 or q.shape[1]==0 or q.dtype.kind not in "iu"
            or not np.all((q>=1)&(q<=65535))):
        raise ValueError("Expected a matrix of valid integer wire codes")
    return q.astype(np.int64,copy=False)


def _inputs(y,q):
    q = _codes(q)
    y = np.asarray(y)
    if (y.shape!=(len(q),) or y.dtype.kind not in "biuf" or
            not np.all((y==0)|(y==1))):
        raise ValueError("Expected one raw bit per prediction")
    return y.astype(np.int64,copy=False),q


def _weights(w,m):
    if w is None:
        return np.full(m,1/m)
    w = np.asarray(w,dtype=np.float64)
    if (w.shape!=(m,) or not np.all(np.isfinite(w)&(w>=0)) or
            not np.isclose(w.sum(),1.,atol=1e-12,rtol=1e-12)):
        raise ValueError("Expected a distribution over candidate paths")
    return w


def _mean(q,mass):
    # Use a ratio so identical weights cancel, including at half-wire ties.
    value = (q*mass).sum(axis=1)/mass.sum(axis=-1)
    return np.clip(np.floor(value+.5),1,65535).astype(np.int64)


def frozen(q,weights):
    """Fixed prior, with each component still using its own history."""
    q = _codes(q)
    w = _weights(weights,q.shape[1])
    return _mean(q,w/w.max())


def mixture(y,q,weights=None):
    """Mix wire forecasts with cumulative costs through the previous tick only."""
    y,q = _inputs(y,q)
    w = _weights(weights,q.shape[1])
    before = np.empty(q.shape,dtype=np.float64)
    before[0] = 0.
    if len(q)>1:
        earlier = LOSS[np.where(y[:-1,None],q[:-1],65536-q[:-1])]
        np.cumsum(earlier,axis=0,out=before[1:])
    log_mass = np.full(w.shape,-np.inf)
    np.log2(w,out=log_mass,where=w>0)
    before = log_mass-before
    mass = np.exp2(before-before.max(axis=1,keepdims=True))
    return _mean(q,mass)


def switches(y,shared,split):
    """Integer forward algorithm with a common denominator for both states.

    At time t the denominator of each unnormalized joint mass is
    2 * (65536 * 256)**t. Its cancellation makes the emitted probability
    exact even on long sequences or a deterministic transition.
    """
    if np.ndim(shared)!=1 or np.ndim(split)!=1:
        raise ValueError("Expected two single wire trajectories")
    y,q = _inputs(y,np.column_stack((shared,split)))
    rows = list(zip(y.tolist(),*q.T.tolist(),strict=True))
    paths = []
    for a in _STEPS:
        for b in _STEPS:
            left = right = 1
            codes = []
            for bit,p,r in rows:
                total = left+right
                codes.append((left*p+right*r+total//2)//total)
                # First condition on the observation, then move state mass.
                left *= p if bit else 65536-p
                right *= r if bit else 65536-r
                left,right = (256-a)*left+b*right,a*left+(256-b)*right
            paths.append(codes)
    return np.array(paths,dtype=np.int64).T


def prices(y,q):
    """Cumulative loss for each complete historical trajectory in bits."""
    y,q = _inputs(y,q)
    losses = LOSS[np.where(y[:,None],q,65536-q)]
    return np.array([fsum(col.tolist()) for col in losses.T])


def prior(losses):
    """Constant evidence strength, even as more segments enter a fit."""
    x = np.asarray(losses,dtype=np.float64)
    if (x.ndim!=2 or x.shape[1]!=25 or not 1<=len(x)<=64 or
            not np.all(np.isfinite(x)&(x>=0))):
        raise ValueError("Expected 1 to 64 historical vectors of 25 loss totals")
    cost = np.array([fsum(col.tolist())/len(x) for col in x.T])
    mass = np.exp2((cost.min()-cost)/2)
    return mass/mass.sum()


def fit(loss,w,seed):
    """Order is foreign, shuffled, historical local, and scrambled foreign."""
    x = np.asarray(loss)
    w,seed = index(w),index(seed)
    if x.shape!=(9,8,2,25) or not 0<=w<9 or not 1<=seed<=16:
        raise ValueError("Invalid training layout, destination or seed")
    eligible = x[np.arange(9)!=w,(seed-1)%8]
    regular = prior(eligible[:,0])
    shuffled = np.random.Generator(np.random.PCG64(seed)).permutation(regular)
    return np.stack((regular,shuffled,prior(x[w,:,0]),prior(eligible[:,1])))
