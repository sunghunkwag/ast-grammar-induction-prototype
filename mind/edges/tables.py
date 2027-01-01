"""Learn a graph policy on earlier outcomes and price separate hindsight paths."""
from math import fsum
from operator import index

import numpy as np

from judge.cycle import LOSS
from pooling.tables import _PRICES, _UNIT


def _codes(q,shape):
    q = np.asarray(q)
    if q.shape!=shape or q.dtype.kind not in "iu" or not np.all((q>0)&(q<65536)):
        raise ValueError("Expected valid integer wire forecasts")
    # The complement of a uint16 code must be taken in wider arithmetic.
    return q.astype(np.int64,copy=False)


def _inputs(y,cells,actions):
    y,cells = np.asarray(y),np.asarray(cells)
    if (y.ndim!=1 or not 1<=y.size<=1600 or y.dtype.kind not in "biu"
            or not np.all((y==0)|(y==1))):
        raise ValueError("Expected one to 1600 outcomes in bits")
    if (cells.shape!=(len(y),32) or cells.dtype.kind not in "iu"
            or not np.all((cells>=0)&(cells<48))):
        raise ValueError("Expected 32 valid cell indices per tick")
    return y,cells,_codes(actions,(len(y),32,5))


def _wide(y,q):
    # Across 32 widths a single cell can exceed 64 bits in one fragment.
    return _PRICES[np.where(y[:,None,None],q,65536-q)].astype(object)


def totals(y,cells,actions):
    """Pool prices across widths and ticks in exact units of 2^-49 bits."""
    y,cells,q = _inputs(y,cells,actions)
    costs = np.zeros((48,5),dtype=object)
    np.add.at(costs,cells,_wide(y,q))
    return costs


def fit(rows):
    """Minimize aggregate price over historical fragments, first tie wins."""
    rows = np.asarray(rows)
    if rows.ndim!=3 or rows.shape[1:]!=(48,5) or len(rows)==0:
        raise ValueError("Expected at least one 48 by 5 training table")
    # Require integers even for object archives and widen before any sum.
    try:
        wide = np.fromiter((index(v) for v in rows.flat),dtype=object,count=rows.size)
    except TypeError as exc:
        raise ValueError("Expected integer price totals") from exc
    if np.any(wide<0):
        raise ValueError("Negative price")
    return wide.reshape(rows.shape).sum(axis=0).argmin(axis=1)


def private(y,cells,actions):
    """Select each action from pooled evidence through the preceding tick."""
    y,cells,q = _inputs(y,cells,actions)
    costs = np.zeros((48,5),dtype=object)
    incurred = _wide(y,q)
    choices = np.empty_like(cells,dtype=np.int64)
    for t,keys in enumerate(cells):
        choices[t] = costs[keys].argmin(axis=1)
        # Even duplicate cells must see the same pre-disclosure statistics.
        np.add.at(costs,keys,incurred[t])
    return choices


def optimal(y,cells,actions,matching,positive):
    """Price the two retrospective choices. Never use these paths on support."""
    y,cells,q = _inputs(y,cells,actions)
    matching = _codes(matching,cells.shape)
    positive = _codes(positive,cells.shape)
    candidates = np.concatenate((q,matching[:,:,None],positive[:,:,None]),axis=2)
    prices = _PRICES[np.where(y[:,None,None],candidates,65536-candidates)]
    # Per width and action each sum has at most 1,600 wire prices. The
    # imported grid checks that even 1,600 copies of its maximum fit uint64.
    grid = np.empty((32,8),dtype=np.uint64)
    grid[:,:7] = prices.sum(axis=0)
    table = np.zeros((32,48,5),dtype=np.uint64)
    np.add.at(table,(np.arange(32),cells),prices[:,:,:5])
    grid[:,7] = table.min(axis=2).sum(axis=1)

    # Row-major order implements width then action as the tie breakers.
    i,a = divmod(int(grid[:,:7].argmin()),7)
    j = int(grid[:,7].argmin())
    indices = np.array([[i,a],[j,7]],dtype=np.int64)
    selected = table[j].argmin(axis=1)[cells[:,j]]
    winners = np.column_stack((candidates[:,i,a],q[np.arange(len(y)),j,selected]))

    # Reprice in chronological order independently of the width-cell grouping.
    for path,(w,k) in zip(winners.T,indices,strict=True):
        assigned = np.where(y,path,65536-path)
        cost = int(grid[w,k])
        if (sum(map(int,_PRICES[assigned]))!=cost or
                fsum(LOSS[assigned].tolist())!=cost/_UNIT):
            raise ValueError("Winner price differs from the exact grid")
    return winners,grid,indices
