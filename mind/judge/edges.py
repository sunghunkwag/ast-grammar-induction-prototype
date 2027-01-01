"""Private change predictors for directed edges between recurring positions."""
import numpy as np

from judge.cycle import LOSS


# Only edge ranking uses this coarser grid. Policy prices retain the wire loss.
_RANK = np.zeros(65536,dtype=np.int32)
_RANK[1:] = np.floor(1024*LOSS[1:]+.5)
_RANK.flags.writeable = False
_WIDTHS = range(2,34)


def _earlier(x,s):
    """Sum along successive visits of a position, excluding the present visit."""
    words = x.reshape((-1,s,*x.shape[1:]))
    out = np.empty_like(words,dtype=np.int32)
    out[0] = 0
    np.cumsum(words[:-1],axis=0,dtype=np.int32,out=out[1:])
    return out.reshape(x.shape)


def _wire(ones,count,previous):
    # Round after undoing the transform. A position has at most 799 earlier
    # visits, so even the numerator times 32768 fits comfortably in int32.
    raw = np.where(previous,count-ones,ones)
    den = count+1
    return np.clip(((2*raw+1)*32768+den//2)//den,1,65535)


def _choices(marginal,q,a,b,near):
    row = np.arange(len(a))
    top = q[row,a]
    return np.column_stack((marginal,top,q[row,b],q[row,near],(marginal+top+1)//2))


def _width(y,s):
    # Trailing padding fills a rectangular array. All counts and scores
    # are exclusive prefix sums and all returned rows precede the padding.
    n = len(y)
    y = np.pad(y,(0,(-n)%s))
    t = np.arange(len(y),dtype=np.int32)
    limit = s+t%s
    prev = np.zeros_like(y)
    prev[s:] = y[:-s]
    change = y^prev
    length = 2*s-1
    padded = np.pad(change[:-1],(length,0))
    parent = np.lib.stride_tricks.sliding_window_view(padded,length)[:,::-1]

    visits = t//s
    total = _earlier(change,s)
    marginal = _wire(total,visits,prev)
    parent_ones = _earlier(parent,s)
    both = _earlier(parent*change[:,None],s)
    count = np.where(parent,parent_ones,visits[:,None]-parent_ones)
    ones = np.where(parent,both,total[:,None]-both)
    q = _wire(ones,count,prev[:,None])

    # A 1,600-tick fragment has at most 800 visits at a node. Its summed
    # advantage has magnitude at most 800 * 16 * 1024, well above the sentinel.
    base = _RANK[np.where(y,marginal,65536-marginal)]
    paid = _RANK[np.where(y[:,None],q,65536-q)]
    gain = _earlier(base[:,None]-paid,s)
    invalid = -(1<<30)
    gain[np.arange(length)>=limit[:,None]] = invalid
    a = gain.argmax(axis=1)
    lead = gain[t,a]
    gain[t,a] = invalid
    b = gain.argmax(axis=1)
    hits = count[t,a]
    support = (hits>=4).astype(np.int32)+(hits>=16)
    different = np.abs(q[t,a]-marginal)>=8192
    tier = np.searchsorted([0,2048,8192],lead,side="right")
    cells = (((a==0)*3+support)*2+different)*4+tier

    actions = _choices(marginal,q,a,b,0)
    rng = np.random.Generator(np.random.PCG64(89000+s))
    shift = rng.integers(1,limit)
    shuffled = _choices(marginal,q,(a+shift)%limit,(b+shift)%limit,shift)
    positive = np.where(lead>0,q[t,a],marginal)
    lags = np.column_stack((a+1,b+1))
    return cells[:n],actions[:n],shuffled[:n],q[:n,s-1],positive[:n],lags[:n]


def bank(y):
    """Return cells, actions, rotated actions, matching and positive controls, lags.

    The first two axes are tick and width minus two. Actions are marginal,
    leader, runner-up, nearest, and leader blended with the marginal. Lags
    are one-based identities of the leader and runner-up before disclosure.
    """
    y = np.asarray(y)
    if (y.ndim!=1 or not 1<=len(y)<=1600 or y.dtype.kind not in "biuf"
            or not np.all((y==0)|(y==1))):
        raise ValueError("Expected 1 to 1600 binary observations")
    y = y.astype(np.int32,copy=False)
    out = tuple(np.empty((len(y),len(_WIDTHS),*tail),dtype=np.int32)
                for tail in ((),(5,),(5,),(),(),(2,)))
    for i,s in enumerate(_WIDTHS):
        for dst,src in zip(out,_width(y,s),strict=True):
            dst[:,i] = src
    return out
