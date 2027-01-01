"""External exhaustive comparison of resident pairs, without feedback into the worker."""
import numpy as np

from hiring.controls import check
from judge.cycle import LOSS

CHOICE=((np.arange(256)[:,None]>>np.arange(8))&1).astype(np.float64)
SHARED=8-CHOICE.sum(axis=1).astype(np.int64)


def mix(p,w,packets):
    check(p.shape==w.shape==(len(packets),2,8) and np.all(np.isfinite(p))
          and np.all((p>=0)&(p<=1)) and np.all(w>0)
          and np.allclose(w.sum(axis=2),1.,rtol=0,atol=1e-6),"Invalid resident forecast")
    def select(v):
        return v[:,0].sum(axis=1,keepdims=True)+(v[:,1]-v[:,0])@CHOICE.T
    total=select(w)
    check(np.all(total>0),"Empty subset")
    pred=select(w*p)/total
    q=np.clip(np.floor(pred*65536+.5),1,65535).astype(np.int64)
    native=packets[:,7:9]
    check(np.abs(q[:,[0,255]]-native).max()<=1,"Native bank mix mismatch")
    q[:,[0,255]]=native
    return q


def contexts(packets,y,seed):
    a,b=packets[:,7],packets[:,8]
    wins=np.where(y,b>a,b<a)
    null=np.random.default_rng(seed).integers(2,size=len(y))
    def encode(events):
        idx=np.zeros(len(y),dtype=np.int64)
        for lag in range(1,8):
            idx[lag:]|=events[:-lag].astype(np.int64)<<(7-lag)
        return idx
    return dict(win=encode(wins),raw=encode(y),random=encode(null))


def table(key,loss):
    out=np.zeros((128,256))
    np.add.at(out,key,loss)
    return out


def choose(t,bank=False):
    if bank:
        return (t[:,255]<t[:,0]).astype(np.int64)*255
    return t.argmin(axis=1)


def online(key,loss,prior):
    stats=prior.copy()
    policy=np.empty(len(key),dtype=np.int64)
    for begin in range(0,len(key),200):
        block=slice(begin,begin+200)
        policy[block]=choose(stats)[key[block]]
        np.add.at(stats,key[block],loss[block])
    return policy


def panel(packets,y,p,w,seed):
    q=mix(p,w,packets)
    return q,contexts(packets,y,seed),LOSS[np.where(y[:,None],q,65536-q)]
