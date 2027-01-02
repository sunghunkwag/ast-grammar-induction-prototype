"""Loss certificates for every fixed context-dependent mixture of private votes."""
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR, localcontext
from math import prod

import numpy as np

from hiring.controls import check

Q = 1 << 26
GRID = 65536
SCALE = 10**15
MICRO = 10**6


def witness(rows):
    """Fit a simplex by pairwise conditional gradients. Optimality is never assumed."""
    p = np.full(5,.2)
    if len(rows):
        for _ in range(100):
            likelihood = rows @ p
            gradient = (1/likelihood) @ rows
            add = int(gradient.argmax())
            remove = int(np.where(p>0,gradient,np.inf).argmin())
            if gradient[add]-len(rows) < 1e-8 or add==remove:
                break
            diff = rows[:,add]-rows[:,remove]
            at_end = rows@np.where(np.arange(5)==remove,0.,p)+p[remove]*rows[:,add]
            if (at_end>0).all() and (diff/at_end).sum()>=0:
                amount = p[remove]
            else:
                lo,hi = 0.,p[remove]
                for _ in range(22):
                    mid = (lo+hi)/2
                    if (diff/(likelihood+mid*diff)).sum() > 0:
                        lo = mid
                    else:
                        hi = mid
                amount = lo
            p[remove] -= amount
            p[add] += amount
    # An interior point guarantees finite logarithms even on a singleton proposal.
    ticks = np.floor((Q-5)*p).astype(np.int64)+1
    ticks[p.argmax()] += Q-ticks.sum()
    check(ticks.sum()==Q and (ticks>0).all(),"Invalid witness")
    return ticks


def bracket(num,den,gap):
    """Downward microbit floor and upward microbit witness loss from exact ratios."""
    check(min(num,den)>0 and 0<=gap<10**30,"Invalid likelihood or tangent correction")
    with localcontext() as ctx:
        ctx.prec = 48
        top,bot,two = Decimal(den).ln(),Decimal(num).ln(),Decimal(2).ln()
        correction = Decimal(gap)/SCALE
        ctx.rounding = ROUND_FLOOR
        nats = max(Decimal(0),top.next_minus()-bot.next_plus()-correction)
        low = int((nats*MICRO/two.next_plus()).to_integral_value())
        ctx.rounding = ROUND_CEILING
        high = max(Decimal(0),top.next_plus()-bot.next_minus())
        upper = int((high*MICRO/two.next_minus()).to_integral_value())
    check(0<=low<=upper,"Inconsistent likelihood interval")
    return low,upper


def tangent(rows,point):
    """Exact integer gradient ceilings. rows is a list of integer coefficients."""
    p = list(map(int,point))
    check(sum(p)==Q and min(p)>0 and len(p)==5,"Infeasible weights")
    gradient = [0]*5
    nums = []
    for row in rows:
        x = sum(b*t for b,t in zip(row,p,strict=True))
        check(x>0,"Zero likelihood")
        nums.append(x)
        for j,b in enumerate(row):
            gradient[j] += (b*Q*SCALE+x-1)//x
    gap = max(gradient)-len(rows)*SCALE
    check(gap>=0,"Negative gap")
    return nums,gap


def wire(shifted):
    return max(0,(shifted-37000)*15//16-38000)


def solve(match,total,context):
    """Given integer proposal masses, bound both fixed laws and unrestricted choices."""
    check(match.shape==total.shape==(len(context),5) and context.shape==(len(match),)
          and 1<=len(match)<=800 and all(v.dtype.kind in "iu" for v in (match,total,context))
          and (match>=0).all() and (total>0).all() and (total<=2**22).all()
          and (match<=total).all() and (match[:,0]>0).all()
          and (context>=0).all() and (context<16).all(),"Invalid proposal ledger")
    den = 1
    free = [1,1]
    cells = [[] for _ in range(16)]
    for a,b,c in zip(match.tolist(),total.tolist(),context.tolist(),strict=True):
        base = prod(b)
        row = [m*(base//n) for m,n in zip(a,b,strict=True)]
        den *= base
        free[0] *= max(row)
        free[1] *= max(row)*GRID+base
        cells[c].append((row,base))
    n = len(match)
    baseline = bracket(free[0],den,0)[0]
    rounded = wire(bracket(free[1],den*GRID**n,0)[0])
    fixed = []
    points = []
    for shifted in (False,True):
        nums,weights = [],[]
        gap = 0
        for cell in cells:
            rows = [([v*GRID+d for v in row] if shifted else row) for row,d in cell]
            real = np.array([[v/d for v in row] for row,(_,d) in zip(rows,cell,strict=True)])
            p = witness(real)
            factors,g = tangent(rows,p)
            gap += g
            nums.extend(factors)
            weights.append(p)
        fixed.append(bracket(prod(nums),den*(Q*(GRID if shifted else 1))**n,gap))
        points.append(weights)
    lo,feasible = fixed[0]
    return (np.array([[baseline,rounded],[lo,wire(fixed[1][0])]],dtype=np.int64),
            feasible,np.array(points,dtype=np.int64))


def floors(groups):
    from innovation.screen import arrays_digest
    check(len(groups)==16,"Wrong width bank")
    values = []
    for w,(events,match,total,context,peers) in enumerate(groups,2):
        check(len(events)==len(match)==len(peers)==(1599+w)//w and np.all((events[:1600//w]>=0)&(events[:1600//w]<3)) and
              (1600%w==0 or events[-1]==-1),"Lost partial group")
        costs,upper,points = solve(match,total,context)
        values.append((costs,upper,arrays_digest([match,total,context,points])))
    return (np.stack([a for a,_,_ in values]),np.array([b for _,b,_ in values],dtype=np.int64),
            np.array([c for _,_,c in values],dtype="S64"))
