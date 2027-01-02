"""Paired opportunity charges and earlier-support selection on the spent pair."""
from fractions import Fraction
from pathlib import Path

import numpy as np

from hiring.controls import check
from horizon import score as earlier
from horizon.score import LABELS as PRIOR
from specialize.score import CHARGE

ORIGINAL = Path("horizon/results/paths.npz")
MODES = ("local","replay","independent","chain","joint","pair","blend","factor","shuffle",
         "ordered","forest","reverse","strip")
LABELS = PRIOR + tuple(m if m=="factor" else m+"_factor" for m in MODES)
GROUPS = ("Base","Full","Null","Restricted Base","Restricted Full","Restricted Null")
PREFIX = np.array([25,100,200])


def expand(c,h):
    """Keep the published archive small. Check all repeated paths before joining it."""
    with np.load(ORIGINAL,allow_pickle=False) as src:
        costs,hashes = earlier.expand(src["costs"],src["hashes"])
    check(c.shape==(16,9,2,20,3) and h.shape==c.shape[:-1] and
          np.array_equal(costs[...,:7,:],c[...,:7,:]) and
          np.array_equal(hashes[...,:7],h[...,:7]),"Changed sandbox or neutral path")
    return np.concatenate([costs,c[...,7:,:]],axis=3),np.concatenate([hashes,h[...,7:]],axis=3)


def menus(c):
    """Choose by complete support once. Never change choices on the query."""
    rows = []
    for start in (0,6):
        for addition in ([],[345],[346]):
            indices = np.array([*range(start,345),*addition])
            rows.append(indices[c[:,:,0,:,2][:,:,indices].argmin(axis=2)])
    return np.stack(rows,axis=2)


def charges(query):
    check(query.shape==(16,9,351) and np.isfinite(query).all() and query.min()>0,"Query prices")
    best = query[:,:,:345].min(axis=2)
    exact = lambda x:sum(map(Fraction,x.ravel().tolist()))
    raw = exact(query[:,:,0])
    paid = raw+144*Fraction(CHARGE)
    gain = exact(best)-exact(np.minimum(best,query[:,:,345]))
    return dict(pool_bits=float(raw),paid_bits=float(paid),ref_bits=float(exact(best)),
                gain_bits=float(gain),opportunity_pct=float(100*gain/paid),
                improved=int((best>query[:,:,345]).sum()),causal_threshold=bool(50*gain>=paid))


def summarize(c,h):
    c,h = expand(c,h)
    chosen = menus(c)
    check(len(set(LABELS))==351 and c.shape==(16,9,2,351,3) and h.shape==c.shape[:-1],"Layout")
    check(np.all(np.diff(c,axis=-1,prepend=0.)>0) and
          np.all(np.diff(c,axis=-1,prepend=0.)<=[3200,9600,12800]),"Invalid prices")
    p = charges(c[:,:,1,:,2])
    q = h[:,:,1]
    duplicate = lambda x:sum(351-len(set(row)) for row in x.reshape(-1,351))
    return dict(pooled=p,selections=chosen.tolist(),duplicate_query=duplicate(q),
                duplicate_both=duplicate(h),decision="check_capacity" if p["causal_threshold"] else "omit")
