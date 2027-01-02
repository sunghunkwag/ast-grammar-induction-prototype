"""External judge for the bounded grammar and its delayed edit proposals."""
from numbers import Integral

import numpy as np

from judge.cycle import LOSS
from judge.novelty import _bits

MODES = ("local","replay","greedy","fixed","random","root","exhaustive",
         "edit","shuffle","shallow","direct","unchecked","no_bin")
SCALE = 1<<20
BLOCK = 128
_TARIFF = np.zeros(65536,dtype=np.int64)
_TARIFF[1:] = np.floor(SCALE*LOSS[1:]+.5)
_W = np.arange(2,18)
_WIDTH = np.arange(16)
_ACTION = np.arange(8)
_RANDOM = np.random.default_rng(41723).integers(0,8,size=(13,16))
# Each row is the set of parents whose eight children form the next depth.
_LAYERS = ((0,1),(1,9),(9,73))
_DEPTH = np.repeat(np.arange(4),[1,8,64,512])
# Even at depth three, key < 8 * 17. Different programs never share counters.
_OFFSETS = np.arange(16*585,dtype=np.intp).reshape(16,585)*136
_MAX = 7*BLOCK*SCALE


def _run(y,base,tail,counters):
    """Emit before counting each outcome. Only the preceding 34 bits are needed."""
    past = np.concatenate((tail,y))
    q = np.empty((len(y),16,585),dtype=np.uint16)
    keys = np.empty((16,585),dtype=np.intp)
    events = np.empty((16,585),dtype=np.uint32)
    for i in range(len(y)):
        pos = (base+i)%_W
        h = i+34
        prev,older = past[h-_W],past[h-2*_W]
        b = np.stack((prev,older,(pos!=0)*past[h-1],prev^older),axis=1)
        predicates = np.tile(b,(1,2))[:,None,:]
        keys[:,0] = pos
        for lo,hi in _LAYERS:
            keys[:,8*lo+1:8*hi+1].reshape(16,-1,8)[:] = 2*keys[:,lo:hi,None]+predicates

        address = _OFFSETS+keys
        packed = counters[address]
        # Low 16 bits count visits. High 16 count ones or parent mistakes.
        n1 = (packed&65535)+1
        s = packed>>16
        estimates = ((2*s+1)*32768+n1//2)//n1
        np.clip(estimates,512,65024,out=estimates)
        for lo,hi in _LAYERS:
            parent = estimates[:,lo:hi,None]
            child = estimates[:,8*lo+1:8*hi+1].reshape(16,-1,8)
            miss = child[:,:,4:]
            miss[:] = np.where(parent>=32768,65536-miss,miss)
            child[:] = (child+parent+1)//2
        q[i] = estimates

        bit = y[i]
        events.fill(bit)
        # Compare against the parent's pre-disclosure hard prediction.
        events[:,1:].reshape(16,73,8)[:,:,4:] = (estimates[:,:73,None]>=32768)^bit
        counters[address] = packed+1+(events<<16)
    return q,past[-34:].copy()


def bank(y,wake=None):
    """One causal code per tick, width and typed program, including shadow paths."""
    y = _bits(y)
    counters = np.zeros(16*585*136,dtype=np.uint32)
    tail = np.zeros(34,dtype=np.int64)
    if wake is None:
        return _run(y,0,tail,counters)[0]
    if not isinstance(wake,Integral) or not 0<wake<len(y):
        raise ValueError("Invalid restart offset")
    first,tail = _run(y[:wake],0,tail,counters)
    saved = np.frombuffer(counters.tobytes(),np.uint32).copy()
    second,_ = _run(y[wake:],wake,tail,saved)
    return np.concatenate((first,second))


def gain(y,q):
    """Parent minus child costs in each block, including a short trailing block."""
    y,q = _bits(y),np.asarray(q)
    if (q.shape!=(len(y),16,585) or q.dtype.kind not in "ui" or
            q.min()<512 or q.max()>65024):
        raise ValueError("Expected 585 bounded integer codes per width and tick")
    price = np.empty(((len(y)+BLOCK-1)//BLOCK,16,585),dtype=np.int64)
    for j,i in enumerate(range(0,len(y),BLOCK)):
        codes = q[i:i+BLOCK].astype(np.int32,copy=False)
        observed = np.where(y[i:i+BLOCK,None,None],codes,65536-codes)
        price[j] = _TARIFF[observed].sum(axis=0)
    return price[:,:,:73,None]-price[:,:,1:].reshape(len(price),16,73,8)


def _gains(g):
    g = np.asarray(g)
    if (g.ndim!=4 or g.shape[1:]!=(16,73,8) or len(g)>13 or
            g.dtype!=np.int64 or np.any((g < -_MAX)|(g > _MAX))):
        raise ValueError("Expected bounded 128-bit block gains")
    return g


def _bin(g):
    return np.searchsorted((-2*SCALE,0,2*SCALE),g,side="left")


def stats(g):
    """Associate each complete block's bin with the next complete block's gain."""
    g = _gains(g)
    out = np.zeros((3,8,4,2),dtype=np.int64)
    if len(g)<2:
        return out
    bins = _bin(g[:-1])
    for depth,(lo,hi) in enumerate(_LAYERS):
        rows = bins[:,:,lo:hi].reshape(-1,8)
        targets = g[1:,:,lo:hi].reshape(-1,8)
        for k in range(4):
            mask = rows==k
            out[depth,:,k,0] = (targets*mask).sum(axis=0)
            out[depth,:,k,1] = mask.sum(axis=0)
    return out


def fit(samples,no_bin=False):
    """Pool integer statistics before division. Half-unit ties round up."""
    x = np.asarray(samples)
    if x.shape[-4:]!=(3,8,4,2) or x.dtype!=np.int64:
        raise ValueError("Expected signed gain totals and counts")
    s,n = x[...,0],x[...,1]
    # At most 64 donor segments. The relaxed 12-pair bound covers replay too.
    if (np.any((n<0)|(n>64*12*16*64)) or
            np.any((s < -n*_MAX)|(s > n*_MAX))):
        raise ValueError("Inconsistent historical statistics")
    if no_bin:
        x = x.sum(axis=-2,keepdims=True)
        s,n = x[...,0],x[...,1]
    result = (s+(n+16)//2)//(n+16)
    return np.repeat(result,4,axis=-1) if no_bin else result


def schedule(g,laws,mode="edit",*,return_actions=False):
    """Return active indices at each block's start for a batch of policies.

    Optional actions record proposals made after each block. A sentinel of
    -1 marks a terminal state or a boundary too late to change a forecast.
    Exhaustive validates every child immediately and records the best one.
    """
    g,laws = _gains(g),np.asarray(laws)
    if (not len(g) or mode not in MODES or laws.ndim!=4 or laws.shape[1:]!=(3,8,4)
            or not 1<=len(laws)<=256 or laws.dtype!=np.int64 or
            np.any((laws < -_MAX)|(laws > _MAX))):
        raise ValueError("Invalid policy, schedule or mode")
    active = np.zeros((len(g),len(laws),16),dtype=np.int16)
    actions = np.full_like(active,-1)
    cap = 1 if mode=="shallow" else 3
    policy = np.arange(len(laws))[:,None,None]
    for i in range(len(g)-1):
        parent = active[i]
        current = active[i+1]
        current[:] = parent
        if mode=="root":
            continue
        if mode=="exhaustive":
            values = g[i,_WIDTH,np.minimum(parent,72)]
            action = values.argmax(axis=-1)
            valid = parent<73
            actions[i] = np.where(valid,action,-1)
            accept = valid&(values.max(axis=-1)>0)
            current[accept] = 8*parent[accept]+1+action[accept]
            continue
        if i:
            pending = actions[i-1]
            outcome = g[i,_WIDTH,np.minimum(parent,72),np.maximum(pending,0)]
            accept = (pending>=0)&((outcome>0)|(mode=="unchecked"))
            current[accept] = 8*parent[accept]+1+pending[accept]
        if i+2>=len(g):
            continue
        # Rank only after settling the preceding proposal. The observed
        # block now supplies the newest evidence for the revised parent.
        recent = g[i,_WIDTH,np.minimum(current,72)]
        depth = _DEPTH[current]
        if mode=="fixed":
            choice = i%8
        elif mode=="random":
            choice = _RANDOM[i]
        elif mode=="greedy":
            choice = recent.argmax(axis=-1)
        else:
            table = laws
            if mode=="replay":
                table = np.broadcast_to(fit(stats(g[:i+1])),laws.shape)
            row = (_ACTION+4)%8 if mode=="shuffle" else _ACTION
            values = table[policy,np.minimum(depth,2)[...,None],row,_bin(recent)]
            choice = values[...,:4 if mode=="direct" else 8].argmax(axis=-1)
        actions[i] = np.where(depth<cap,choice,-1)
    return (active,actions) if return_actions else active
