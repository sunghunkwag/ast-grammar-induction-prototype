"""Learn a nonlinear representation by differentiating private readout updates."""
import numpy as np
from scipy.special import expit

from judge.novelty import _bits

_WIDTHS = np.arange(2,18)
_BASE = _WIDTHS*(_WIDTHS-1)//2-1
_MODES = ("standard","raw","displaced","no_prefix","no_past","linear",
          "no_update","permuted")
_SCALE = 4096


def initial():
    """All segments, including scratch replay, start from this same map."""
    return .5*np.random.default_rng(1729).integers(0,2,size=(12,12))-.25


def _design(y,mode):
    """Build the causal stencil. An index of -1 reads the missing-value zero."""
    t = np.arange(len(y))[:,None]
    j = t%_WIDTHS
    signed = np.r_[2.*y-1.,0.]
    center = j+int(mode=="displaced")
    x = np.ones((len(y),16,12),dtype=np.float64)
    for i,(age,offset) in enumerate(((1,0),(2,0),(3,0),(4,0),
                                      (1,-1),(1,1),(1,-2),(1,2)),1):
        ref = t-j-age*_WIDTHS+(center+offset)%_WIDTHS
        x[...,i] = signed[np.where(ref>=0,ref,-1)]
    for lag in range(1,4):
        x[...,8+lag] = signed[np.where(j>=lag,t-lag,-1)]
    if mode=="no_prefix":
        x[...,9:] = 0
    elif mode=="no_past":
        x[...,1:9] = 0
    elif mode=="permuted":
        x[...,1:] = x[...,1:][...,::-1].copy()
    return _BASE+j,x


def _features(x,maps,mode):
    """Dense activation block [tick, width, map, feature] including the bias."""
    shape = (*x.shape[:2],len(maps),13)
    f = np.ones(shape,dtype=np.float64)
    if mode=="raw":
        f[...,1:] = x[:,:,None,:]
    else:
        hidden = x.reshape(-1,12)@maps.reshape(-1,12).T
        if mode!="linear":
            np.tanh(hidden,out=hidden)
        f[...,1:] = hidden.reshape((*shape[:-1],12))
    return f


def _finite(*arrays):
    if not all(np.isfinite(a).all() for a in arrays):
        raise ArithmeticError("Nonfinite feature or readout state")


def _training(y,warmup):
    y = _bits(y)
    if not isinstance(warmup,(int,np.integer)) or not 0<=warmup<len(y):
        raise ValueError("Invalid warmup")
    return y,int(warmup),*_design(y,"standard")


def _evaluate(data,M,detached):
    y,warmup,loc,x = data
    f = _features(x,M[None],"standard")[:,:,0]
    z = np.zeros((152,13))
    before = np.empty_like(f)
    logits = np.empty((len(y),16))
    p = np.empty_like(logits)
    for t,idx in enumerate(loc):
        before[t] = z[idx]
        logits[t] = np.einsum("wf,wf->w",before[t],f[t])
        p[t] = expit(logits[t])
        z[idx] = before[t]+((y[t]-p[t])*.125)[:,None]*f[t]
    # Softplus on signed logits evaluates both outcomes without cancellation.
    loss = np.logaddexp(0.,(1.-2.*y[warmup:,None])*logits[warmup:]).mean()
    g = p-y[:,None]
    g[:warmup] = 0
    if detached:
        df = g[...,None]*before
    else:
        # D is the derivative through subsequent visits to this position.
        # Besides the feature being read, each update contains both the
        # feature being written and the error used to scale that write.
        D = np.zeros_like(z)
        df = np.empty_like(f)
        for t in range(len(y)-1,-1,-1):
            idx = loc[t]
            adj = D[idx]
            dot = np.einsum("wf,wf->w",adj,f[t])
            delta = g[t]-.125*p[t]*(1.-p[t])*dot
            df[t] = delta[:,None]*before[t]+(.125*(y[t]-p[t]))[:,None]*adj
            D[idx] = adj+delta[:,None]*f[t]
    hidden = f[...,1:]
    dmx = df[...,1:]*(1.-hidden*hidden)
    gradient = (dmx.reshape(-1,12).T@x.reshape(-1,12))/(16*(len(y)-warmup))
    _finite(logits,z,loss,gradient)
    return float(loss),gradient


