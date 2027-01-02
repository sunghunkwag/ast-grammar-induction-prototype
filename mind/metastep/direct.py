"""Independent check by forward differentiation of private optimizer states.

Visit every width-position stream by its own clock. At a given visit number
the streams with observations left form a contiguous prefix. This permits
batching without allowing any stream to read a different stream's memory.
"""
from numbers import Integral

import numpy as np
from scipy.special import expit,logsumexp

from featurefit.direct import _bits,_rows,initial

_WIDTH = np.repeat(np.arange(2,18),np.arange(2,18))
_POSITION = np.concatenate([np.arange(w) for w in range(2,18)])
_MODES = ("standard","scrambled","memoryless","no_momentum","no_surprise")


def _policies(rows):
    a = np.asarray(rows)
    if (a.ndim!=2 or a.shape[1]!=8 or not 1<=len(a)<=256 or a.dtype!=np.int16 or
            a.min() < -8192 or a.max()>8192):
        raise ValueError("Expected bounded signed 16-bit optimizer rows")
    return a


def average(rows):
    """Round half upward, including for negative means."""
    a = _policies(rows)
    total = a.sum(axis=0,dtype=np.int64)
    return ((total+len(a)//2)//len(a)).astype(np.int16)


def _finite(*xs):
    if any(not np.isfinite(x).all() for x in xs):
        raise ArithmeticError("Nonfinite optimizer calculation")


def _layout(y,start=0):
    """Group by number of visits since start, with longest streams first."""
    first = (_POSITION-start)%_WIDTH
    counts = (len(y)-start+_WIDTH-1-first)//_WIDTH
    order = np.argsort(-counts,kind="stable")
    visits,lanes = np.nonzero(np.arange(counts.max())[:,None]<counts[order])
    index = order[lanes]
    tick = start+first[index]+visits*_WIDTH[index]
    width = _WIDTH[index]-2
    ends = np.bincount(visits).cumsum()
    blocks = [(slice(i,j),slice(0,j-i)) for i,j in zip(np.r_[0,ends[:-1]],ends,strict=True)]
    x = _rows(y)[tick,width]
    feature = np.ones((len(x),13))
    feature[:,1:] = np.tanh(x @ initial().T)
    return order,blocks,tick,width,feature,y[tick]


def _advance(layout,theta,mode,state):
    """Packed predictions. Persist only the final state of each position."""
    order,blocks,_,_,f,bits = layout
    z,m,b = (v[order] for v in state)
    count = len(theta)
    t = theta.T[:,:,None]
    momentum = np.tanh(t[6]) if mode!="no_momentum" else 0.
    rho = expit(t[7])
    logits = np.empty((len(bits),count))
    for s,h in blocks:
        logits[s] = np.einsum("pkf,pf->pk",z[h],f[s])
        e = bits[s,None]-expit(logits[s])
        d = 4*e*e-1
        g = e[:,:,None]*f[s,None,:]
        read = np.roll(m[h],1,axis=-1) if mode=="scrambled" else m[h]
        v = t[0]+t[1]*d[:,:,None]+t[2]*b[h]
        v = v+g*(t[3]*g+t[4]*read)+t[5]*read*read
        z[h] += (g*np.exp(1.5*np.tanh(v))+momentum*read)/8
        if mode!="memoryless":
            m[h] = rho*m[h]+(1-rho)*g
            if mode!="no_surprise":
                b[h] = .75*b[h]+.25*d[:,:,None]
    _finite(z,m,b,logits)
    for target,value in zip(state,(z,m,b),strict=True):
        target[order] = value
    return logits


def members(y,maps,mode="standard",wake=None):
    """Reconstruct every unmixed wire code and optionally verify a restart."""
    y = _bits(y)
    theta = _policies(maps)/4096.
    if mode not in _MODES:
        raise ValueError("Unknown intervention")
    if wake is not None and (not isinstance(wake,Integral) or not 0<wake<len(y)):
        raise ValueError("Invalid restart boundary")
    bank = np.empty((len(y),len(theta),16),dtype=np.int32)
    state = tuple(np.zeros((152,len(theta),d)) for d in (13,13,1))

    def emit(layout):
        logits = _advance(layout,theta,mode,state)
        codes = np.floor(65536*expit(logits)+.5+.00001)
        bank[layout[2],:,layout[3]] = np.clip(codes,512,65024)

    emit(_layout(y[:wake]))
    if wake is not None:
        copied = tuple(v.copy() for v in state)
        emit(_layout(y,wake))
        # Reconstruct the stencil from the last five longest words and phase.
        restored = y.copy()
        restored[:max(0,wake-85)] = 0.
        tail = _layout(restored,wake)
        out = _advance(tail,theta,mode,copied)
        codes = np.clip(np.floor(65536*expit(out)+.5+.00001),512,65024)
        if (not np.array_equal(codes,bank[tail[2],:,tail[3]]) or
                any(not np.array_equal(a,b) for a,b in zip(state,copied,strict=True))):
            raise ArithmeticError("Reconstructed optimizer state drift")
    return bank


def _trajectory(layout,t,memory):
    """For differentiation keep the state read by each individual write."""
    _,blocks,_,_,f,bits = layout
    z = np.zeros((152,13))
    m = np.zeros_like(z)
    b = np.zeros(152)
    old = np.empty_like(f)
    prior = np.empty_like(bits)
    logits = np.empty_like(bits)
    rho,c = expit(t[7]),np.tanh(t[6])
    for s,h in blocks:
        old[s],prior[s] = m[h],b[h]
        logits[s] = np.einsum("ij,ij->i",z[h],f[s])
        e = bits[s]-expit(logits[s])
        d,g = 4*e*e-1,e[:,None]*f[s]
        v = (t[0]+t[1]*d+t[2]*b[h])[:,None]+t[3]*g*g+t[4]*g*m[h]+t[5]*m[h]*m[h]
        z[h] += (g*np.exp(1.5*np.tanh(v))+c*m[h])/8
        if memory:
            m[h] = rho*m[h]+(1-rho)*g
            b[h] = (3*b[h]+d)/4
    _finite(z,m,b,old,prior,logits)
    return logits,old,prior


def _jacobian(layout,t,kind,p,m,b):
    """Tangent state for all eight parameters, propagated in forward time."""
    _,blocks,_,_,f,bits = layout
    e = bits-p
    g = f*e[:,None]
    d = 4*e**2-1
    rho,c = expit(t[7]),np.tanh(t[6])
    v = (t[0]+t[1]*d+t[2]*b)[:,None]+t[3]*g*g+t[4]*g*m+t[5]*m*m
    u = np.tanh(v)
    scale = np.exp(1.5*u)/8
    slope = g*scale*(1.5*(1-u*u))
    # Direct derivative of each write with the input state held fixed.
    J = np.zeros((*f.shape,8))
    J[:,:,0] = slope
    J[:,:,1] = slope*d[:,None]
    J[:,:,2] = slope*b[:,None]
    J[:,:,3] = slope*g*g
    J[:,:,4] = slope*g*m
    J[:,:,5] = slope*m*m
    J[:,:,6] = m*((1-c*c)/8)
    # Partial derivatives via the residual, memory and earlier surprise.
    ze = f*scale+slope*(8*t[1]*e[:,None]+f*(2*t[3]*g+t[4]*m))
    zm = c/8+slope*(t[4]*g+2*t[5]*m)
    zb = slope*t[2]
    mr = rho*(1-rho)*(m-g)
    Z = np.zeros((152,13,8))
    M = np.zeros_like(Z)
    B = np.zeros((152,8))
    jac = np.empty((len(f),8))
    de = -p*(1-p)
    for s,h in blocks:
        jac[s] = np.einsum("ijk,ij->ik",Z[h],f[s])
        if kind==4:
            Z[h] = J[s]
            continue
        E = de[s,None]*jac[s]
        Z[h] += J[s]+ze[s,:,None]*E[:,None,:]
        if kind not in (2,3):
            Z[h] += zm[s,:,None]*M[h]+zb[s,:,None]*B[h,None,:]
            M[h] = rho*M[h]+(1-rho)*f[s,:,None]*E[:,None,:]
            M[h,:,7] += mr[s]
            B[h] = .75*B[h]+2*e[s,None]*E
    _finite(jac,Z,M,B)
    return jac


def _evaluate(layout,t,kind,derivative=True):
    if (not isinstance(kind,Integral) or not 0<=kind<5 or t.shape!=(8,) or
            not np.isfinite(t).all() or np.abs(t).max()>2):
        raise ValueError("Invalid training parameters")
    logits,m,b = _trajectory(layout,t,kind not in (2,3))
    width,y = layout[3],layout[-1]
    size = len(y)//16
    loss = np.bincount(width,weights=np.logaddexp(0.,logits*(1-2*y)),minlength=16)
    if kind in (1,3):
        weights = np.full(16,1/16)
        value = loss.mean()/size
    else:
        norm = logsumexp(-loss)
        weights = np.exp(-loss-norm)
        value = (np.log(16.)-norm)/size
    _finite(value,weights)
    if not derivative:
        return float(value),None
    p = expit(logits)
    jac = _jacobian(layout,t,kind,p,m,b)
    grad = (weights[width]*(p-y)) @ jac / size
    _finite(grad)
    return float(value),grad


def objective(y,theta,kind=0):
    return _evaluate(_layout(_bits(y)),np.asarray(theta,dtype=float),kind)


def fit(y,kind=0,steps=4):
    """Train starting from the identity update on a single disclosed prefix."""
    if not isinstance(steps,Integral) or not 0<=steps<=4:
        raise ValueError("Invalid training length")
    layout = _layout(_bits(y))
    theta = np.zeros(8)
    m = np.zeros(8)
    v = np.zeros(8)
    losses = np.empty(steps+1)
    for step in range(1,steps+1):
        losses[step-1],grad = _evaluate(layout,theta,kind)
        m = .9*m+.1*grad
        v = .999*v+.001*grad**2
        theta -= .1*(m/(1-.9**step))/(np.sqrt(v/(1-.999**step))+1e-8)
        _finite(m,v,theta)
        np.clip(theta,-2,2,out=theta)
    losses[-1],_ = _evaluate(layout,theta,kind,False)
    return np.floor(4096*theta+.5).astype(np.int16),losses
