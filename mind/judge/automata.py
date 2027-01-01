"""External pre-disclosure pricing of recurring-key transition programs."""
from dataclasses import dataclass

import numpy as np


REDUCED = np.array([0, 255, 256, 511, 512])
REDUCED.flags.writeable = False
# Row i is the index formed from the three most recent completed changes.
_PROPOSE = (np.arange(256)[None, :] >> np.arange(8)[:, None]) & 1
_CHANGE = np.column_stack((.125 + .75*_PROPOSE, .25 + .5*_PROPOSE, np.full(8,.5)))
_LOG = np.log(np.stack((1-_CHANGE,_CHANGE)))


@dataclass(frozen=True)
class Record:
    y: np.ndarray
    logL: np.ndarray
    first: int
    beta: np.ndarray
    change_beta: np.ndarray
    _previous: np.ndarray
    _index: np.ndarray
    _before: np.ndarray


def data(y, d):
    """Build the earlier likelihood at each tick and the terminal training rows.

    Only keys with a completed transition supply a terminal row, ordered by key.
    Both terminal and per-tick likelihoods are unnormalized natural logarithms.
    """
    y = np.asarray(y)
    if (y.ndim != 1 or not 1 <= len(y) <= 1600 or y.dtype.kind not in "biuf"
            or not np.all((y == 0) | (y == 1))):
        raise ValueError("Expected 1 to 1600 binary observations")
    if not isinstance(d,(int,np.integer)) or d not in (2,5,8):
        raise ValueError("Expected depth 2, 5 or 8")
    y = y.astype(np.int64,copy=True)
    size = 1 << int(d)
    visits,ones,changes = [0]*size,[0]*size,[0]*size
    latest,history = [-1]*size,[0]*size
    logs = np.zeros((size,513))
    before = np.empty((len(y),513))
    index = np.empty(len(y),dtype=np.int64)
    previous = np.empty_like(index)
    beta,change_beta = np.empty(len(y)),np.full(len(y),.5)
    key = first = 0
    for t in range(len(y)):
        n,last,i = visits[key],latest[key],history[key]
        beta[t] = (ones[key]+.5)/(n+1)
        if n:
            freq = (changes[key]+.5)/n
            change_beta[t] = 1-freq if last else freq
        else:
            first += 1
        previous[t],index[t] = last,i
        before[t] = logs[key]

        # First use of the current bit. First observations have no transition.
        bit = int(y[t])
        if n:
            change = bit ^ last
            logs[key] += _LOG[change,i]
            history[key] = ((i<<1) | change) & 7
            changes[key] += change
        latest[key] = bit
        ones[key] += bit
        visits[key] += 1
        key = ((key<<1) | bit) & (size-1)
    return Record(y,logs[np.asarray(visits)>=2],first,beta,change_beta,previous,index,before)


def predict(R,W,update=True):
    """Unrounded P(one) for each tick and prior. Never use terminal training rows."""
    w = np.asarray(W,dtype=np.float64)
    if (w.ndim!=2 or not len(w) or w.shape[1] not in (5,513)
            or not np.all(np.isfinite(w)&(w>=0)) or np.any(w.max(axis=1)==0)):
        raise ValueError("Expected nonnegative, nonempty prior rows of width 513 or 5")
    restricted = w.shape[1]==5
    prob = _CHANGE[:,REDUCED] if restricted else _CHANGE
    # Scaling rows leaves the ratio unchanged and also permits unnormalized priors.
    w = w/w.max(axis=1,keepdims=True)
    if update:
        past = R._before[:,REDUCED] if restricted else R._before
        likelihood = np.exp(past-past.max(axis=1,keepdims=True))
        denominator = likelihood @ w.T
        chance = (likelihood*prob[R._index]) @ w.T
        # A sparse prior may exclude every program with a representable
        # likelihood. Recenter on its own support in those entries only.
        thin = denominator < 1e-200
        if np.any(thin):
            for j in np.flatnonzero(thin.any(axis=0)):
                rows = np.flatnonzero(thin[:,j])
                active = np.flatnonzero(w[j])
                z = past[np.ix_(rows,active)] + np.log(w[j,active])
                relative = np.exp(z-z.max(axis=1,keepdims=True))
                chance[rows,j] = (relative*prob[np.ix_(R._index[rows],active)]).sum(axis=1)
                denominator[rows,j] = relative.sum(axis=1)
        chance /= denominator
    else:
        chance = ((prob @ w.T)/w.sum(axis=1))[R._index]
    # Program probabilities and any convex combination lie in [1/8,7/8].
    np.clip(chance,.125,.875,out=chance)
    previous = R._previous[:,None]
    return np.where(previous<0,.5,np.where(previous==1,1-chance,chance))