def objective(y,M,warmup=256,detached=False):
    """Average predictive loss and derivative with respect to the shared map."""
    M = np.asarray(M,dtype=np.float64)
    if M.shape!=(12,12) or not np.isfinite(M).all() or np.max(np.abs(M))>2.:
        raise ValueError("Expected a bounded 12 by 12 matrix")
    return _evaluate(_training(y,warmup),M,detached)


def fit(y,detached=False,steps=8,warmup=256):
    """Independent segment fit. The last loss is before quantization."""
    if not isinstance(steps,(int,np.integer)) or not 0<=steps<=8:
        raise ValueError("Expected zero to eight Adam steps")
    data = _training(y,warmup)
    M = initial()
    m,v = np.zeros_like(M),np.zeros_like(M)
    losses = np.empty(steps+1)
    for i in range(steps+1):
        losses[i],grad = _evaluate(data,M,detached)
        if i==steps:
            break
        m = .9*m+.1*grad
        v = .999*v+.001*grad*grad
        update = (m/(1.-.9**(i+1)))/(np.sqrt(v/(1.-.999**(i+1)))+1e-8)
        M = np.clip(M-.04*update,-2.,2.)
        _finite(M,m,v)
    return np.floor(_SCALE*M+.5).astype(np.int16),losses


def _maps(maps):
    a = np.asarray(maps)
    if (a.ndim!=3 or a.shape[1:]!=(12,12) or a.dtype!=np.int16
            or not 1<=len(a)<=256 or a.min() < -2*_SCALE or a.max()>2*_SCALE):
        raise ValueError("Expected a bank of quantized feature maps")
    return a


def average(maps):
    """Exact floor(mean + 1/2), including negative ties."""
    a = _maps(maps)
    return ((2*a.sum(axis=0,dtype=np.int64)+len(a))//(2*len(a))).astype(np.int16)


def _advance(y,loc,x,M,mode,z):
    """Block activation calculation. Each disclosed bit updates 16 readouts per map."""
    q = np.empty((len(y),len(M),16),dtype=np.int32)
    for start in range(0,len(y),128):
        sl = slice(start,start+128)
        features = _features(x[sl],M,mode)
        logits = np.empty(features.shape[:-1])
        for t,(idx,feature,bit) in enumerate(zip(loc[sl],features,y[sl],strict=True)):
            active = z[idx]
            logits[t] = np.einsum("wmf,wmf->wm",active,feature)
            if mode!="no_update":
                residual = (bit-expit(logits[t]))*.125
                z[idx] = active+residual[...,None]*feature
        _finite(logits,z)
        wire = np.floor(65536.*expit(logits)+.5+.00001)
        q[sl] = np.clip(wire,512,65024).transpose(0,2,1)
    return q


def members(y,maps,mode="standard",wake=None):
    """Return [tick, map, width] codes with optional prefix-state copy audit."""
    y = _bits(y)
    M = _maps(maps).astype(np.float64)/_SCALE
    if mode not in _MODES:
        raise ValueError("Unknown feature intervention")
    loc,x = _design(y,mode)
    z = np.zeros((152,len(M),13))
    if wake is None:
        return _advance(y,loc,x,M,mode,z)
    if not isinstance(wake,(int,np.integer)) or not 0<wake<len(y):
        raise ValueError("Invalid copy boundary")
    # The copied state needs just the readouts, phase and at most four
    # preceding words plus the current partial word to rebuild the stencil.
    past = y[:wake].copy()
    head = _advance(past,*_design(past,mode),M,mode,z)
    copied = z.copy()
    tail = _advance(y[wake:],loc[wake:],x[wake:],M,mode,z)
    j = max(0,wake-5*17)
    past[:j] = 0
    idx,stencil = _design(np.r_[past,y[wake:]],mode)
    resumed = _advance(y[wake:],idx[wake:],stencil[wake:],M,mode,copied)
    if not np.array_equal(tail,resumed) or not np.array_equal(z,copied):
        raise ArithmeticError("Copied readout drift")
    return np.concatenate((head,tail))
