"""Private stopping schedules, exact backwards fitting and a separate hindsight search."""
from math import fsum

import numpy as np

from interleave import mix
from judge.cycle import LOSS
from pooling.tables import _PRICES, _UNIT


def _inputs(y,codes):
    y,q = np.asarray(y),np.asarray(codes)
    if (y.ndim!=1 or not 1<=len(y)<=1600 or y.dtype.kind not in "biu"
            or not np.all((y==0)|(y==1))):
        raise ValueError("Expected a raw bit sequence")
    if (q.ndim!=3 or q.shape[:2]!=(len(y),32) or not q.shape[2]
            or q.dtype.kind not in "iu" or not np.all((q>=1)&(q<=65535))):
        raise ValueError("Expected 32 widths of nonzero 16-bit wire codes")
    return y,q.astype(np.int64,copy=False)


def prices(y,codes):
    """Price each (width, schedule) independently in units of 2^-49 bits."""
    y,q = _inputs(y,codes)
    # One trajectory fits uint64 even at the maximum wire charge. A
    # historical panel of trajectories requires wider sums in fit().
    return _PRICES[np.where(y[:,None,None],q,65536-q)].sum(axis=0,dtype=np.uint64)


def _bins(bins,shape):
    b = np.asarray(bins)
    if b.shape!=shape or b.dtype.kind not in "iu" or not np.all((0<=b)&(b<=3)):
        raise ValueError("Expected three residual bins or unavailable (3)")
    return b.astype(np.int64,copy=False)


def fit(bins,prices):
    """Stop on strict improvement over the already fitted later decisions."""
    p = np.asarray(prices)
    if p.ndim!=3 or not len(p) or p.shape[1:]!=(32,5) or p.dtype.kind not in "iu" or np.any(p<0):
        raise ValueError("Expected nonnegative integer prices for five schedules")
    b = _bins(bins,(len(p),32,4)).reshape(-1,4)
    wide = p.reshape(-1,5).astype(object)
    later = wide[:,0].copy()
    rule = np.zeros(12,dtype=np.uint8)
    for stage in reversed(range(4)):
        for cell in range(3):
            eligible = b[:,stage]==cell
            now = wide[eligible,stage+1]
            if now.sum()<later[eligible].sum():
                rule[3*stage+cell] = 1
                later[eligible] = now
    return rule


def _choices(b,rules):
    # Work backwards, so any earlier stop overrides every later decision.
    # The extra zero at index 12 forces continuation for unavailable stages.
    augmented = np.pad(rules,((0,0),(0,1)))
    choices = np.zeros((len(rules),32),dtype=np.uint8)
    for stage in reversed(range(4)):
        cells = np.where(b[:,stage]==3,12,3*stage+b[:,stage])
        choices[augmented[:,cells]!=0] = stage+1
    return choices


def picks(bins,rule):
    """One schedule index per width. Zero means no birth."""
    rule = np.asarray(rule)
    if rule.shape!=(12,) or rule.dtype.kind not in "biu" or not np.all((rule==0)|(rule==1)):
        raise ValueError("Expected twelve stop bits")
    return _choices(_bins(bins,(32,4)),rule[None,:])[0].astype(np.int64)


def search(y,codes,bins):
    """Use answers to price every common rule. Never use the winner on support."""
    y,q = _inputs(y,codes)
    if q.shape[2]!=5:
        raise ValueError("Expected never and four forced births")
    rules = ((np.arange(4096)[:,None]>>np.arange(12))&1).astype(np.uint8)
    choices = _choices(_bins(bins,(32,4)),rules)
    # Keep the smallest mask for each vector. Iterating in ascending mask
    # order also resolves equal prices between different vectors.
    indices = np.sort(np.unique(choices,axis=0,return_index=True)[1])
    seen = set()
    best = None
    for mask in indices:
        path = mix.mixture(y,q[:,np.arange(32),choices[mask]])
        seen.add(path.astype("<u2").tobytes())
        cost = int(_PRICES[np.where(y,path,65536-path)].sum(dtype=np.uint64))
        if best is None or cost<best:
            best,winner,selected = cost,mask,path
    assigned = [int(v) if bit else 65536-int(v) for bit,v in zip(y,selected,strict=True)]
    if (sum(int(_PRICES[x]) for x in assigned)!=best or
            fsum(float(LOSS[x]) for x in assigned)!=best/_UNIT):
        raise ValueError("Winning mask failed independent repricing")
    return selected,np.array([winner,len(indices),len(seen)],dtype=np.int64)
