"""External opportunity calculations on pre-reveal forecasts and strictly past events."""
from math import fsum

import numpy as np

from judge.cycle import codes
from judge.referee import _LOSS

LOSS=np.asarray(_LOSS)


def design(packets,y,seed,kind="win",depth=7):
    n=len(y)
    if kind=="win":
        a,b=packets[:,7],packets[:,8]
        event=np.where(y,b>a,b<a)
    elif kind=="raw":
        event=y
    elif kind=="random":
        event=np.random.default_rng(seed).integers(2,size=n)
    else:
        raise ValueError(kind)
    nodes=np.zeros((n,depth+1),dtype=np.int64)
    q=np.empty((n,depth+1,3),dtype=np.int64)
    q[:,:,0]=packets[:,0,None]
    q[:,:,1]=packets[:,8,None]
    for j in range(depth+1):
        if j:
            nodes[:,j]=2*nodes[:,j-1]+1
            nodes[j:,j]+=event[:-j]
        q[:,j,2]=codes(nodes[:,j],y)
    return dict(nodes=nodes,q=q,loss=LOSS[np.where(y[:,None,None],q,65536-q)],
                size=(1<<(depth+1))-1)


def costs(panel,start=0,stop=None):
    ids=panel["nodes"][start:stop].ravel()
    losses=panel["loss"][start:stop]
    return np.stack([np.bincount(ids,weights=losses[:,:,k].ravel(),minlength=panel["size"])
                     for k in range(3)],axis=1)


def solve(table,private=False):
    """Complete binary tree. Stops win ties in the registered action order."""
    first=int(private)
    actions=first+table[:,first:].argmin(axis=1)
    best=table[np.arange(len(table)),actions].copy()
    end=len(table)//2
    while end:
        start=end//2
        split=best[end:2*end+1:2]+best[end+1:2*end+1:2]
        # The shared and cold actions at a node are identical to repeating
        # them at both children. Avoid selecting that duplicate by roundoff.
        chosen=split<best[start:end]-1e-11
        actions[start:end]=np.where(chosen,3,actions[start:end])
        best[start:end]=np.where(chosen,split,best[start:end])
        end=start
    return float(best[0]),actions


def apply(panel,actions):
    decisions=actions[panel["nodes"]]
    level=np.argmax(decisions!=3,axis=1)
    indices=np.arange(len(level))
    chosen=decisions[indices,level]
    if np.any(chosen==3):
        raise ValueError("Attempted a split past the depth limit")
    return panel["q"][indices,level,chosen],chosen


def adapt(panel,prior):
    """Select a tree at the start of each block using previous blocks only."""
    stats=prior.copy()
    votes,chosen=[],[]
    for start in range(0,len(panel["nodes"]),200):
        _,rule=solve(stats)
        stop=start+200
        part={k:panel[k][start:stop] for k in ("nodes","q")}
        v,c=apply(part,rule)
        votes.append(v)
        chosen.append(c)
        stats+=costs(panel,start,stop)
    return np.concatenate(votes),np.concatenate(chosen)


def raw(q,y):
    return fsum(LOSS[np.where(y,q,65536-q)].tolist())
