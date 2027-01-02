"""Conditional loss floors for count access, unseen status and fixed factors."""
from decimal import Decimal,localcontext
from functools import lru_cache

import numpy as np
from scipy.optimize import minimize

from hiring.controls import check
from innovation.screen import arrays_digest

S = 10**12                   # Logarithm and gradient units
U = S//10**6                 # One microbit
GRID = 65536


@lru_cache(maxsize=65536)
def log_interval(n):
    """log2(n), enclosed by two integers in units 1/S.

    The nontrivial inputs lie between 2 and 2^62. The correctly rounded
    logarithms and division at 48 significant digits have absolute error
    below 1e-42 before scaling. Widen by one full grid unit each way.
    """
    n = int(n)
    check(0<n<1<<62,"Log argument outside certified range")
    if not n & (n-1):
        return ((n.bit_length()-1)*S,)*2
    with localcontext() as ctx:
        ctx.prec = 48
        v = int(Decimal(n).ln()*S/Decimal(2).ln())
    return v-1,v+2


def low(n,d):
    return log_interval(n)[0]-log_interval(d)[1] if n!=d else 0


def high(n,d):
    return -low(d,n)


def shifted(m,a):
    return low(m*GRID,a*GRID+m)


def chord(a,m,t):
    """Minorize -log2((a/m) 2^(-x) + delta) on 0 <= x <= log2(d/m)."""
    d = m+256*(t-m)
    lo,hi = shifted(m,a),high(m*GRID,a*GRID+m)
    if d==m:
        return lo,hi,0
    slope = max(0,(shifted(d,a)-hi)*S//high(d,m))
    check(0<=slope<=S,"Invalid slope")
    return lo,hi,slope


def witness(rows,slopes):
    """A numerical fit only supplies a point. The certificate uses integer masses."""
    fit = np.full(162,2048,dtype=np.int64)
    if not len(rows):
        return fit
    a = np.zeros((len(rows),162))
    for j,(observed,masses) in enumerate(rows):
        for k,m in masses.items():
            a[j,k] = m
    index = np.flatnonzero(a.sum(axis=0))
    a = a[:,index]
    weight = np.array(slopes,dtype=float)/S
    observed = np.bincount([r[0] for r in rows],weights=weight,minlength=162)[index]
    def objective(x):
        scale = np.exp(x)
        den = a@scale
        return weight@np.log(den)-observed@x,scale*((weight/den)@a)-observed
    result = minimize(objective,np.zeros(len(index)),method="L-BFGS-B",jac=True,
                      bounds=[(-np.log(16.),np.log(16.))]*len(index),
                      options={"maxiter":250,"ftol":1e-14,"gtol":1e-9})
    check(np.isfinite(result.x).all(),"Nonfinite witness")
    fit[index] = np.rint(2048*np.exp(result.x)).clip(128,32768).astype(np.int64)
    return fit


def tangent(rows,terms):
    """Support the convex loss in log2 factors. Minimize the plane over the box."""
    fit = witness(rows,[term[2] for term in terms])
    z = fit.tolist()
    left,right = [0]*162,[0]*162
    lower = upper = 0
    for (obs,masses),(lo,hi,slope) in zip(rows,terms,strict=True):
        den = sum(z[j]*m for j,m in masses.items())
        v = z[obs]*masses[obs]
        lower += lo+slope*low(den,v)//S
        upper += hi+(slope*high(den,v)+S-1)//S
        left[obs] -= slope
        right[obs] -= slope
        for j,m in masses.items():
            num = slope*z[j]*m
            left[j] += num//den
            right[j] += (num+den-1)//den
    for j,v in enumerate(z):
        # Positive gradient can gain by decreasing the weight, and conversely.
        penalty = max(0,right[j]*high(v,128),-left[j]*high(32768,v))
        lower -= (penalty+S-1)//S
    check(lower<=upper,"Reversed tangent interval")
    return lower,(upper-lower+U-1)//U,fit


def best(pairs):
    top,bot = 0,1
    for a,m in pairs:
        if a*bot>top*m:
            top,bot = a,m
    check(0<top<=bot,"No compatible group")
    return low(bot,top),shifted(bot,top)


def finish(row):
    return max(0,row[0]//U), max(0,(row[1]//U-37000)*15//16-38000)


def solve(group):
    event,cell,match,total,end,ids = group
    n = len(event)
    check(1<=n<=800 and all(a.dtype.kind=="i" for a in group)
          and event.shape==end.shape==(n,) and (np.diff(end,prepend=0)>0).all()
          and cell.shape==match.shape==total.shape==ids.shape==(n,41)
          and (event[:-1]>=0).all() and event[-1]>=-1 and (ids>=-1).all()
          and (0<=cell).all() and (cell<162).all() and (0<=match).all()
          and (match<=total).all() and (total<=1<<25).all()
          and np.array_equal(total>0,ids>=0),"Invalid group ledger")
    free,status,tail = [0,0],[0,0],[0,0]
    rows,ideal,wire = [],[],[]
    for r,c,a,m,_,k in zip(*(v.tolist() for v in group),strict=True):
        active = [(v,i,b,d) for v,i,b,d in zip(k,c,a,m,strict=True) if d]
        check([v for v,_,_,_ in active]==sorted(set(k)-{-1}),"Duplicate or unsorted classes")
        count = best((b,d) for _,_,b,d in active)
        t = sum(m)
        unseen = (a[0],m[0]) if k[0]==0 else (0,0)
        present = best([unseen,(sum(a)-unseen[0],t-unseen[1])])
        for j in range(2):
            free[j] += count[j]
            status[j] += present[j]
        if r<0:
            tail = count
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
        b,d,w = solve(g)
        bounds.append(b)
        gaps.append(d)
        hashes.append(arrays_digest([*g,w]))
    return np.stack(bounds),np.stack(gaps),np.array(hashes,dtype="S64")
