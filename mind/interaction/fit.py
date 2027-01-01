"""Judge-only bounded convex fits. All losses and penalties are in bits."""
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

LN2 = np.log(2.)
I, J = np.where(~np.eye(16, dtype=bool))


def features(p, x, kind):
    e = 2. * p - 1.
    h = np.sum(x * x, axis=2)
    columns = [np.ones(len(p)), e, h, e*h]
    if kind != "additive":
        if kind == "delayed":
            old = np.zeros_like(h)
            old[64:] = h[:-64]
            h = old
        elif kind != "pair":
            raise ValueError(kind)
        columns.append(e[:, I] * h[:, J])
    return np.ascontiguousarray(np.column_stack(columns), dtype=np.float64)


def loss_grad(w, X, offset, y, penalty):
    z = offset + X @ w
    value = np.logaddexp(0., (1. - 2.*y)*z).sum() / LN2 + .5 * penalty * (w @ w)
    grad = X.T @ (expit(z) - y) / LN2 + penalty*w
    return float(value), grad


def lower_bound(value, grad, w):
    return max(0., float(value - w @ grad - 4.*np.abs(grad).sum()))


def fit(X, offset, y, penalty=0., initial=None, maxiter=500):
    if penalty < 0:
        raise ValueError("Penalty must be nonnegative")
    start = np.zeros(X.shape[1]) if initial is None else initial
    solution = minimize(loss_grad, start, args=(X, offset, y, penalty),
                        method="L-BFGS-B", jac=True, bounds=[(-4., 4.)]*len(start),
                        options=dict(maxiter=maxiter, ftol=1e-13, gtol=1e-8,
                                     maxfun=3*maxiter+100, maxcor=10))
    w = solution.x
    value, grad = loss_grad(w, X, offset, y, penalty)
    if not (np.isfinite(value) and np.all(np.isfinite(grad)) and np.max(abs(w)) <= 4.):
        raise ArithmeticError("Unusable fitted readout")
    return dict(w=w, value=value, lower=lower_bound(value, grad, w),
                calls=solution.nfev+1, iterations=solution.nit, converged=bool(solution.success))
