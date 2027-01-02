"""Independent lower prices for complete groups under all fixed graph policies."""
from functools import lru_cache

import numpy as np

from factor import direct


UNIT = 1 << 12


def _ceil_log_power(n,power):
    """Integer ceiling of log2(n**power), including exact powers of two."""
    return (pow(int(n),power)-1).bit_length()


@lru_cache(None)
def _fees():
    return np.array([0]+[6*UNIT-_ceil_log_power(k,UNIT) for k in range(1,64)],np.int64)


@lru_cache(None)
def _slope_numerators(w):
    bits = 16*w
    error = 65537**w-(1<<bits)
    # The denominator of 2**(-u) + c is a divisor of 2**bits.
    return np.array([0]+[256*bits-_ceil_log_power((1<<(bits-u))+error,256)
                         for u in range(1,6*w+1)],np.int64)


def _node_prices(changes):
    n,w = changes.shape
    out = np.zeros((n,w,29),np.int64)
    row = np.arange(n)
    for i in range(w):
        for j,mask in enumerate(direct._masks(w,i)):
            probs,keys = direct._rates(changes,i,mask)
            p = probs[row,keys]
            out[:,i,j] = _fees()[np.where(changes[:,i],p,64-p)]
    return out


def _adjust(x):
    # Padding prices are zero, below all valid conditional prices.
    w = x.shape[1]
    u = (x.max(axis=2).sum(axis=1)+UNIT-1)//UNIT
    if np.any((u<1)|(u>6*w)):
        raise ArithmeticError("Invalid chord endpoints")
    num = _slope_numerators(w)[u]
    if np.any((num<0)|(num>256*u)):
        raise ArithmeticError("Invalid chord slope")
    return (x*num[:,None,None])//(256*u[:,None,None])


def _optimum(cost,mode="factor"):
    """Recover the chosen graph by layers, then index the costs of its edges."""
    fits = direct._best(cost,mode)
    n,w = fits.shape
    price = np.zeros(n,np.int64)
    for i in range(w):
        index = np.searchsorted(direct._masks(w,i),fits[:,i])
        price += cost[np.arange(n),i,index]
    return price


def bounds(y):
    """Rows for widths 2–8. Values precede the final width mixture correction."""
    y = direct._bits(y)
    result = np.zeros((7,4),np.int64)
    for w in range(2,9):
        n = len(y)//w
        if n==0:
            continue
        changes,_ = direct._groups(y[:n*w],w)
        x = _node_prices(changes)
        fixed = x.sum(axis=0,keepdims=True)
        lower = _adjust(x).sum(axis=0,keepdims=True)
        result[w-2] = (_optimum(fixed)[0],_optimum(fixed,"ordered")[0],
                       _optimum(x).sum(),_optimum(lower)[0]-n)
    return result
