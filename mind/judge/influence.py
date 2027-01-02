"""External home-only pricing of signed error transfer. See influence/SCREEN.md."""
from math import exp, sqrt
from operator import index

import numpy as np

from interleave.mix import mixture
from judge.cycle import codes

_LAGS = (1, 2, 3, 4, 8, 16, 32, 64)
_DIM = 16 * 16
_SCALE = 4096
_RADIUS = 6


def _bits(y):
    y = np.asarray(y)
    if (y.ndim != 1 or not 1 <= y.size <= 1600 or y.dtype.kind not in "biuf"
            or not np.all((y == 0) | (y == 1))):
        raise ValueError("Expected a single fragment of 1 to 1600 raw bits")
    return y.astype(np.int64, copy=False)


def components(y):
    """Global, then (phase, phase crossed with preceding bit) in lag order."""
    y = _bits(y)
    n = len(y)
    tick = np.arange(n)
    table = np.empty((n, 129), dtype=np.int64)
    table[:, 0] = codes(np.zeros_like(y), y)
    past = np.pad(y, (64, 0))
    for lag in range(1, 65):
        phase = tick % lag
        history = past[64-lag:64-lag+n]
        table[:, 2*lag-1] = codes(phase, y)
        table[:, 2*lag] = codes(2*phase + history, y)
    return table


def features(y):
    """Start fresh. Row t is available before observing y[t]."""
    y = _bits(y)
    base = np.clip(mixture(y, components(y)), 1024, 64512)
    n = len(y)
    signed = np.pad(2*y-1, (65, 0))
    at = np.arange(n)[:, None] + 65 - _LAGS
    u = np.concatenate((signed[at], signed[at] * signed[at-1]), axis=1)
    short = np.zeros_like(u)
    short[1:] = (65536*y[:-1]-base[:-1])[:, None] * u[:-1]
    trace = np.zeros_like(u)
    for t in range(1, n):
        decay = np.rint(trace[t-1] * (31/32)).astype(np.int64)
        np.clip(decay + short[t], -262144, 262144, out=trace[t])

    def design(history):
        return (u[:, :, None] * history[:, None, :]).reshape(n, _DIM) / (1 << 22)

    return dict(y=y, u=u, base=base, trace=trace, D=design(trace), short=design(short))


def moments(f):
    """Negative gradient and Hessian of summed natural-log loss at zero."""
    d = f["D"]
    p = f["base"] / 65536
    return d.T @ (f["y"] - p), d.T @ ((p * (1-p))[:, None] * d)


def _project(w):
    squared = w @ w
    if squared > _RADIUS**2:
        w *= _RADIUS / sqrt(squared)


def fit(g, H, n):
    """Damped Newton step, checked before projection and Q12 truncation."""
    g, H = np.asarray(g, dtype=np.float64), np.asarray(H, dtype=np.float64)
    n = index(n)
    if n < 1 or g.shape != (_DIM,) or H.shape != (_DIM, _DIM):
        raise ValueError("Invalid count or sufficient statistic dimensions")
    a = H.copy()
    a.flat[::_DIM+1] += n / _SCALE
    w = np.linalg.solve(a, g)
    if not np.isfinite(w).all() or not np.allclose(a @ w, g, rtol=1e-10, atol=1e-10):
        raise ArithmeticError("Damped normal equation failed")
    _project(w)
    packed = np.trunc(_SCALE * w).astype(np.int16).reshape(16, 16)
    if np.sum(packed.astype(np.int64)**2) > (_RADIUS * _SCALE)**2:
        raise ArithmeticError("Encoded matrix exceeds radius")
    return packed


def _offset(f):
    return np.log(f["base"] / (65536-f["base"]))


def _wire(p):
    return np.clip(np.floor(65536*p + 0.5), 1, 65535).astype(np.int32)


def _predict(offset, design, weights):
    logits = offset[:, None] + design @ (weights.reshape(len(weights), _DIM).T / _SCALE)
    return _wire(1 / (1 + np.exp(-logits)))


def paths(f, weights):
    """Forecast many independent fits using the same private trace."""
    weights = np.asarray(weights)
    if weights.ndim != 3 or weights.shape[1:] != (16, 16) or weights.dtype != np.int16:
        raise ValueError("Expected k signed int16 matrices, each 16 by 16")
    return _predict(_offset(f), f["D"], weights)


def fixed(f):
    """Baseline, online projected gradient and smoothed nearest-neighbor replay."""
    offset = _offset(f)
    y, u, base = f["y"], f["u"], f["base"]
    w = np.zeros(_DIM)
    online = np.empty(len(y))
    retrieval = base.copy()
    for t, row in enumerate(f["D"]):
        prob = 1 / (1 + exp(-(offset[t] + w @ row)))
        online[t] = prob
        w += (0.5 / sqrt(1 + t/256) * (y[t]-prob)) * row
        _project(w)
        if t:
            start = max(0, t-64)
            delta = u[start:t] - u[t]
            distances = np.einsum("ij,ij->i", delta, delta)
            nearest = y[start:t][distances == distances.min()]
            denominator = 1 + nearest.size
            retrieval[t] = (65536*nearest.sum() + base[t] + denominator//2) // denominator
    return np.column_stack((base, _wire(online), retrieval.clip(1, 65535))).astype(np.int32)


def variants(foreign, seed):
    """Columns 129 to 134. All are interventions on the same packed matrix."""
    perm = np.random.Generator(np.random.PCG64(seed)).permutation(16)
    diagonal = np.diag(np.diag(foreign))
    return np.stack((foreign, foreign[np.ix_(perm, perm)], diagonal,
                     np.maximum(foreign, 0), foreign.T, foreign-diagonal))


def controls(f, foreign, local, seed, cache=None):
    """Registered columns 125 to 136, optionally reusing fixed(f) for this fragment."""
    base, online, retrieval = (fixed(f) if cache is None else cache).T
    matrices = np.concatenate((local[None], variants(foreign, seed)))
    fitted = paths(f, matrices)
    short = _predict(_offset(f), f["short"], foreign[None])
    # Erasing the trace sets the correction identically to zero.
    return np.column_stack((base, online, fitted[:, 0], retrieval,
                            fitted[:, 1:], base, short))
