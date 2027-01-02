"""Exact group maxima by a subset maximum transform followed by sink removal."""
from math import prod
from operator import index

import numpy as np

from factor import direct


def _width(value):
    w = index(value)
    if not 2<=w<=8:
        raise ValueError("Expected width between two and eight")
    return w


def _tables(changes):
    """For each node, maximize its realized numerator over subsets of available parents."""
    n,w = changes.shape
    best = np.zeros((w,1<<w,n),np.uint8)
    rows = np.arange(n)
    for i in range(w):
        for m in direct._masks(w,i):
            rates,key = direct._rates(changes,i,m)
            p = rates[rows,key]
            best[i,m] = np.where(changes[:,i],p,64-p)
    # Initially only valid masks have positive weight. At each bit allow
    # the child to ignore the corresponding parent even when it is present.
    for bit in range(w):
        pairs = best.reshape(-1,2,1<<bit,n)
        np.maximum(pairs[:,0],pairs[:,1],out=pairs[:,1])
    return best


def maximum(y,w):
    """Optimal realized products for complete groups, including the initial fair group."""
    y,w = direct._bits(y),_width(w)
    n = len(y)//w
    if not n:
        return np.empty(0,np.int64)
    changes,_ = direct._groups(y[:w*n],w)
    choices = _tables(changes)
    opt = np.zeros((1<<w,n),np.int64)
    opt[0] = 1
    for subset in range(1,1<<w):
        left = subset
        while left:
            node = left.bit_length()-1
            rem = subset^(1<<node)
            np.maximum(opt[subset],opt[rem]*choices[node,rem],out=opt[subset])
            left ^= 1<<node
    return opt[-1].copy()


def _lower_price(numerator,exponent):
    """Floor of the negative binary logarithm of numerator divided by 2**exponent."""
    ceil = numerator.bit_length()-1+int(bool(numerator&(numerator-1)))
    return exponent-ceil


def floors(maxima,w):
    """Ideal and perturbed price floors in whole bits before mixing widths."""
    w = _width(w)
    m = np.asarray(maxima)
    if (m.ndim!=1 or m.dtype.kind not in "iu" or len(m)>1600//w or
            np.any(m<1) or np.any(m>63**w)):
        raise ValueError("Invalid complete-group numerators")
    n = len(m)
    numbers = [int(x) for x in m]
    ideal = prod(numbers)
    # Each upper probability is (65537/65536)**(w-1) times
    # (65536*maximum + 64**w) / (65536*64**w).
    wire = pow(65537,(w-1)*n)*prod((x<<16)+(1<<(6*w)) for x in numbers)
    return _lower_price(ideal,6*w*n),_lower_price(wire,22*w*n)
