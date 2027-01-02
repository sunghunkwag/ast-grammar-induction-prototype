"""Conditional loss floors for cells, proposal status and fixed proposals."""
import numpy as np

from hiring.controls import check
from innovation.screen import arrays_digest
from spectrum.capacity import best, finish, low, high, S, tangent, chord


def solve(group):
    event,cell,match,total,end,ids = group
    n = len(event)
    check(1<=n<=800 and all(a.dtype.kind=="i" for a in group)
          and event.shape==end.shape==(n,) and (np.diff(end,prepend=0)>0).all()
          and cell.shape==match.shape==total.shape==ids.shape==(n,128)
          and (event[:-1]>=0).all() and event[-1]>=-1 and (ids>=-1).all()
          and (0<=cell).all() and (cell<109).all() and (0<=match).all()
          and (match<=total).all() and (total<=1<<25).all()
          and np.array_equal(total>0,ids>=0),"Invalid group ledger")
    free,status,tail = [0,0],[0,0],[0,0]
    rows,ideal,wire = [],[],[]
    for r,c,a,m,_,k in zip(*(v.tolist() for v in group),strict=True):
        active = [(v,i,b,d) for v,i,b,d in zip(k,c,a,m,strict=True) if d]
        check([v for v,_,_,_ in active]==sorted(set(k)-{-1}),"Duplicate or unsorted classes")
        by_cell = best((b,d) for _,_,b,d in active)
        t = sum(m)
        neutral = (a[0],m[0]) if k[0]==0 else (0,0)
        eligibility = best([neutral,(sum(a)-neutral[0],t-neutral[1])])
        for j in range(2):
            free[j] += by_cell[j]
            status[j] += eligibility[j]
        if r<0:
            tail = by_cell
            continue
        check(sum(b>0 for b in a)==1 and r in k and a[k.index(r)]>0,"Inconsistent hit")
        obs = c[k.index(r)]
        masses = {}
        for _,i,b,d in active:
            masses[i] = masses.get(i,0)+d
        v,b = masses[obs],sum(a)
        rows.append((obs,masses))
        ideal.append((low(v,b),high(v,b),S))
        wire.append(chord(b,v,t))
    solutions = [tangent(rows,terms) for terms in (ideal,wire)]
    bound = [max(f,answer[0]+t) for f,t,answer in zip(free,tail,solutions,strict=True)]
    return (np.array([finish(free),finish(status),finish(bound)],dtype=np.int64),
            np.array([s[1] for s in solutions],dtype=np.int64),
            np.stack([s[2] for s in solutions]))


def floors(groups):
    check(len(groups)==16,"Missing groups")
    bounds,gaps,hashes = [],[],[]
    for width,g in enumerate(groups,2):
        check(np.array_equal(g[4],np.minimum(np.arange(0,1600,width)+width,1600)) and
              (g[0][-1]<0)==bool(1600%width),"Missing full or partial group")
        check(np.all((g[5]<0) | (g[5]==np.where(g[1]==108,0,g[1]+1))),
              "Proposal identifier drift")
        b,d,w = solve(g)
        bounds.append(b)
        gaps.append(d)
        hashes.append(arrays_digest([*g,w]))
    return np.stack(bounds),np.stack(gaps),np.array(hashes,dtype="S64")
