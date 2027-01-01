"""Historical quartile dynamics and separate retrospective width pricing."""
from math import fsum

import numpy as np

from judge.cycle import LOSS
from pooling.tables import _PRICES, _UNIT


def fit(rows):
    """Combine complete transition counts, in segment order then width order."""
    rows = np.asarray(rows,dtype=np.float64)
    if (rows.ndim!=4 or rows.shape[1:]!=(32,4,4) or not 1<=len(rows)<=64 or
            not np.all(np.isfinite(rows)&(rows>=0))):
        raise ValueError("Expected nonnegative 32 by 4 by 4 transition counts per segment")
    # Preserve the same summation order regardless of input array strides.
    totals = np.add.accumulate(rows.reshape(-1,4,4),axis=0)[-1]
    counts = totals+.5
    transition = counts/counts.sum(axis=1,keepdims=True)
    # The independent control receives one half-count per column in total.
    columns = totals.sum(axis=0)+.5
    independent = np.tile(columns/columns.sum(),(4,1))
    return transition,independent


def _distribution(x,empty=False):
    if not np.all(np.isfinite(x)&(x>=0)):
        raise ValueError("Invalid probability")
    total = x.sum(axis=-1)
    missing = total==0
    if not np.all((np.abs(total-1)<=1e-12)|(empty&missing)):
        raise ValueError("Expected normalized probabilities")
    return missing


def weights(previous,matrix,strength=1.):
    """Apply a shared transition row mixture using the last completed group."""
    previous = np.asarray(previous,dtype=np.float64)
    matrix = np.asarray(matrix,dtype=np.float64)
    if (previous.ndim!=3 or previous.shape[1:]!=(32,4) or not 1<=len(previous)<=1600
            or matrix.shape!=(4,4) or not np.isscalar(strength) or not 0<=strength<=1):
        raise ValueError("Invalid history, transition matrix or strength")
    missing = _distribution(previous,empty=True)
    _distribution(matrix)
    out = np.einsum("twi,ij->twj",previous,matrix,optimize=False)
    if strength!=1:
        out *= strength
        out += (1-strength)*.25
    out[missing] = .25
    return out


def wire(likelihood,masses):
    """Condition the quartile mixture on the observed prefix before rounding."""
    likelihood = np.asarray(likelihood,dtype=np.float64)
    if (likelihood.ndim!=4 or likelihood.shape[1:]!=(32,4,2)
            or not 1<=len(likelihood)<=1600 or not np.all(np.isfinite(likelihood)&(likelihood>=0))):
        raise ValueError("Expected two raw likelihoods per width and quartile")
    masses = np.broadcast_to(np.asarray(masses,dtype=np.float64),likelihood.shape[:-1])
    _distribution(masses)
    joint = np.einsum("twi,twib->twb",masses,likelihood,optimize=False)
    total = joint[:,:,0]+joint[:,:,1]
    if not np.all(np.isfinite(total)&(total>0)&(total<=1+1e-12)):
        raise ValueError("Invalid prefix probability")
    p = joint[:,:,1]/total
    return np.clip(np.floor(65536*p+.5),1,65535).astype(np.int64)


def best(y,methods):
    """Use disclosed outcomes only for retrospective method and width selection."""
    y = np.asarray(y)
    q = np.asarray(methods)
    if (y.ndim!=1 or not 1<=len(y)<=1600 or y.dtype.kind not in "biu" or
            not np.all((y==0)|(y==1))):
        raise ValueError("Expected one to 1600 raw bits")
    if (q.ndim!=3 or q.shape[1:]!=(len(y),32) or len(q)==0 or q.dtype.kind not in "iu"
            or not np.all((q>=1)&(q<=65535))):
        raise ValueError("Expected 32 integer wire codes per method and tick")
    q = q.astype(np.int64,copy=False)
    # The maximum single trajectory is 1,600 * 16 bits. Never reduce across
    # methods or widths, which would exceed the uint64 price grid.
    assigned = np.where(y[None,:,None],q,65536-q)
    totals = _PRICES[assigned].sum(axis=1,dtype=np.uint64)
    k,w = divmod(int(totals.argmin()),32)
    path = q[k,:,w].copy()
    # Independent chronological replay of the first minimum in method order.
    codes = [int(v) if b else 65536-int(v) for b,v in zip(y,path,strict=True)]
    exact = int(totals[k,w])
    if (sum(int(_PRICES[v]) for v in codes)!=exact or
            fsum(float(LOSS[v]) for v in codes)!=exact/_UNIT):
        raise ValueError("Selected width price does not match its emitted path")
    return path,totals
