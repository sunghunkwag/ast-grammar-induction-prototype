"""Independent feature learning from causal design rows and readout adjoints.

A readout has one successor at the same position in the next word. The
historical pass keeps its trajectory and differentiates in reverse order.
During inference each width needs only one bank of private readouts.
"""
from numbers import Integral

import numpy as np
from scipy.special import expit


_WIDTHS = np.arange(2,18)
_COLUMNS = np.arange(16)
_MODES = ("standard","raw","displaced","no_prefix","no_past","linear",
          "no_update","permuted")
_BATCH = 16


def _bits(y):
    a = np.asarray(y)
    if (a.ndim!=1 or not 1<=len(a)<=1600 or a.dtype.kind not in "biuf"
            or not ((a==0)|(a==1)).all()):
        raise ValueError("Expected one through 1600 binary observations")
    return a.astype(np.float64,copy=False)


def _maps(maps):
    a = np.asarray(maps)
    if (a.ndim!=3 or a.shape[1:]!=(12,12) or not 1<=len(a)<=256
            or a.dtype!=np.int16 or a.min() < -8192 or a.max()>8192):
        raise ValueError("Expected signed 16-bit maps in the registered range")
    return a


def initial():
    return (np.random.default_rng(1729).integers(0,2,size=(12,12))-.5)/2


def _rows(y,mode="standard"):
    """Independent design calculation by shifting arrays of whole words."""
    if mode not in _MODES:
        raise ValueError("Unknown intervention")
    n = len(y)
    x = np.zeros((n,16,12))
    x[:,:,0] = 1.
    step = int(mode=="displaced")
    for i,w in enumerate(_WIDTHS):
        # Zero padding is in the signed representation. No prefix can
        # see the padded positions, including in the final incomplete word.
        words = np.pad(2*y-1,(0,(-n)%w)).reshape(-1,w)
        if mode!="no_past":
            centers = np.roll(words,-step,axis=1)
            prior = np.pad(centers,((4,0),(0,0)))
            for lag in range(1,5):
                x[:,i,lag] = prior[4-lag:4-lag+len(words)].ravel()[:n]
            for feature,shift in enumerate((-1,1,-2,2),5):
                x[:,i,feature] = np.roll(prior[3:-1],-shift,axis=1).ravel()[:n]
        if mode!="no_prefix":
            for lag in range(1,4):
                prefix = np.zeros_like(words)
                if lag<w:
                    prefix[:,lag:] = words[:,:-lag]
                x[:,i,8+lag] = prefix.ravel()[:n]
    if mode=="permuted":
        x[:,:,1:] = x[:,:,:0:-1].copy()
    return x


def _forward(y,f):
    """The state stored at t is the readout immediately before disclosure."""
    n = len(y)
    states = np.zeros((n+17,16,13))
    logits = np.empty((n,16))
    residual = np.empty_like(logits)
    for t,bit in enumerate(y):
        logits[t] = np.einsum("ij,ij->i",states[t],f[t])
        residual[t] = bit-expit(logits[t])
        states[t+_WIDTHS,_COLUMNS] = states[t]+f[t]*(residual[t,:,None]/8)
    return logits,residual,states[:n]


def _objective(y,x,M,warmup,detached):
    if (not isinstance(warmup,Integral) or not 0<=warmup<len(y)
            or M.shape!=(12,12) or not np.isfinite(M).all()):
        raise ValueError("Invalid feature matrix or warmup")
    raw = x.reshape(-1,12)
    h = np.tanh(raw @ M.T).reshape(x.shape)
    f = np.concatenate([np.ones((*x.shape[:2],1)),h],axis=2)
    logits,residual,states = _forward(y,f)
    loss = np.logaddexp(0.,logits*(1-2*y[:,None]))[warmup:].mean()
    # Derivative through the prediction alone, before the update path.
    error = -residual.copy()
    error[:warmup] = 0.
    if detached:
        df = states*error[:,:,None]
    else:
        # next_grad[t] is the gradient entering the readout prior to
        # prediction t. The update at t feeds prediction t+w at width w.
        next_grad = np.zeros((len(y)+17,16,13))
        df = np.empty_like(states)
        p = expit(logits)
        rate = p*(1-p)/8
        for t in range(len(y)-1,-1,-1):
            after = next_grad[t+_WIDTHS,_COLUMNS]
            dlogit = error[t]-rate[t]*np.einsum("ij,ij->i",after,f[t])
            next_grad[t] = after+dlogit[:,None]*f[t]
            df[t] = dlogit[:,None]*states[t]+(residual[t,:,None]/8)*after
    derivative = df[:,:,1:]*(1-h*h)
    gradient = (derivative.reshape(-1,12).T @ raw)/((len(y)-warmup)*16)
    if not np.isfinite(loss) or not np.isfinite(gradient).all():
        raise ArithmeticError("Nonfinite readout calculation")
    return float(loss),gradient


