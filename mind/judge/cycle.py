"""Independent opportunity arithmetic on prefix counts. No learner interface."""
from hashlib import sha256
from math import fsum

import numpy as np

from judge.referee import _LOSS

TYPES=("phase","cross","random","mixed")
LABELS=("global",)+tuple(f"past{i}" for i in range(1,129))+tuple(
    f"{t}{i}" for t in TYPES for i in range(2,129))
LOSS=np.asarray(_LOSS)


def codes(keys,y):
    """Stable ordering within each group makes both sufficient statistics exclusive."""
    order=np.argsort(keys,kind="stable")
    group=keys[order]
    index=np.arange(len(y))
    begin=np.maximum.accumulate(np.where(np.r_[True,group[1:]!=group[:-1]],index,0))
    cumulative=np.empty(len(y)+1,dtype=np.int64)
    cumulative[0]=0
    np.cumsum(y[order],out=cumulative[1:])
    ones=cumulative[:-1]-cumulative[begin]
    denominator=index-begin+1
    q=np.empty(len(y),dtype=np.int64)
    q[order]=((2*ones+1)*32768+denominator//2)//denominator
    return np.clip(q,1,65535)


def paths(y,seed):
    n=len(y)
    tick=np.arange(n)
    history={}
    yield "global",codes(np.zeros(n,dtype=np.int64),y)
    for p in range(1,129):
        bit=np.zeros(n,dtype=np.int64)
        bit[p:]=y[:-p]
        history[p]=bit
        yield f"past{p}",codes(bit,y)
    random={}
    for t in TYPES:
        for p in range(2,129):
            if t=="random":
                blocks=np.tile(np.arange(p),((n+p-1)//p,1))
                random[p]=np.random.default_rng(seed*1000+p).permuted(blocks,axis=1).ravel()[:n]
            phase=random[p] if t in ("random","mixed") else tick%p
            keys=phase if t in ("random","phase") else 2*phase+history[p]
            yield f"{t}{p}",codes(keys,y)


def price(y,seed,native_packets):
    """Count unique quantized trajectories including all native options."""
    def signature(q):
        return sha256(np.asarray(q,dtype="<u2").tobytes()).digest()
    distinct={signature(q) for q in native_packets}
    costs=[]
    for expected,(label,q) in zip(LABELS,paths(y,seed),strict=True):
        if expected!=label:
            raise ValueError("Unexpected option order")
        distinct.add(signature(q))
        costs.append(fsum(LOSS[np.where(y,q,65536-q)].tolist()))
    return costs,len(distinct)
