"""External set-function opportunity calculation on causal private examples."""
from numbers import Integral

import numpy as np
from scipy.special import expit,logsumexp

from judge.novelty import _bits

MODES = ("standard","shuffle","ungated","blind","frozen","short","no_counts")
_WIDTHS = np.arange(2,18)
_POWERS = np.array([1,3,9,27])
# Each product is ternary. The bias is present even for an unavailable match.
_RELATIONS = np.column_stack((np.ones(81),np.arange(81)[:,None]//_POWERS%3-1))
_SCALE = 4096


def initial():
    """A deterministic, fresh start in E, W, v, g order."""
    signs = 2*np.random.default_rng(13271).integers(0,2,size=120)-1
    return signs/np.repeat([4.,8.,16.],[40,64,16])


def _theta(theta):
    a = np.asarray(theta,dtype=np.float64)
    if a.shape!=(120,) or not np.isfinite(a).all() or np.abs(a).max()>2.:
        raise ValueError("Expected 120 bounded finite coordinates")
    return a


def quantize(theta):
    return np.floor(_theta(theta)*_SCALE+.5).astype(np.int16)


def _bank(laws):
    a = np.asarray(laws)
    if (a.ndim!=2 or a.shape[1]!=120 or a.dtype!=np.int16 or not 1<=len(a)<=256
            or a.min() < -2*_SCALE or a.max()>2*_SCALE):
        raise ValueError("Expected a bounded bank of signed 16-bit set functions")
    return a


def average(rows):
    """Round once after summing signed integer coordinates. Ties go up."""
    a = _bank(rows)
    return ((2*a.sum(axis=0,dtype=np.int64)+len(a))//(2*len(a))).astype(np.int16)


def _examples(y,capacity,shuffle=False):
    """Rows index (time, width). Columns index earlier visits, newest first."""
    t = np.arange(len(y))[:,None]
    w = _WIDTHS
    j = t%w
    signed = np.append(2*y-1,0).astype(np.int8)
    x = np.stack([signed[np.maximum(t-w,-1)],signed[np.maximum(t-2*w,-1)],
                  signed[np.where(j>=1,t-1,-1)],signed[np.where(j>=2,t-2,-1)]],axis=-1)
    x = x.reshape(-1,4)
    # At time t, only the last capacity visits at this exact position exist.
    n = np.minimum(t//w,capacity).ravel()
    ages = np.arange(1,capacity+1)
    row = np.arange(len(x))
    stride = w[row%16]
    index = row[:,None]-16*stride[:,None]*ages
    valid = index>=0
    # Padding is masked out of both count tables and every retrieval weight.
    past = x[np.maximum(index,0)]
    labels = signed[np.maximum(index//16,-1)]
    if shuffle:
        # Right rotation in oldest-first order reads the next older label,
        # wrapping from the oldest retained row to the newest.
        labels = np.take_along_axis(labels,ages%np.maximum(n[:,None],1),axis=1)*valid
    return x,past,labels,valid


def _histogram(x,past,labels,valid,blind=False):
    """Sufficient statistics for both pooled vectors with exact integer counts."""
    index = 81*np.arange(len(x))[:,None]+40
    if not blind:
        index = index+(past*x[:,None,:])@_POWERS
    else:
        index = np.broadcast_to(index,valid.shape)
    def table(weights):
        return np.bincount(index.ravel(),weights.ravel(),minlength=81*len(x)).reshape(-1,81)
    total = table(valid)
    balance = table(labels*valid)
    n = valid.sum(axis=1)
    diff = (labels*valid).sum(axis=1)
    base = np.log((n+diff+1.)/(n-diff+1.))
    return total,balance,np.sqrt(np.maximum(n,1))[:,None],base


def _design(y,mode="standard"):
    return _histogram(*_examples(y,4 if mode=="short" else 32,mode=="shuffle"),mode=="blind")


def _forward(data,a,mode="standard"):
    total,balance,scale,base = data
    E,W = a[:40].reshape(5,8),a[40:104].reshape(8,8)
    v,g = a[104:112],a[112:]
    h = np.tanh(_RELATIONS@E)
    A = (total@h)/scale
    C = np.tanh((balance@h)/scale)
    G = np.tanh(A@W)
    logits = C@v+(C*G)@g
    if mode!="no_counts":
        logits += base
    if not np.isfinite(logits).all():
        raise ArithmeticError("Nonfinite set output")
    return logits,h,A,C,G


def _evaluate(data,y,a,additive=False,derivative=True):
    """Terminal weights belong exclusively to the historical training objective."""
    logits,h,A,C,G = _forward(data,a)
    terms = logits.reshape(len(y),16)
    losses = np.logaddexp(0.,(1-2*y[:,None])*terms).sum(axis=0)
    normalizer = logsumexp(-losses)
    loss = float((np.log(16.)-normalizer)/len(y))
    if not np.isfinite(loss):
        raise ArithmeticError("Nonfinite training loss")
    if not derivative:
        return loss,None
    posterior = np.exp(-losses-normalizer)
    residual = (expit(terms)-y[:,None])*posterior/len(y)
    D = residual.reshape(-1,1)
    total,balance,scale,_ = data
    W,v,g = a[40:104].reshape(8,8),a[104:112],a[112:]
    dG = D*C*g*(1.-G*G)
    dB = D*(v+G*g)*(1.-C*C)
    dW = A.T@dG
    dh = total.T@((dG@W.T)/scale)+balance.T@(dB/scale)
    dE = _RELATIONS.T@(dh*(1.-h*h))
    dv = C.T@D
    dg = np.zeros(8) if additive else ((C*G).T@D).ravel()
    grad = np.concatenate((dE.ravel(),dW.ravel(),dv.ravel(),dg))
    if not np.isfinite(grad).all():
        raise ArithmeticError("Nonfinite derivative")
    return loss,grad


def objective(y,theta,additive=False):
    y = _bits(y)
    a = _theta(theta).copy()
    if additive:
        a[112:] = 0.
    return _evaluate(_design(y),y,a,additive)


def _init(additive=False):
    a = initial()
    if additive:
        a[112:] = 0.
    return a,np.zeros(120),np.zeros(120),0


def _step(data,y,state,additive=False):
    a,first,second,i = state
    loss,grad = _evaluate(data,y,a,additive)
    i += 1
    first = .9*first+.1*grad
    second = .999*second+.001*grad*grad
    step = (first/(1.-.9**i))/(np.sqrt(second/(1.-.999**i))+1.e-8)
    if not np.isfinite(step).all():
        raise ArithmeticError("Nonfinite Adam update")
    return loss,(np.clip(a-.04*step,-2.,2.),first,second,i)


def fit(y,additive=False,steps=12):
    if not isinstance(steps,Integral) or not 0<=steps<=12:
        raise ValueError("Invalid Adam horizon")
    y = _bits(y)
    data = _design(y)
    state = _init(additive)
    losses = np.empty(steps+1)
    for i in range(steps):
        losses[i],state = _step(data,y,state,additive)
    losses[-1],_ = _evaluate(data,y,state[0],additive,False)
    return quantize(state[0]),losses


def _wire(p):
    return np.clip(np.floor(65536.*p+.5),512,65024).astype(np.int32)


def _forecast(data,laws,mode):
    # Only one model's intermediate activations are live at a time.
    theta = _bank(laws).astype(np.float64)/_SCALE
    if mode=="ungated":
        theta[:,112:] = 0.
    elif mode=="frozen":
        theta[:,:40] = initial()[:40]
    result = np.empty((len(data[0])//16,len(theta),16),dtype=np.int32)
    for j,a in enumerate(theta):
        logits = _forward(data,a,mode)[0]
        result[:,j] = _wire(expit(logits)).reshape(-1,16)
    return result


def members(y,laws,mode="standard",wake=None):
    """Forecast every tick before disclosure, with an optional bounded restart."""
    y = _bits(y)
    if not isinstance(mode,str) or mode not in MODES:
        raise ValueError("Unknown set intervention")
    q = _forecast(_design(y,mode),laws,mode)
    if wake is not None:
        if not isinstance(wake,Integral) or not 0<wake<len(y):
            raise ValueError("Invalid wake time")
        # 32 past examples span 32 words plus two for their own contexts.
        # Missing preceding bytes can be arbitrary, only phase is needed.
        start = max(0,wake-34*17)
        head = _forecast(_design(y[:wake],mode),laws,mode)
        resumed = _forecast(_design(np.r_[np.zeros(start,dtype=y.dtype),y[start:]],mode),laws,mode)
        if not np.array_equal(q,np.concatenate((head,resumed[wake:]))):
            raise ArithmeticError("Restarted set predictions differ")
    return q


def baselines(y):
    """Kernel, exact context and marginal-count alternatives on identical examples."""
    y = _bits(y)
    x,past,labels,valid = _examples(y,32)
    distance = np.count_nonzero(past!=x[:,None,:],axis=-1)
    def means(weight):
        n = weight.sum(axis=1)
        ones = (weight*(labels==1)).sum(axis=1)
        return _wire((ones+.5)/(n+1.)).reshape(-1,16)
    return np.stack((means(np.exp2(-2.*distance)*valid),
                     means((distance==0)&valid),means(valid)),axis=1)


def scratch(y):
    """Refit only on disclosed rows, then issue from that boundary until the next."""
    y = _bits(y)
    data = _design(y)
    schedule = np.empty((2,(len(y)-1)//256,120),dtype=np.int16)
    q = np.empty((len(y),2,16),dtype=np.int32)
    online = _init()
    for t in range(0,len(y),256):
        replay = _init()
        if t:
            prefix = tuple(rows[:16*t] for rows in data)
            for _ in range(12):
                _,replay = _step(prefix,y[:t],replay)
            _,online = _step(prefix,y[:t],online)
        laws = np.stack([quantize(state[0]) for state in (replay,online)])
        if t:
            schedule[:,t//256-1] = laws
        end = min(len(y),t+256)
        block = tuple(rows[16*t:16*end] for rows in data)
        q[t:end] = _forecast(block,laws,"standard")
    return q,schedule
