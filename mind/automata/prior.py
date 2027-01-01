"""Empirical program priors and an independent likelihood check for the judge."""
from math import fsum, isclose, log, log1p
from operator import index

import numpy as np


_LOG2 = log(2.)


def _scaled(logL):
    rows = np.asarray(logL,dtype=np.float64)
    if rows.ndim!=2 or rows.shape[1]==0 or not np.isfinite(rows).all():
        raise ValueError("Expected finite log likelihood rows with positive width")
    shift = rows.max(axis=1)
    # No sequence likelihood is exponentiated before removing its row maximum.
    return np.exp(rows-shift[:,None]),shift


def fit(logL,steps=16,mix=.001):
    """Fit a common prior over programs. Rows are keys with transitions."""
    steps,mix = index(steps),float(mix)
    if steps<0 or not 0<=mix<=1:
        raise ValueError("Invalid iteration count or uniform mass")
    L,_ = _scaled(logL)
    n,width = L.shape
    w = np.full(width,1./width)
    if not n:
        return w
    for _ in range(steps):
        marginal = L@w
        if not np.all(marginal>0):
            raise ValueError("Lost all posterior mass at a key")
        # The average responsibility factors into w times a weighted column
        # sum. Avoid materializing an n-by-width posterior each iteration.
        w = (1-mix)*(w*(L.T@(1./marginal))/n)+mix/width
        w /= w.sum()
    return w


def diagnostic(logL,w,first,y,p):
    """Return unrounded loss, tangent slack and favorable rounding in bits.

    logL must retain the absolute natural-log likelihood of each key's
    transitions. Initial neutral outcomes are accounted for separately.
    """
    L,shift = _scaled(logL)
    n,width = L.shape
    first = index(first)
    w,y,p = np.asarray(w,dtype=float),np.asarray(y),np.asarray(p,dtype=float)
    if (w.shape!=(width,) or not np.all(w>=0)
            or not isclose(fsum(w),1.,rel_tol=1e-12,abs_tol=1e-12)):
        raise ValueError("Expected a probability vector over programs")
    if (y.ndim!=1 or not np.all((y==0)|(y==1)) or p.shape!=y.shape
            or not np.all((p>=.125-1e-12)&(p<=.875+1e-12))
            or not n<=first<=y.size-n or (n==0 and first!=y.size)):
        raise ValueError("Invalid disclosures, first visits or prediction range")
    marginal = L@w
    if not np.all(marginal>0):
        raise ValueError("Unrepresentable likelihood under the supplied prior")
    loss = first-fsum(shift+np.log(marginal))/_LOG2
    direct = -fsum(np.log2(np.where(y,p,1-p)))
    if not isclose(loss,direct,abs_tol=1e-8,rel_tol=1e-10):
        raise ValueError("Sequential forecasts disagree with the joint likelihood")

    # On the simplex the current prior's gradient dot product is n. The
    # maximum over all priors is attained at a largest gradient coordinate.
    gradient = L.T@(1./marginal)
    slack = max(0.,float(gradient.max())-n)/_LOG2
    allowance = y.size*log1p(1/(131072*.125))/_LOG2
    return np.array([loss,slack,allowance],dtype=np.float64)


def permute(w,seed):
    """Retain the total probability at each noise level and the neutral atom."""
    if np.shape(w)!=(513,):
        raise ValueError("Expected a full prior")
    rng = np.random.Generator(np.random.PCG64(seed))
    return np.concatenate((rng.permutation(w[:256]),rng.permutation(w[256:512]),w[512:]))
