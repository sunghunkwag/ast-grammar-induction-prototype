"""Bounded width averaging and exact grid costs for carry-program screens."""
from operator import index

import numpy as np

from judge.carry import MEMORYLESS
from judge.cycle import LOSS
from pooling.tables import _PRICES,_UNIT


def collapse(y,raw):
    """Reduce 32 width forecasts per program before using each new observation.

    Keep widths contiguous in small batches. Use the same log masses, time
    order, reduction axis and rounding as interleave.mix.mixture. Whole
    trajectory prices are separate, exact integer sums on the wire grid.
    """
    y,raw = np.asarray(y),np.asarray(raw)
    if (y.ndim!=1 or not 1<=len(y)<=1600 or y.dtype.kind not in "biuf"
            or not np.all((y==0)|(y==1))):
        raise ValueError("Expected 1 to 1600 binary observations")
    if raw.shape!=(len(y),256,32) or raw.dtype!=np.uint16 or not raw.all():
        raise ValueError("Expected 256 by 32 nonzero uint16 codes per tick")
    q = np.empty((len(y),256),dtype=np.int64)
    width_costs = np.empty((256,32),dtype=np.uint64)
    for j in range(0,256,8):
        group = slice(j,j+8)
        paths = np.ascontiguousarray(raw[:,group],dtype=np.int32)
        assigned = np.where(y[:,None,None],paths,65536-paths)
        width_costs[group] = _PRICES[assigned].sum(axis=0,dtype=np.uint64)
        mass = np.empty(paths.shape,dtype=np.float64)
        mass[0] = 0.
        np.cumsum(LOSS[assigned[:-1]],axis=0,out=mass[1:])
        # The prior over 32 paths contributes exactly -5 bits of log mass.
        np.subtract(-5.,mass,out=mass)
        mass -= mass.max(axis=2,keepdims=True)
        np.exp2(mass,out=mass)
        value = (paths*mass).sum(axis=2)/mass.sum(axis=2)
        q[:,group] = np.clip(np.floor(value+.5),1,65535)
    totals = _PRICES[np.where(y[:,None],q,65536-q)].sum(axis=0,dtype=np.uint64)
    return q,width_costs,totals


def prior(rows):
    """Each segment contributes one normalized vote regardless of its losses."""
    rows = np.asarray(rows)
    if (rows.ndim!=2 or rows.shape[1] not in (16,256) or
            not 1<=len(rows)<=64 or rows.dtype!=np.uint64):
        raise ValueError("Expected 1 to 64 rows of 16 or 256 uint64 totals")
    # Remove the minimum on the integer grid before converting to binary64.
    extra = rows-rows.min(axis=1,keepdims=True)
    mass = np.exp2(-extra.astype(np.float64)/_UNIT)
    mean = (mass/mass.sum(axis=1,keepdims=True)).mean(axis=0)
    return (31/32)*mean+1/(32*rows.shape[1])


def fit(loss,w,seed):
    """Estimate regular, shuffled, local, displaced and restricted priors."""
    x = np.asarray(loss)
    w,seed = index(w),index(seed)
    if (x.shape!=(9,8,2,256) or x.dtype!=np.uint64 or
            not 0<=w<9 or not 1<=seed<=16):
        raise ValueError("Invalid carry training panel, destination or seed")
    panel = x[np.arange(9)!=w,(seed-1)%8]
    foreign = prior(panel[:,0])
    shuffled = np.random.Generator(np.random.PCG64(seed)).permutation(foreign)
    weights = np.stack((foreign,shuffled,prior(x[w,:,0]),prior(panel[:,1])))
    return weights,prior(panel[:,0,:][:,MEMORYLESS])
