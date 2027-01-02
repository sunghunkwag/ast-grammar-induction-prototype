"""External opportunity judge for a recurrent, error-driven private optimizer."""
from numbers import Integral

import numpy as np
from scipy.special import expit,logsumexp

from judge import featurefit
from judge.novelty import _bits


_SCALE = 4096
_MODES = ("standard","scrambled","memoryless","no_momentum","no_surprise")


def _design(y):
    loc,x = featurefit._design(y,"standard")
    features = featurefit._features(x,featurefit.initial()[None],"standard")
    return loc,features[:,:,0]


def _finite(*values):
    if not all(np.isfinite(v).all() for v in values):
        raise ArithmeticError("Nonfinite optimizer calculation")


def _gain(a,d,b,g,m):
    v = a[0]+a[1]*d+a[2]*b+a[3]*(g*g)+a[4]*(g*m)+a[5]*(m*m)
    h = np.tanh(v)
    return h,np.exp(1.5*h)


def _training(y,kind):
    if not isinstance(kind,Integral) or not 0<=kind<=4:
        raise ValueError("Unknown objective")
    y = _bits(y)
    loc,f = _design(y)
    # Each readout is independent. Batch its k-th visit alongside all other
    # k-th visits, without ever exposing one state to another's observations.
    k = (np.arange(len(y))[:,None]//np.arange(2,18)).ravel()
    order = np.argsort(k,kind="stable")
    ends = np.cumsum(np.bincount(k))
    spans = [slice(i,j) for i,j in zip(np.r_[0,ends[:-1]],ends,strict=True)]
    return y,kind,order,spans,loc.ravel()[order],f.reshape(-1,13)[order]


def _evaluate(data,a,derivative=True):
    y,kind,order,spans,slots,f = data
    recurrent = kind not in (2,3)
    truncated = kind==4
    beta,rho = np.tanh(a[6]),expit(a[7])
    z = np.zeros((152,13))
    m,b = np.zeros_like(z),np.zeros((152,1))
    target = y[order//16,None]
    logits = np.empty_like(target,dtype=np.float64)
    G,M,H,R = (np.empty_like(f) for _ in range(4))
    B = np.empty_like(logits)
    for s in spans:
        i = slots[s]
        active = z[i]
        M[s],B[s] = m[i],b[i]
        logits[s,0] = np.einsum("ij,ij->i",active,f[s])
        e = target[s]-expit(logits[s])
        G[s] = e*f[s]
        d = 4*e*e-1
        H[s],R[s] = _gain(a,d,B[s],G[s],M[s])
        z[i] = active+.125*(G[s]*R[s]+beta*M[s])
        if recurrent:
            m[i] = rho*M[s]+(1-rho)*G[s]
            b[i] = (3*B[s]+d)*.25

    # First restore chronological order. No terminal weights enter prediction.
    terms = np.empty(len(order))
    terms[order] = np.logaddexp(0.,(1-2*target[:,0])*logits[:,0])
    losses = terms.reshape(-1,16).sum(axis=0)
    if kind in (1,3):
        loss = losses.mean()/len(y)
        weights = np.full(16,1./16)
    else:
        normalizer = logsumexp(-losses)
        loss = (np.log(16.)-normalizer)/len(y)
        weights = np.exp(-losses-normalizer)
    _finite(logits,z,m,b,loss,weights)
    if not derivative:
        return float(loss),None

    p = expit(logits)
    e = target-p
    local = -e*(weights[order%16,None]/len(y))
    # Adjoints of z, m and b at the next visit. Cache direct parameter
    # contributions, then sum them across all visits once the sweep ends.
    dz,dm,db = np.zeros_like(z),np.zeros_like(m),np.zeros_like(b)
    dz_next,dv = np.empty_like(f),np.empty_like(f)
    dm_next = np.zeros_like(f)
    slope = .1875*G*R*(1-H*H)
    for s in reversed(spans):
        i = slots[s]
        dz_next[s] = dz[i]
        dv[s] = dz_next[s]*slope[s]
        if truncated:
            # Only the direct loss of the next visit differentiates a write.
            dz[i] = local[s]*f[s]
            continue
        dvsum = dv[s].sum(axis=1,keepdims=True)
        dg = .125*dz_next[s]*R[s]+dv[s]*(2*a[3]*G[s]+a[4]*M[s])
        dd = a[1]*dvsum
        if recurrent:
            dm_next[s] = dm[i]
            db_next = db[i]
            dg += (1-rho)*dm_next[s]
            dd += .25*db_next
            dm[i] = rho*dm_next[s]+.125*beta*dz_next[s]+dv[s]*(a[4]*G[s]+2*a[5]*M[s])
            db[i] = .75*db_next+a[2]*dvsum
        de = (dg*f[s]).sum(axis=1,keepdims=True)+8*e[s]*dd
        delta = local[s]-de*p[s]*(1-p[s])
        dz[i] = dz_next[s]+delta*f[s]

    v = dv.sum(axis=1,keepdims=True)
    gradient = np.array([v.sum(),(v*(4*e*e-1)).sum(),(v*B).sum(),
                         (dv*G*G).sum(),(dv*G*M).sum(),(dv*M*M).sum(),
                         .125*(1-beta*beta)*(dz_next*M).sum(),
                         rho*(1-rho)*(dm_next*(M-G)).sum()])
    _finite(dz,dm,db,gradient)
    return float(loss),gradient


def objective(y,theta,kind=0):
    """Historical loss and derivative, or the one-update surrogate for kind 4."""
    a = np.asarray(theta,dtype=np.float64)
    if a.shape!=(8,) or not np.isfinite(a).all() or np.max(np.abs(a))>2.:
        raise ValueError("Expected eight bounded coefficients")
    return _evaluate(_training(y,kind),a)


def fit(y,kind=0,steps=4):
    """Reset state on each Adam pass, always return the final quantized policy."""
    if not isinstance(steps,Integral) or not 0<=steps<=4:
        raise ValueError("Invalid optimizer horizon")
    data = _training(y,kind)
    a,first,second = np.zeros((3,8))
    losses = np.empty(steps+1)
    for t in range(steps):
        losses[t],grad = _evaluate(data,a)
        first = .9*first+.1*grad
        second = .999*second+.001*grad*grad
        step = (first/(1.-.9**(t+1)))/(np.sqrt(second/(1.-.999**(t+1)))+1.e-8)
        a = np.clip(a-.1*step,-2.,2.)
        _finite(a,first,second)
    losses[-1],_ = _evaluate(data,a,False)
    return np.floor(_SCALE*a+.5).astype(np.int16),losses


def _policies(maps):
    a = np.asarray(maps)
    if (a.ndim!=2 or a.shape[1]!=8 or a.dtype!=np.int16 or not 1<=len(a)<=256
            or a.min() < -2*_SCALE or a.max()>2*_SCALE):
        raise ValueError("Expected a bank of bounded int16 optimizer policies")
    return a


def average(rows):
    a = _policies(rows)
    return ((2*a.sum(axis=0,dtype=np.int64)+len(a))//(2*len(a))).astype(np.int16)


def _advance(y,loc,f,a,mode,state):
    z,m,b = state
    beta = 0. if mode=="no_momentum" else np.tanh(a[6])
    rho = expit(a[7])
    codes = np.empty((len(y),16,z.shape[1]),dtype=np.float64)
    for t,(bit,i,x) in enumerate(zip(y,loc,f,strict=True)):
        active = z[i]
        p = expit(np.einsum("wmf,wf->wm",active,x))
        codes[t] = p
        e = (bit-p)[...,None]
        g,d = e*x[:,None],4*e*e-1
        previous,surprise = m[i],b[i]
        read = np.roll(previous,1,axis=-1) if mode=="scrambled" else previous
        _,gain = _gain(a,d,surprise,g,read)
        z[i] = active+.125*(g*gain+beta*read)
        if mode!="memoryless":
            m[i] = rho*previous+(1-rho)*g
            if mode!="no_surprise":
                b[i] = (3*surprise+d)*.25
    _finite(codes,z,m,b)
    wire = np.floor(65536.*codes+.5+.00001)
    return np.clip(wire,512,65024).transpose(0,2,1).astype(np.int32)


def members(y,maps,mode="standard",wake=None):
    """Private mixed-width members, optionally checking restoration at a bit boundary."""
    y = _bits(y)
    if mode not in _MODES:
        raise ValueError("Unknown state intervention")
    a = _policies(maps).T[:,:,None].astype(np.float64)/_SCALE
    state = tuple(np.zeros((152,a.shape[1],d)) for d in (13,13,1))
    loc,f = _design(y)
    if wake is None:
        return _advance(y,loc,f,a,mode,state)
    if not isinstance(wake,Integral) or not 0<wake<len(y):
        raise ValueError("Invalid wake boundary")
    past = y[:wake].copy()
    head = _advance(past,*_design(past),a,mode,state)
    saved = tuple(v.copy() for v in state)
    tail = _advance(y[wake:],loc[wake:],f[wake:],a,mode,state)
    # Only the active readouts, their private state, phase and five words
    # of previous observations are needed at this boundary.
    past[:max(0,wake-5*17)] = 0
    idx,features = _design(np.r_[past,y[wake:]])
    resumed = _advance(y[wake:],idx[wake:],features[wake:],a,mode,saved)
    if not np.array_equal(tail,resumed) or any(
            not np.array_equal(v,w) for v,w in zip(state,saved,strict=True)):
        raise ArithmeticError("Private optimizer state drift")
    return np.concatenate((head,tail))
