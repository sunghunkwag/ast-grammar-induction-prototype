"""Ideal group log-loss bounds for arbitrary fixed eight-rank copulas."""
from decimal import Decimal,ROUND_CEILING,ROUND_FLOOR,localcontext
from math import prod

import numpy as np
from scipy.optimize import linear_sum_assignment

from hiring.controls import check

Q = 1<<24
MICRO = 1_000_000
STEPS = 128


def factors(a,b,width):
    """p_t = <H_t, W>/D_t for a stochastic W. Last observation may be a prefix."""
    w = int(width)
    check(2<=w<=17 and a.shape==b.shape and a.ndim==2 and a.shape[1]==8
          and 1<=len(a)<=(1600+w-1)//w and a.dtype.kind in "iu" and b.dtype.kind in "iu",
          "Invalid group dimensions")
    capacity = (np.arange(len(a))+4)*(max(8,2**(w-2))//8)
    check((a<=256).all() and (a>=0).all() and (a.sum(axis=1)==256).all()
          and (b>=0).all() and (b<=capacity[:,None]).all() and (b.sum(axis=1)>0).all(),
          "Invalid rank interval")
    h = a.astype(np.int64)[:,:,None]*b.astype(np.int64)[:,None,:]
    d = capacity*256
    check(d.max()<1<<27,"Mass exceeds precision budget")
    return h,d


def witness(h):
    """Conditional gradient search supplies a feasible point, independent of the proof."""
    weights = np.full((8,8),1/8)
    rows = h.reshape(len(h),64).astype(float)
    for _ in range(STEPS):
        value = rows@weights.ravel()
        grad = (1/value)@rows
        i,j = linear_sum_assignment(-grad.reshape(8,8))
        target = np.zeros((8,8))
        target[i,j] = 1
        delta = rows@target.ravel()-value
        lo,hi = 0.,1.
        for _ in range(14):
            t = (lo+hi)/2
            if (delta/(value+t*delta)).sum()>0:
                lo = t
            else:
                hi = t
        weights += lo*(target-weights)
    # Strict interior gives positive mass to every completion despite quantization.
    point = np.floor(Q*(weights*(1-1/16384)+1/131072)).astype(np.int64)
    point[:7,7] = Q-point[:7,:7].sum(axis=1)
    point[7] = Q-point[:7].sum(axis=0)
    return point


def assignment(matrix):
    """Integer maximum-weight perfect matching by exact subset DP."""
    best = {0:0}
    for row in matrix.tolist():
        nxt = {}
        for mask,total in best.items():
            for i,v in enumerate(row):
                if not mask>>i&1:
                    key = mask|1<<i
                    nxt[key] = max(nxt.get(key,-1),total+int(v))
        best = nxt
    return best[(1<<len(matrix))-1]


def certify(h,d,point):
    """Compute an ideal loss floor, feasible upper loss and tangent gap in Q24 nats."""
    check(point.shape==(8,8) and point.dtype.kind in "iu" and
          (point>0).all() and (point<Q).all() and
          (point.sum(axis=0)==Q).all() and (point.sum(axis=1)==Q).all(),"Infeasible witness")
    x = h.reshape(len(h),64)@point.astype(np.int64).ravel()
    check((x>0).all() and (x<=d*Q).all() and (x<1<<51).all(),"Invalid witness likelihood")
    # Upward-rounded Q24 gradient of the log likelihood at point / Q.
    # Every product H*Q and every remainder is below 2^51. Use two
    # 12-bit shifts to preserve exact integer division in signed int64.
    den = x[:,None,None]
    first,rem = np.divmod((h*Q)<<12,den)
    second,last = np.divmod(rem<<12,den)
    gradient = ((first<<12)+second+(last>0)).sum(axis=0)
    # A nonnegative 8x8 doubly stochastic table is a mixture of permutations.
    # The inner product at the tangent point is exactly the group count.
    gap = assignment(gradient)-len(h)*Q
    check(gap>=0,"Negative duality gap")
    with localcontext() as ctx:
        ctx.prec = 48
        top = Decimal(prod(d.tolist())*Q**len(d)).ln()
        bot = Decimal(prod(x.tolist())).ln()
        log_two = Decimal(2).ln()
        ctx.rounding = ROUND_FLOOR
        low = top.next_minus()-bot.next_plus()-Decimal(gap)/Q
        lower = int((MICRO*max(Decimal(0),low)/log_two.next_plus()).to_integral_value())
        ctx.rounding = ROUND_CEILING
        high = top.next_plus()-bot.next_minus()
        upper = int((MICRO*high/log_two.next_minus()).to_integral_value())
    check(0<=lower<=upper,"Invalid likelihood bracket")
    return lower,upper,gap


def solve(a,b,width):
    h,d = factors(a,b,width)
    point = witness(h)
    return certify(h,d,point),point
