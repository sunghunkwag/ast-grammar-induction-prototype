"""Causal likelihoods and soft quartile transitions for groups of change bits."""
import numpy as np


LAYOUTS = ("adaptive","arrival","reverse","random")
_WIDTHS = range(2,34)


def _inputs(y,layout):
    y = np.asarray(y)
    if (y.ndim!=1 or not 1<=len(y)<=1600 or y.dtype.kind not in "biuf"
            or not np.all((y==0)|(y==1))):
        raise ValueError("Expected 1 to 1600 binary observations")
    if not isinstance(layout,str) or layout not in LAYOUTS:
        raise ValueError("Unknown position order")
    return y.astype(np.int32,copy=False)


def _before(x):
    """Column totals from earlier complete rows, with an empty first row."""
    out = np.empty_like(x)
    out[0] = 0
    np.cumsum(x[:-1],axis=0,out=out[1:])
    return out


def _order(change,layout):
    s = change.shape[1]
    if layout=="adaptive":
        # Stable ties keep arrival order. Invert the permutation to give a
        # one-based rank for each original position, frozen for the whole row.
        order = np.argsort(-_before(change),axis=1,kind="stable")
        return np.argsort(order,axis=1)+1
    ranks = np.arange(1,s+1)
    if layout=="reverse":
        ranks = ranks[::-1]
    elif layout=="random":
        ranks = np.random.Generator(np.random.PCG64(63000+s)).permutation(ranks)
    return np.broadcast_to(ranks,change.shape)


def _groups(y,s,layout):
    # A partial final row has no successor and never contributes a transition.
    # We still need the earlier rows' histogram to price its observed prefix.
    raw = np.pad(y,(0,(-len(y))%s)).reshape(-1,s)
    previous = np.zeros_like(raw)
    previous[1:] = raw[:-1]
    change = raw^previous
    rank = _order(change,layout)
    span = (rank*change).max(axis=1)
    history = _before(np.eye(s+1,dtype=np.int32)[span])
    mass = 2*history+1
    cumulative = 4*np.cumsum(mass,axis=1,dtype=np.int32)
    den = 2*np.arange(len(raw),dtype=np.int32)+s+1
    cuts = den[:,None,None]*np.arange(5,dtype=np.int32)
    # All boundaries are integers in units of 1/(4*den). Given quartile j,
    # the span mass is overlap/den. Given the span, divide by 4*mass instead.
    left = np.maximum((cumulative-4*mass)[:,:,None],cuts[:,:,:4])
    right = np.minimum(cumulative[:,:,None],cuts[:,:,1:])
    overlap = np.maximum(0,right-left)
    complete = len(y)//s
    rows = np.arange(complete)
    observed = (rows,span[:complete])
    membership = overlap[observed]/(4*mass[observed][:,None])
    products = membership[:-1,:,None]*membership[1:,None,:]
    sums = np.zeros((len(products)+1,4,4))
    np.cumsum(products,axis=0,out=sums[1:])
    return sums,membership,previous,change,rank,overlap,den


def train(y,layout):
    """Return per-width transition counts from complete groups only."""
    y = _inputs(y,layout)
    return np.stack([_groups(y,s,layout)[0][-1] for s in _WIDTHS])


def _likelihood(previous,change,rank,overlap,den):
    """Sum over possible spans after conditioning on earlier disclosures."""
    s = rank.shape[1]
    k = np.arange(s+1)
    free = rank[:,:,None]<k
    forced = rank[:,:,None]==k
    observed = np.where(free,.5,forced==change[:,:,None])
    prefix = np.empty_like(observed)
    prefix[:,0] = 1.
    np.cumprod(observed[:,:-1],axis=1,out=prefix[:,1:])
    raw_one = np.where(free,.5,forced!=previous[:,:,None])
    masses = overlap/den[:,None,None]
    # Keep the two joint probabilities separately. Subtracting one mixture
    # from the other after summation could erase a rare outcome.
    return np.stack(((prefix*(1-raw_one))@masses,(prefix*raw_one)@masses),axis=-1)


def bank(y,layout):
    """Return counts, previous quartile memberships, likelihoods and online masses.

    Counts use width minus two, source and destination quartile. Remaining
    arrays use tick, width minus two, and quartile. Likelihoods also index
    raw outcomes zero and one and include the current group's earlier prefix.
    """
    y = _inputs(y,layout)
    n = len(y)
    counts = np.empty((32,4,4))
    prior = np.empty((n,32,4))
    likelihood = np.empty((n,32,4,2))
    online = np.empty_like(prior)
    for i,s in enumerate(_WIDTHS):
        sums,u,previous,change,rank,overlap,den = _groups(y,s,layout)
        counts[i] = sums[-1]
        g = len(rank)
        before = np.zeros((g,4))
        before[1:] = u[:g-1]
        # Group r>=1 uses the first r-1 completed transitions and the
        # previous group's membership measured under its own earlier ranks.
        matrices = sums[:g-1]+.5
        matrices /= matrices.sum(axis=2,keepdims=True)
        weights = np.empty_like(before)
        weights[0] = .25
        weights[1:] = (before[1:,None,:]@matrices)[:,0]
        prior[:,i] = before.repeat(s,axis=0)[:n]
        online[:,i] = weights.repeat(s,axis=0)[:n]
        joint = _likelihood(previous,change,rank,overlap,den)
        likelihood[:,i] = joint.reshape(-1,4,2)[:n]
    return counts,prior,likelihood,online
