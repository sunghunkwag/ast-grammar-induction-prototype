"""Matched ablations of relative lag positions in private ranked contexts."""
import numpy as np

from judge.roles import BLOCK,_block,_strengths


def _candidates(residue):
    """One-based lags. None retains all positions."""
    return [lag for lag in range(1,65) if lag%8!=residue]


def bank(y):
    """Forecast all 64 masks for the full rank bank, then removals 0 through 7.

    The three returned arrays index forecasts by tick, cells by block and
    one-based lag identities by block and rank within each bank.
    """
    y = np.asarray(y)
    if (y.ndim!=1 or not 1<=len(y)<=1600 or y.dtype.kind not in "biuf"
            or not np.all((y==0)|(y==1))):
        raise ValueError("Expected 1 to 1600 binary observations")
    y = y.astype(np.int64,copy=False)
    n = len(y)
    x = np.zeros((n,64),dtype=np.int64)
    for lag in range(1,65):
        x[lag:,lag-1] = y[:-lag]
    steps = range(0,n,BLOCK)
    q = np.empty((9,n,64),dtype=np.int64)
    cells = np.empty((9,len(steps)),dtype=np.int64)
    lags = np.empty((9,len(steps),6),dtype=np.int64)
    choices = [_candidates(r) for r in (None,*range(8))]
    for b,start in enumerate(steps):
        # Dropping another lag cannot change the statistic of a retained lag.
        strength = _strengths(x[:start],y[:start])
        stop = min(start+BLOCK,n)
        for j,allowed in enumerate(choices):
            # The ordered input makes stable ties favor the smaller lag.
            top = sorted(allowed,key=lambda k: -strength[k-1])[:6]
            first,second = (strength[k-1] for k in top[:2])
            cells[j,b] = 4*sum(first>=v for v in (4,16,64))+2*(2*second>=first)+(start>=512)
            lags[j,b] = top
            q[j,start:stop] = _block(x,y,lags[j,b],start,stop)
    return q,cells,lags
