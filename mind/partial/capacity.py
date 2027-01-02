"""Loss floors for fixed policies, two revisions, or free decisions within a width."""
from fractions import Fraction

import numpy as np

from hiring.controls import check
from spectrum.capacity import S,low
from specialize.score import CHARGE

WINDOWS = (0,200,800,1600)
POLICIES = ("Fixed","Two revisions","Free per bit")


def measure(y,r):
    """Keep aggregate losses per cell only. All 17 actions have the same initial code."""
    n = len(y)
    check(n==1600 and all(r[k].shape==(1600,16) for k in ("S","L","cell","anchor")),
          "Unexpected context trace")
    actions = np.arange(17)
    prices = np.zeros((16,3,36,17),dtype=np.int64)
    free = np.zeros(16,dtype=np.int64)
    values = {}
    for i in range(16):
        s,l,a,c = (r[k][:,i] for k in ("S","L","anchor","cell"))
        q = ((16-actions)*s[:,None]+actions*l[:,None]+8)//16
        actual = np.where((y^a)[:,None],q,65536-q)
        check(actual.min()>=40 and actual.max()<=65536-40 and
              np.all(actual[:i+2]==32768) and np.all((c>=0)&(c<36)),"Code outside KT range")
        unique,index = np.unique(actual,return_inverse=True)
        for v in unique.tolist():
            if v not in values:
                values[v] = low(65536,v)
        charges = np.array([values[v] for v in unique],dtype=np.int64)[index.reshape(actual.shape)]
        free[i] = charges.min(axis=1).sum()
        for j in range(3):
            sl = slice(*WINDOWS[j:j+2])
            np.add.at(prices[i,j],c[sl],charges[sl])
    return prices,free


def floors(prices,free):
    """The first two axes are home and width. Last three are window, cell and k."""
    check(prices.shape==(9,16,3,36,17) and free.shape==(9,16)
          and prices.dtype==free.dtype==np.int64,"Capacity archive layout")
    check((prices>=0).all() and (prices<=1600*11*S).all() and
          (prices.sum(axis=-2)<=np.diff(WINDOWS)[:,None]*11*S).all(),"Price out of range")
    fixed = prices.sum(axis=2).min(axis=-1).sum(axis=-1)
    split = prices.min(axis=-1).sum(axis=(2,3))
    check((fixed>=split).all() and (split>=free).all() and (free>=np.arange(2,18)*S).all(),
          "Impossible loss floors")
    return np.stack((fixed,split,free),axis=-1)


def limits(x,a):
    """Return exact fractions so the omission decision avoids rounding to a threshold."""
    ideal = floors(x["grid"],x["free"]).min(axis=1)
    charge = Fraction(CHARGE)
    bits = a["costs"][:,:,1,:,2]
    base = bits[:,:,:220].min(axis=2)
    paid = [sum(map(Fraction,bits[:,w,0].tolist()))+16*charge for w in range(9)]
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
