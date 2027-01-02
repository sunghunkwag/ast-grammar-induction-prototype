"""Exact-count loss floors for the retrospective switch analysis."""
from operator import index

import numpy as np

from spectrum.capacity import S,low

# All finite paths cost at most 1600 × 7 × S. The sentinel is used for
# unavailable transitions only and never appears in a completed row.
_INF = np.iinfo(np.int64).max


def _width(w):
    if not isinstance(w,(int,np.integer)) or not 2<=w<=17:
        raise ValueError("Expected a width from 2 through 17")
    return index(w)


def _fees(fees,minimum,maximum):
    a = np.asarray(fees)
    if (a.ndim!=2 or a.dtype!=np.int64 or not minimum<=len(a)<=maximum
            or not 2<=a.shape[1]<=17 or a.min()<0 or a.max()>7*S):
        raise ValueError("Invalid action price table")
    return a


def position(fees):
    """Minimum price for each exact number of switches at a single position.

    Entries [k,a] represent paths with k switches ending at action a. The
    cheapest predecessor suffices for every change except into that same
    action. There use the second minimum, including a tied minimum.
    """
    a = _fees(fees,1,800)
    costs = np.empty_like(a,order="C")
    scratch = np.empty_like(costs)
    costs[0] = a[0]
    rows = np.arange(len(a))
    for t in range(1,len(a)):
        prior = costs[:t]
        new = scratch[:t+1]
        # Retain all stay transitions before reusing prior as workspace.
        new[:-1] = prior
        new[-1].fill(_INF)
        winner = rows[:t],prior.argmin(axis=1)
        first = prior[winner]
        prior[winner] = _INF
        second = prior.min(axis=1)
        prior[:] = first[:,None]
        prior[winner] = second
        # A change increments the switch count exactly once.
        np.minimum(new[1:],prior,out=new[1:])
        new += a[t]
        costs,scratch = scratch,costs
    return costs.min(axis=1)


def _combine(left,right):
    """Min-plus convolution over the independent positions of a width."""
    if len(left)<len(right):
        left,right = right,left
    out = np.full(len(left)+len(right)-1,_INF,dtype=np.int64)
    for k,v in enumerate(right):
        region = out[k:k+len(left)]
        np.minimum(region,left+v,out=region)
    return out


def _fixed(a,w):
    # Empty positions in an incomplete window cost zero. Clock rotation at
    # the window boundary only permutes the terms in this sum.
    return sum(a[j::w].sum(axis=0).min() for j in range(min(len(a),w)))


def width(fees,w):
    """Return exact floors at switch counts 0 through len(fees) − w."""
    w = _width(w)
    a = _fees(fees,w,1600)
    result = position(a[::w])
    for j in range(1,w):
        result = _combine(result,position(a[j::w]))
    if (result.shape!=(len(a)-w+1,) or result[0]!=_fixed(a,w)
            or result.min()!=a.min(axis=1).sum()):
        raise ArithmeticError("Switch-count endpoints disagree")
    revised = sum(_fixed(part,w) for part in (a[:200],a[200:800],a[800:]))
    if result[:2*w+1].min()>revised:
        raise ArithmeticError("Two fixed revisions beat arbitrary switch sites")
    return result


def description(w):
    """Lower bounds in trillionths of a bit for the uniform count code.

    There are 17 initial actions per position and 16 alternatives at each
    changed site. The binomial term is accumulated with downward bounds
    on the log of each consecutive ratio, including ratios below one.
    """
    w = _width(w)
    n = 1600-w
    units = low(n+1,1)+w*low(17,1)
    out = np.empty(n+1,dtype=np.int64)
    out[0] = units
    for k in range(1,n+1):
        units += low(n-k+1,k)+4*S
        out[k] = units
    return out
