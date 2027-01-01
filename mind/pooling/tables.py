"""Exact prequential training scores and hindsight bounds for private pooling."""
from math import fsum

import numpy as np

from judge.cycle import LOSS
from judge.pooling import wire


_UNIT = 1 << 49
_PRICES = np.zeros(65536,dtype=np.uint64)
_PRICES[1:] = LOSS[1:]*_UNIT
if (not np.array_equal(_PRICES[1:]/_UNIT,LOSS[1:])
        or 1600*int(_PRICES.max())>np.iinfo(np.uint64).max):
    raise ValueError("Wire prices cannot be accumulated exactly for one lag")
_PRICES.flags.writeable = False


def _inputs(y,cells,action):
    y,cells = np.asarray(y),np.asarray(cells)
    action = np.asarray(action,dtype=np.float64)
    if (y.ndim!=1 or not 0<y.size<=1600 or y.dtype.kind not in "biuf"
            or not np.all((y==0)|(y==1))):
        raise ValueError("Expected 1 to 1600 binary outcomes")
    if (cells.shape!=(y.size,8) or cells.dtype.kind not in "iu"
            or not np.all((cells>=0)&(cells<64))
            or action.shape!=(y.size,8,5) or not np.all((action>=0)&(action<=1))):
        raise ValueError("Expected eight cells and five probabilities per cell")
    return y,cells,action


def _wide(y,action):
    q = wire(action)
    # Eight lags can contribute to the same cell in the same tick. Widen
    # before any reduction so training panels can also be added safely.
    return _PRICES[np.where(y[:,None,None],q,65536-q)].astype(object)


def totals(y,cells,action):
    """Return (64,5) Python integer loss sums, each in units of 2^-49 bits."""
    y,cells,action = _inputs(y,cells,action)
    costs = np.zeros((64,5),dtype=object)
    np.add.at(costs,cells,_wide(y,action))
    return costs


def private(y,cells,action):
    """Select each lag's action with all disclosures strictly before this tick."""
    y,cells,action = _inputs(y,cells,action)
    incurred = _wide(y,action)
    costs = np.zeros((64,5),dtype=object)
    chosen = np.empty(cells.shape,dtype=np.int64)
    for t,keys in enumerate(cells):
        chosen[t] = costs[keys].argmin(axis=1)
        # Repeated keys must all contribute, only after all eight choices.
        np.add.at(costs,keys,incurred[t])
    return chosen


def optimal(y,cells,action,delayed):
    """Find 16 independently optimal fixed tables. These use future outcomes."""
    y,cells,action = _inputs(y,cells,action)
    delayed = np.asarray(delayed)
    if (delayed.shape!=y.shape or delayed.dtype.kind not in "iu"
            or not np.all((delayed>0)&(delayed<65536))):
        raise ValueError("Expected one valid delayed wire code per tick")
    q = wire(np.concatenate((action,.5*(action+delayed[:,None,None]/65536)),axis=1))
    table = np.zeros((16,64,5),dtype=np.uint64)
    columns = np.arange(16)
    keys = np.tile(cells,(1,2))
    np.add.at(table,(columns,keys),_PRICES[np.where(y[:,None,None],q,65536-q)])
    choices = table.argmin(axis=2).astype(np.uint8)
    selected = choices[columns,keys]
    path = np.take_along_axis(q,selected[:,:,None],axis=2)[:,:,0]
    # Reprice through the original binary64 loss table, independently of the
    # cell grouping. Every column has at most 1600 realized observations.
    optimum = table.min(axis=2).sum(axis=1)
    losses = LOSS[np.where(y[:,None],path,65536-path)]
    if any(fsum(row.tolist())!=int(cost)/_UNIT for row,cost in zip(losses.T,optimum,strict=True)):
        raise ValueError("Replayed path does not achieve the cell-wise bound")
    return path,choices
