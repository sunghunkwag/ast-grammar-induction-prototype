"""Private chronological count forecasts for regular and permuted channels."""
import numpy as np

from judge.cycle import codes


SPACINGS = tuple(range(2,34))
DEPTHS = (1,2,4)


def _channels(n,s,scrambled):
    if not scrambled:
        return np.arange(n)%s
    rng = np.random.Generator(np.random.PCG64(73000+s))
    return np.concatenate([rng.permutation(s) for _ in range(0,n,s)])[:n]


def _history(y,channel):
    """Read only preceding visits to the active channel, newest bit first."""
    order = np.argsort(channel,kind="stable")
    group = channel[order]
    context = np.zeros(len(y),dtype=np.int64)
    for d in range(1,5):
        # Equal endpoint identities imply d earlier visits within this group.
        same = group[d:]==group[:-d]
        context[order[d:][same]] |= y[order[:-d][same]] << (d-1)
    return context


def bank(y,scrambled=False):
    """Return Shared, Split and Phase wire paths, spacing then depth."""
    y = np.asarray(y)
    if (y.ndim!=1 or not 1<=len(y)<=1600 or y.dtype.kind not in "biuf"
            or not np.all((y==0)|(y==1))):
        raise ValueError("Expected 1 to 1600 binary observations")
    y = y.astype(np.int64,copy=False)
    n = len(y)
    phase = np.empty((n,len(SPACINGS)),dtype=np.int64)
    shared = np.empty((n,len(SPACINGS)*len(DEPTHS)),dtype=np.int64)
    split = np.empty_like(shared)
    for i,s in enumerate(SPACINGS):
        channel = _channels(n,s,scrambled)
        context = _history(y,channel)
        phase[:,i] = codes(channel,y)
        for j,d in enumerate(DEPTHS):
            k = i*len(DEPTHS)+j
            key = context & ((1<<d)-1)
            shared[:,k] = codes(key,y)
            split[:,k] = codes((channel<<d)|key,y)
    return shared,split,phase
