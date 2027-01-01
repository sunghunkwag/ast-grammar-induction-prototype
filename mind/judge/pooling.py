"""External pricing of context pairs, using only previously disclosed outcomes."""
from math import lgamma

import numpy as np


# The Beta(1/2,1/2) marginal of an ordered sequence has two half-integer
# rising factorials in the numerator and visits! in the denominator.
_HALF = np.array([lgamma(k+.5)-lgamma(.5) for k in range(1601)])
_FACT = np.array([lgamma(k+1) for k in range(1601)])


def _evidence(n, h):
    return _HALF[h] + _HALF[n-h] - _FACT[n]


def _cells(n, k, contrast):
    own = np.searchsorted([1, 4, 16], n, side="right")
    other = np.searchsorted([1, 4, 16], k, side="right")
    difference = np.searchsorted([.125, .25, .5], contrast, side="right")
    return (16*own + 4*other + difference).astype(np.int64)


def events(y):
    """Return cell IDs, five action probabilities and the Bayesian mixture.

    Axes are tick, partner lag (newest first), and strength for actions.
    The lag flip changes the lookup only. The active context receives the
    sole update at a tick, so the same counts serve every possible action.
    """
    y = np.asarray(y)
    if (y.ndim != 1 or not 1 <= len(y) <= 1600 or y.dtype.kind not in "biuf"
            or not np.all((y == 0) | (y == 1))):
        raise ValueError("Expected 1 to 1600 binary observations")
    y = y.astype(np.int64, copy=False)
    tick = np.arange(len(y))
    context = np.zeros_like(tick)
    for lag in range(1, 9):
        context[lag:] |= y[:-lag] << (lag-1)

    # An outcome at t first appears at t+1. Gather all nine possible
    # lookups from the same strict prefix regardless of the chosen lag.
    history = np.zeros((len(y)+1, 256, 2), dtype=np.int32)
    history[tick+1, context, 0] = 1
    history[tick+1, context, 1] = y
    np.cumsum(history, axis=0, out=history)
    partners = context[:, None] ^ (1 << np.arange(8))
    n, h = history[tick, context].T[:, :, None]
    k, j = np.moveaxis(history[tick[:, None], partners], -1, 0)
    p = (h+.5)/(n+1)
    r = (j+.5)/(k+1)
    m = (h+j+.5)/(n+k+1)
    cells = _cells(n, k, np.abs(p-r))
    action = p[..., None] + (m-p)[..., None] * (np.arange(5)/4)

    # Equal model odds at birth. Use evidence from both members of the
    # pair in either orientation, with no binomial multiplicity factors.
    log_shared = _evidence(n+k, h+j)
    log_separate = _evidence(n, h) + _evidence(k, j)
    weight = np.exp(-np.logaddexp(0., log_separate-log_shared))
    bayes = p + weight*(m-p)
    return cells, action, bayes


def wire(p):
    """Encode once, nearest with ties rounded upward and bounded endpoints."""
    p = np.asarray(p, dtype=np.float64)
    if not np.all((0 <= p) & (p <= 1)):
        raise ValueError("Expected probabilities")
    return np.clip(np.floor(65536*p + .5), 1, 65535).astype(np.int64)
