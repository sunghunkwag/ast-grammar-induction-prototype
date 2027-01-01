"""Chronological forecasts from private overlapping binary causes."""
from operator import index

import numpy as np


STAGES = (8,16,32,64)
WIDTHS = range(2,34)


def _inputs(y):
    y = np.asarray(y)
    if (y.ndim!=1 or not 1<=len(y)<=1600 or y.dtype.kind not in "biuf"
            or not np.all((y==0)|(y==1))):
        raise ValueError("Expected 1 to 1600 binary observations")
    return y.astype(np.int32,copy=False)


def _proposal(residuals):
    """Infer a second pattern from past one-cause errors at a birth opportunity."""
    n,s = residuals.shape
    gram = residuals.T@residuals
    i,j = np.triu_indices(s,1)
    diagonal = gram.diagonal()+.25
    score = gram[i,j]/np.sqrt(diagonal[i]*diagonal[j])
    winner = score.argmax()
    a,b = i[winner],j[winner]
    high = gram[a]+gram[b]>0
    high[[a,b]] = True
    value = np.sqrt(n)*score[winner]
    return int(value>=1)+int(value>=2),np.where(high,.75,.0625)


def _total(x):
    # Keep a symmetric order when interchanging the two latent labels.
    return (x[0]+x[3])+(x[1]+x[2])


def _inference(change,previous,p,activation,exclusive):
    """Group prefix scores and final responsibilities, with parameters held fixed."""
    background,first,second = 1-p
    q = 1-np.stack((background,background*first,background*second,background*(first*second)))
    u,v = activation
    prior = np.stack(((1-u)*(1-v),u*(1-v),(1-u)*v,u*v))
    prior[3,exclusive] = 0.
    # mass[:,:,j] includes the first j outcomes, never the current observation.
    # Condition on exact model probabilities before wire rounding.
    mass = np.empty((*q.shape[:2],len(change)+1))
    mass[:,:,0] = prior
    mass[:,:,1:] = np.where(change,q,1-q)
    np.cumprod(mass,axis=2,out=mass)
    before = mass[:,:,:-1]
    predicted = _total(before*q)/_total(before)
    raw = np.where(previous,1-predicted,predicted)
    wire = np.clip(np.floor(raw*65536+.5),1,65535).astype(np.int32)
    after = mass[:,:,-1]
    return wire,q,after/_total(after)


def _update(change,p,q,posterior,hard):
    """Simultaneous posterior expected successes and trials for one complete group."""
    if len(hard):
        posterior = posterior.copy()
        winner = posterior[:,hard].argmax(axis=0)
        posterior[:,hard] = 0.
        posterior[winner,hard] = 1.
    activity = np.stack((np.ones(q.shape[1]),posterior[1]+posterior[3],posterior[2]+posterior[3]))
    weighted = posterior[:,:,None]/q
    successes = np.stack((_total(weighted),weighted[1]+weighted[3],weighted[2]+weighted[3]))
    return successes*p*change,activity


def _width(y,s,training):
    # The only partial row is last. Neither statistics nor residuals update there.
    n = len(y)
    raw = np.pad(y,(0,(-n)%s)).reshape(-1,s)
    previous = np.zeros_like(raw)
    previous[1:] = raw[:-1]
    changes = raw^previous
    m = 5 if training else 18
    out = np.empty((n,m if training else 19),dtype=np.int32)
    bins = np.full(4,3,dtype=np.int8)
    stats = np.zeros((4,3),dtype=np.int32)
    success = np.zeros((3,m,s))
    success[0] = .25
    success[1] = 1.5
    trials = np.full((3,m),2.)
    active = np.zeros((2,m))
    active[0] = .5
    exposure = np.full((2,m),2.)
    residuals = np.empty((64,s))
    exclusive = np.zeros(m,dtype=bool)
    hard = np.empty(0,dtype=int)
    if not training:
        # Path 17 here is immediate birth, emitted in column 18. Column 17
        # uses the independent count, rounded after undoing the XOR.
        success[2,17] = .125
        success[2,17,::2] = 1.5
        active[1,17] = .5
        permutation = np.random.default_rng(79000+s).permutation(s)
        fixed = np.zeros((4,s))
        counts = np.empty_like(changes)
        counts[0] = 0
        np.cumsum(changes[:-1],axis=0,out=counts[1:])
        visits = np.arange(len(raw))[:,None]
        ones = np.where(previous,visits-counts,counts)
        out[:,17] = (((2*ones+1)*32768+(visits+1)//2)//(visits+1)).ravel()[:n]

    for g,start in enumerate(range(0,n,s)):
        if g in STAGES:
            stage = STAGES.index(g)
            bins[stage],pattern = _proposal(residuals[:g])
            first = success[1,0]/trials[1,0]
            high = pattern>=.5
            stats[stage] = (high.sum(),(high&(first>=.5)).sum(),np.array_equal(first,pattern))
            # Unborn branches match path zero. Copy the pre-birth state
            # explicitly so that controls cannot start learning differently.
            rows = np.arange(1+stage,5 if training else 17,4)
            success[:,rows] = success[:,0:1]
            trials[:,rows] = trials[:,0:1]
            active[:,rows] = active[:,0:1]
            exposure[:,rows] = exposure[:,0:1]
            success[2,rows] = 2*pattern
            trials[2,rows] = 2
            active[1,rows] = .5
            exposure[1,rows] = 2
            if not training:
                fixed[stage] = pattern[permutation]
                success[2,rows[1]] = 2*fixed[stage]
                exclusive[rows[2:]] = True
                hard = np.arange(13,14+stage)

        size = min(s,n-start)
        change = changes[g,:size]
        p = success[:,:,:size]/trials[:,:,None]
        if not training:
            # Continue to compute and record statistics for this control,
            # but keep its second membership fixed at the permuted pattern.
            p[2,5:9] = fixed[:,:size]
        wire,q,post = _inference(change,previous[g,:size],p,active/exposure,exclusive)
        out[start:start+size,:min(m,17)] = wire[:17].T
        if not training:
            out[start:start+size,18] = wire[17]
        if size<s:
            break
        if g<64:
            residuals[g] = change-_total(q[:,0]*post[:,0,None])
        delta,activity = _update(change,p,q,post,hard)
        success += delta
        trials += activity
        active += activity[1:]
        exposure += 1
    return out,bins,stats


def width(y,s,training=False):
    """One width, with the same paths and birth summaries as bank()."""
    s = index(s)
    if s not in WIDTHS:
        raise ValueError("Expected width 2 through 33")
    return _width(_inputs(y),s,training)


def bank(y,training=False):
    """Return wire codes, bins and birth statistics in ascending width order.

    Column 0 never adds a cause. Columns 1..4 add a learned pattern, 5..8
    freeze a shuffled pattern, 9..12 use exclusive inference, and 13..16
    also use hard updates. Column 17 has no cause and 18 adds one immediately.
    Training computes only 0..4. Bin 3 means unavailable. Statistics give
    pattern size, overlap at probability 1/2, and exact equality at birth.
    """
    y = _inputs(y)
    codes = np.empty((len(y),32,5 if training else 19),dtype=np.int32)
    bins = np.empty((32,4),dtype=np.int8)
    stats = np.empty((32,4,3),dtype=np.int32)
    for i,s in enumerate(WIDTHS):
        codes[:,i],bins[i],stats[i] = _width(y,s,training)
    return codes,bins,stats
