"""Condition on the number of left decisions in a fixed design of event trials."""
from math import comb, log2, prod

import numpy as np

from hiring.controls import check


def split(left, y):
    """Return unconditional, assignment and count losses with a common exact numerator."""
    n, k = len(left), sum(y)
    check(n==len(y) and all(0<q<256 for q in left) and all(v in (0,1) for v in y),
          "Invalid branch trial")
    # Reverse both outcomes and probabilities when that reduces the polynomial degree.
    if k>n//2:
        k = n-k
        y = [1-v for v in y]
        left = [256-q for q in left]
    weights = [1]+[0]*k
    for i,q in enumerate(left):
        for j in range(min(k,i+1),0,-1):
            weights[j] = (256-q)*weights[j]+q*weights[j-1]
        weights[0] *= 256-q
    observed = prod(q if v else 256-q for q,v in zip(left,y,strict=True))
    check(observed<=weights[k]<=1<<(8*n),"Invalid conditional probability")
    total = 8*n-log2(observed)
    conditional = log2(weights[k])-log2(observed)
    count = 8*n-log2(weights[k])
    check(abs(total-conditional-count)<1e-9,"Failed assignment decomposition")
    return total, conditional, count


def trials(group, foreign, local):
    """One row per split. Only revealed complete groups can contribute."""
    events,_,totals,ctx = group
    rows = []
    for node,(lhs,rhs) in enumerate((((0,),(1,2,3,4)),((1,2),(3,4)),((1,),(2,)),((3,),(4,)))):
        eligible = ((totals[:,lhs].sum(axis=1)>0)&(totals[:,rhs].sum(axis=1)>0)
                    & np.isin(events,lhs+rhs))
        y = np.isin(events[eligible],lhs).astype(int).tolist()
        idx = ctx[eligible]
        def cost(table):
            return split(table[idx,node].astype(int).tolist(),y)
        n,k = len(y),sum(y)
        rows.append([n,k,log2(comb(n,k)),*cost(foreign),*cost(local)])
    return np.array(rows,dtype=float)


def validate(rows):
    check(rows.shape==(9,8,4,9) and rows.dtype==np.float64 and np.isfinite(rows).all() and
          (rows>=0).all(),"Invalid node prices")
    for n,k,uniform,f,fa,fc,l,la,lc in rows.reshape(-1,9):
        check(0<=k<=n<=800 and int(n)==n and int(k)==k and uniform==log2(comb(int(n),int(k)))
              and abs(f-fa-fc)<1e-9 and abs(l-la-lc)<1e-9 and max(f,l)<=8*n,
              "Inconsistent conditional prices")


LABELS = ("Foreign vs uniform assignment","Local vs uniform assignment",
          "Foreign vs local, assignment","Foreign vs local, count","Foreign vs local, total")


def contrasts(rows, units):
    """Per complete byte. Positive differences favor the first model."""
    _,_,uniform,f,fa,fc,l,la,lc = np.moveaxis(rows,-1,0)
    x = np.stack([uniform-fa,uniform-la,la-fa,lc-fc,l-f],axis=-1)/units[...,None,None]
    return np.stack([x[:,:,0],x[:,:,1:].sum(axis=2)],axis=2)


def checks(values):
    homes = values.mean(axis=1)
    omissions = (homes.sum(axis=0)-homes)/8
    return [bool((homes.mean(axis=0)[:,k]>0).all() and (omissions[:,:,k]>0).all()) for k in (0,2)]
