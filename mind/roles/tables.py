"""Fit ranked-lag rules on historical blocks and price retrospective optima."""
from math import fsum
from operator import index

import numpy as np

from judge.cycle import LOSS
from pooling.tables import _PRICES,_UNIT


def _inputs(y,q):
    y,q = np.asarray(y),np.asarray(q)
    if (y.ndim!=1 or not 1<=len(y)<=1600 or y.dtype.kind not in "biuf"
            or not np.all((y==0)|(y==1))):
        raise ValueError("Expected 1 to 1600 binary observations")
    if (q.shape!=(len(y),64) or q.dtype.kind not in "iu" or
            not np.all((q>0)&(q<65536))):
        raise ValueError("Expected 64 valid mask codes per tick")
    return y,q.astype(np.int64,copy=False)


def block_costs(y,q):
    """One exact 2^-49 bit cost for every mask and complete or partial block."""
    y,q = _inputs(y,q)
    prices = _PRICES[np.where(y[:,None],q,65536-q)]
    return np.add.reduceat(prices,np.arange(0,len(y),128),axis=0)


def _blocks(costs,cells):
    costs,cells = np.asarray(costs),np.asarray(cells)
    # At most thirteen blocks of 128 predictions each. The largest possible
    # block charge is 2^60 units, so one fragment fits in uint64.
    if (costs.ndim!=2 or costs.shape[1]!=64 or not 1<=len(costs)<=13 or
            costs.dtype!=np.uint64 or np.any(costs>128*16*_UNIT)):
        raise ValueError("Invalid block costs for one fragment")
    if (cells.shape!=(len(costs),) or cells.dtype.kind not in "iu" or
            not np.all((cells>=0)&(cells<16))):
        raise ValueError("Expected a cell in 0 to 15 per block")
    return costs,cells.astype(np.int64,copy=False)


def totals(costs,cells):
    """Sum one fragment's block charges by cell without changing the grid."""
    costs,cells = _blocks(costs,cells)
    table = np.zeros((16,64),dtype=np.uint64)
    np.add.at(table,cells,costs)
    return table


def fit(loss,w,seed):
    """Fit four banks on other homes, shuffle dynamic actions and match local volume."""
    loss = np.asarray(loss)
    w,seed = index(w),index(seed)
    if (loss.shape!=(9,8,4,16,64) or loss.dtype!=np.uint64 or
            not 0<=w<9 or not 1<=seed<=16):
        raise ValueError("Expected nine homes, eight segments, four banks and a valid seed")
    # Widen before summing across fragments. Each object is a Python integer.
    panel = loss[np.arange(9)!=w,(seed-1)%8].astype(object).sum(axis=0)
    dynamic,absolute,anchored,excluded = panel.argmin(axis=2)
    constant = int(panel[0].sum(axis=0).argmin())
    shuffled = np.random.Generator(np.random.PCG64(seed)).permutation(dynamic)
    local = loss[w,:,0].astype(object).sum(axis=0).argmin(axis=1)
    rules = np.stack((absolute,anchored,dynamic,shuffled,local,excluded))
    return rules.astype(np.uint8),constant


def private(costs,cells):
    """Select before charging the current block. Private histories start empty."""
    costs,cells = _blocks(costs,cells)
    table = np.zeros((16,64),dtype=np.uint64)
    actions = np.empty(len(costs),dtype=np.uint8)
    for i,cell in enumerate(cells):
        actions[i] = table[cell].argmin()
        table[cell] += costs[i]
    return actions


def optimal(y,q,cells,delayed):
    """Hindsight only. Interleave standalone and blended fixed, cell and block optima."""
    y,q = _inputs(y,q)
    delayed = np.asarray(delayed)
    if (delayed.shape!=y.shape or delayed.dtype.kind not in "iu" or
            not np.all((delayed>0)&(delayed<65536))):
        raise ValueError("Expected one valid delayed code per tick")
    blended = (q+delayed.astype(np.int64)[:,None]+1)//2
    blocks = np.arange(len(y))//128
    codes = np.empty((len(y),6),dtype=np.int64)
    actions = np.empty((6,blocks[-1]+1),dtype=np.uint8)
    for mode,bank in enumerate((q,blended)):
        costs,cells = _blocks(block_costs(y,bank),cells)
        fixed = costs.sum(axis=0)
        table = totals(costs,cells)
        actions[mode] = fixed.argmin()
        actions[2+mode] = table.argmin(axis=1)[cells]
        actions[4+mode] = costs.argmin(axis=1)
        optimum = (fixed.min(),table.min(axis=1).sum(),costs.min(axis=1).sum())
        for col,target in zip(range(mode,6,2),optimum,strict=True):
            path = bank[np.arange(len(y)),actions[col,blocks]]
            # Independent pricing uses the original binary64 judge table.
            realized = LOSS[np.where(y,path,65536-path)]
            if fsum(realized.tolist())!=int(target)/_UNIT:
                raise ValueError("Replayed path does not attain the registered optimum")
            codes[:,col] = path
    return codes,actions
