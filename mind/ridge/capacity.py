"""Retrospective price floors for private regression trajectories.

A policy selects an indexed trajectory at each position. Every action always
updates on its own observations, including while a different action is in use.
No per-tick choices or forecasts go into the public capacity evidence.
"""
from fractions import Fraction

import numpy as np

from hiring.controls import check
from specialize.score import CHARGE
from spectrum.capacity import S,low

WINDOWS = (0,200,800,1600)
POLICIES = ("Fixed","Two revisions","Free per bit")
_WIDTHS = np.arange(2,18)
_STARTS = np.cumsum(_WIDTHS)-_WIDTHS
_VISITS = np.stack([np.concatenate([np.bincount(np.arange(a,b)%w,minlength=w)
                                    for w in _WIDTHS])
                    for a,b in zip(WINDOWS[:-1],WINDOWS[1:],strict=True)],axis=1)


def measure(y,q):
    """Return position × window × action prices and a per-width free floor."""
    y,q = np.asarray(y),np.asarray(q)
    check(y.shape==(1600,) and y.dtype.kind in "biuf" and np.all((y==0)|(y==1)),
          "Expected 1600 binary observations")
    check(q.shape==(1600,16,17) and q.dtype.kind in "iu" and
          q.min()>=512 and q.max()<=65024,"Code outside regression range")
    for i,w in enumerate(_WIDTHS):
        check((q[:w,i]==32768).all(),"Nonuniform opening word")

    paid = np.where(y[:,None,None],q,65536-q.astype(np.int64))
    unique,index = np.unique(paid,return_inverse=True)
    units = np.array([low(65536,int(v)) for v in unique],dtype=np.int64)
    charges = units[index.reshape(paid.shape)]
    free = charges.min(axis=2).sum(axis=0)
    grid = np.zeros((152,3,17),dtype=np.int64)
    slots = _STARTS+np.arange(1600)[:,None]%_WIDTHS
    for j in range(3):
        span = slice(WINDOWS[j],WINDOWS[j+1])
        np.add.at(grid[:,j],slots[span],charges[span])
    return grid,free


def floors(grid,free):
    """Return home × width × policy floors, in trillionths of a bit."""
    check(grid.shape==(9,152,3,17) and free.shape==(9,16)
          and grid.dtype==free.dtype==np.int64,"Capacity archive layout")
    # At least the first observation of each position costs exactly one bit.
    # No prediction costs more than seven. Check before any loss sums.
    check((grid>=0).all() and (grid[:,:,0]>=S).all() and
          (grid<=_VISITS[...,None]*(7*S)).all(),"Position price out of range")
    fixed = np.add.reduceat(grid.sum(axis=2).min(axis=-1),_STARTS,axis=1)
    split = np.add.reduceat(grid.min(axis=-1).sum(axis=2),_STARTS,axis=1)
    check((fixed>=split).all() and (split>=free).all() and (free>=_WIDTHS*S).all(),
          "Impossible loss floors")
    return np.stack((fixed,split,free),axis=-1)


def limits(x,a):
    """Give free Base fallback per visit after taking the best width.

    The wire relaxation follows partial/CAPACITY.md and requires a one-code-unit
    tolerance at the output of each hypothetical Bayesian mixture. This is a
    separate, data-dependent calculation from the Uniform argument in REPLAY.md.
    """
    ideal = floors(x["grid"],x["free"]).min(axis=1)
    bits = a["costs"][:,:,1,:,2]
    base = bits[:,:,:233].min(axis=2)
    paid = [sum(map(Fraction,bits[:,w,0].tolist()))+16*Fraction(CHARGE) for w in range(9)]
    gains = []
    for w in range(9):
        rows = []
        for n in ideal[w].tolist():
            value = Fraction(n,S)
            pair = [value,value*Fraction(219,220)-Fraction(38,1000)]
            rows.append([sum(max(0,Fraction(b)-f) for b in base[:,w].tolist()) for f in pair])
        gains.append(rows)
    out = []
    for drop in (None,*range(9)):
        homes = [w for w in range(9) if w!=drop]
        total = sum(paid[w] for w in homes)
        out.append([[100*sum(gains[w][m][t] for w in homes)/total for t in range(2)]
                    for m in range(3)])
    return ideal,out