def objective(y,M,warmup=256,detached=False):
    """Return mean post-warmup log loss in nats and its map derivative."""
    y = _bits(y)
    return _objective(y,_rows(y),np.asarray(M,dtype=np.float64),warmup,detached)


def fit(y,detached=False,steps=8,warmup=256):
    """Every Adam evaluation restarts the entire bank of local readouts."""
    if not isinstance(steps,Integral) or not 1<=steps<=8:
        raise ValueError("Invalid Adam step count")
    y = _bits(y)
    x = _rows(y)
    M = initial()
    first = np.zeros_like(M)
    second = np.zeros_like(M)
    losses = np.empty(steps+1)
    for t in range(1,steps+1):
        losses[t-1],g = _objective(y,x,M,warmup,detached)
        first = .9*first+.1*g
        second = .999*second+.001*g*g
        corrected = first/(1-.9**t)
        scale = np.sqrt(second/(1-.999**t))+1e-8
        M = np.clip(M-.04*corrected/scale,-2.,2.)
    # The derivative is unused for the final, pre-quantization loss.
    losses[-1],_ = _objective(y,x,M,warmup,True)
    return np.floor(4096*M+.5).astype(np.int16),losses


def average(maps):
    a = _maps(maps)
    return ((2*a.sum(axis=0,dtype=np.int64)+len(a))//(2*len(a))).astype(np.int16)


def _emit(y,features,state,update):
    """Return one code for each tick, map and width. Mutate only local state."""
    f,first = features
    out = np.empty((len(y),f.shape[2],16),dtype=np.int32)
    starts = np.cumsum(_WIDTHS)-_WIDTHS
    for i,bit in enumerate(y):
        t = i+first
        slot = starts+t%_WIDTHS
        current = state[slot]
        p = expit(np.einsum("wmf,wmf->wm",current,f[t]))
        if not np.isfinite(p).all():
            raise ArithmeticError("Invalid prediction")
        out[i] = np.clip(np.floor(65536*p.T+0.5+0.00001),512,65024)
        if update:
            state[slot] = current+f[t]*((bit-p)[:,:,None]/8)
    return out


def members(y,maps,mode="standard",wake=None):
    """Predict unmixed codes from quantized maps with bounded working batches.

    If requested, copy every active private readout just before the wake tick.
    Both continuations must agree on the remaining forecasts and final state.
    """
    y = _bits(y)
    maps = _maps(maps)
    x = _rows(y,mode)
    if wake is not None and (not isinstance(wake,Integral) or not 0<=wake<=len(y)):
        raise ValueError("Invalid copy time")
    bank = np.empty((len(y),len(maps),16),dtype=np.int32)
    update = mode!="no_update"
    for first in range(0,len(maps),_BATCH):
        block = maps[first:first+_BATCH]
        b = len(block)
        f = np.ones((len(y),16,b,13))
        if mode=="raw":
            f[:,:,:,1:] = x[:,:,None,:]
        else:
            hidden = x.reshape(-1,12) @ (block.reshape(-1,12).T/4096.)
            if mode!="linear":
                np.tanh(hidden,out=hidden)
            f[:,:,:,1:] = hidden.reshape(len(y),16,b,12)
            del hidden
        state = np.zeros((152,b,13))
        result = bank[:,first:first+b]
        split = len(y) if wake is None else wake
        result[:split] = _emit(y[:split],(f,0),state,update)
        if wake is not None:
            copy = state.copy()
            result[split:] = _emit(y[split:],(f,split),state,update)
            repeated = _emit(y[split:],(f,split),copy,update)
            if not np.array_equal(repeated,result[split:]) or not np.array_equal(state,copy):
                raise ArithmeticError("Private state failed to resume exactly")
    return bank
