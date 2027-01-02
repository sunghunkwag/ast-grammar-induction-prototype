"""External graph discovery and private finite-block marginalization."""
from functools import lru_cache

import numpy as np

from hiring.controls import check

WIDTHS = range(2,9)
_COST = np.zeros(64,dtype=np.int64)
_COST[1:] = np.floor(-(1<<20)*np.log2(np.arange(1,64)/64)+.5).astype(np.int64)


def _bits(y):
    a = np.asarray(y)
    check(a.ndim==1 and 1<=len(a)<=1600 and a.dtype.kind in "biu" and
          ((a==0)|(a==1)).all(),"Expected a bounded raw bit fragment")
    return a.astype(np.int64,copy=False)


@lru_cache(maxsize=7)
def _layout(w):
    """Numerical parent-mask order. Assignment numbers follow arrival order."""
    masks = np.array([[m for m in range(1<<w) if not (m>>i)&1 and m.bit_count()<=2]
                      for i in range(w)],dtype=np.int64)
    assignments = (np.arange(1<<w)[:,None]>>np.arange(w-1,-1,-1))&1
    # For every proposed word, pack the two parent bits into a local index.
    slots = np.zeros((masks.size,1<<w),np.int64)
    for i in range(w):
        rows = ((masks.ravel()>>i)&1).astype(bool)
        slots[rows] = 2*slots[rows]+assignments[:,i]
    lookup = np.full((w,1<<w),-1,np.int64)
    lookup[np.arange(w)[:,None],masks] = np.arange(masks.size).reshape(masks.shape)
    return masks,assignments,slots,lookup


def _groups(y,w):
    """Pad a final partial group only to size buffers. Its suffix is never scored."""
    raw = np.pad(y,(0,(-len(y))%w)).reshape(-1,w)
    prev = np.vstack((np.zeros((1,w),np.int64),raw[:-1]))
    z = raw^prev
    words = z @ (1<<np.arange(w-1,-1,-1))
    return prev,z,words


def _tables(z,words,w):
    """Private probability numerators. Counts at g stop strictly before group g."""
    masks,_,slots,_ = _layout(w)
    observed = slots[:,words[:-1]].T
    seen = observed[:,:,None]==np.arange(4)
    n = np.ones((len(z),masks.size,4),dtype=np.int32)
    s = np.zeros_like(n)
    np.cumsum(seen,axis=0,out=n[1:])
    n[1:] += 1
    hits = seen.reshape(len(observed),w,masks.shape[1],4) & z[:-1,:,None,None].astype(bool)
    np.cumsum(hits.reshape(seen.shape),axis=0,out=s[1:])
    return np.clip((64*s+32+n//2)//n,1,63)


def _loss(z,words,w,table):
    masks,_,slots,_ = _layout(w)
    code = table[np.arange(len(words))[:,None],np.arange(masks.size),slots[:,words].T]
    code = code.reshape(len(words),*masks.shape)
    return _COST[np.where(z[:,:,None],code,64-code)]


def train(y):
    """Prequential node losses on complete groups. No cross-segment counts."""
    y = _bits(y)
    stats = np.zeros((7,8,29),np.int64)
    for w in WIDTHS:
        n = len(y)//w
        if n:
            _,z,words = _groups(y[:n*w],w)
            losses = _loss(z,words,w,_tables(z,words,w))
            stats[w-2,:w,:losses.shape[2]] = losses.sum(axis=0)
    return stats


@lru_cache(maxsize=28)
def _layers(w,mode):
    """A transition removes one sink. Lexicographic action order fixes all ties."""
    check(mode in ("factor","ordered","forest","reverse"),"Unknown graph class")
    masks = _layout(w)[0]
    children = np.arange(w)[:,None]
    allowed = np.ones_like(masks,dtype=bool)
    if mode=="forest":
        allowed = (masks&(masks-1))==0
    elif mode=="ordered":
        allowed = masks < (1<<children)
    elif mode=="reverse":
        allowed = (masks&((2<<children)-1))==0
    layers = []
    for count in range(1,w+1):
        states = np.array([x for x in range(1,1<<w) if x.bit_count()==count])
        sets = states[:,None,None]
        valid = allowed & ((sets&(1<<children))!=0) & ((sets&masks)==masks)
        # Pad by repeating the final legal action. Every set has a legal root.
        rows,c,k = np.nonzero(valid)
        sizes = np.bincount(rows)
        stop = np.cumsum(sizes)[:,None]
        ix = np.minimum(stop-1,stop-sizes[:,None]+np.arange(sizes.max()))
        c,k = c[ix],k[ix]
        layers.append((states,states[:,None]^(1<<c),c,k))
    return layers


def _optimize(cost,w,mode):
    """Exact subset dynamic program, vectorized across graphs and equal-size sets."""
    masks = _layout(w)[0]
    count = len(cost)
    val = np.zeros((1<<w,count),np.int64)
    sinks = np.zeros_like(val)
    parents = np.zeros_like(val)
    by_node = cost.transpose(1,2,0)
    batch = np.arange(count)
    for states,prev,c,k in _layers(w,mode):
        value = val[prev]+by_node[c,k]
        idx = value.argmin(axis=1)
        row = np.arange(len(states))[:,None]
        val[states] = value[row,idx,batch]
        sinks[states] = c[row,idx]
        parents[states] = masks[c[row,idx],k[row,idx]]
    graphs = np.zeros((count,w),np.int64)
    remaining = np.full(count,(1<<w)-1,np.int64)
    for _ in range(w):
        sink = sinks[remaining,batch]
        graphs[batch,sink] = parents[remaining,batch]
        remaining ^= 1<<sink
    return graphs


def fit(stats,mode="factor"):
    a = np.asarray(stats)
    check(a.ndim==4 and a.shape[1:]==(7,8,29) and 1<=len(a)<=136 and a.dtype.kind in "iu"
          and (a>=0).all() and (a<(1<<56)).all(),"Invalid node prices")
    out = np.zeros((len(a),7,8),np.int64)
    for w in WIDTHS:
        out[:,w-2,:w] = _optimize(a[:,w-2],w,mode)
    return out


def _validate(maps):
    a = np.asarray(maps)
    check(a.ndim==3 and a.shape[1:]==(7,8) and 1<=len(a)<=136 and a.dtype.kind in "iu"
          and (a>=0).all() and (a<256).all(),"Invalid policy bank")
    a = a.astype(np.int64,copy=False)
    for w in WIDTHS:
        m = a[:,w-2,:w]
        check((a[:,w-2,w:]==0).all() and (m<(1<<w)).all() and
              (_layout(w)[3][np.arange(w),m]>=0).all(),"Invalid parents")
        # Acyclic iff all vertices become available from the empty set.
        known = np.zeros((len(a),1),np.int64)
        bit = 1<<np.arange(w)
        for _ in range(w):
            known = (((m&known)==m)*bit).sum(axis=1,keepdims=True)
        check((known==(1<<w)-1).all(),"Cyclic graph")
    return a


def transform(maps,mode):
    a = _validate(maps)
    check(mode in ("strip","shuffle"),"Invalid intervention")
    out = np.zeros_like(a)
    for w in WIDTHS:
        m = a[:,w-2,:w]
        if mode=="strip":
            out[:,w-2,:w] = m&((1<<np.arange(w))-1)
        else:
            p = np.random.default_rng(73400+w).permutation(w)
            out[:,w-2,p] = ((m[:,:,None]>>np.arange(w))&1) @ (1<<p)
    return out


def _mass(table,w,graphs,dynamic=False):
    """All hypothetical change assignments under each frozen private graph."""
    _,bit,slots,lookup = _layout(w)
    nodes = lookup[np.arange(w),graphs]
    check((nodes>=0).all(),"Illegal conditioning set")
    rows = table.reshape(len(table),-1)
    weights = np.ones((len(table),1 if dynamic else len(graphs),1<<w),np.int64)
    locations = 4*np.arange(len(slots))[:,None]+slots
    for i in range(w):
        col = locations[nodes[:,i]]
        if dynamic:
            q = rows[np.arange(len(rows))[:,None],col][:,None,:]
        else:
            q = rows[:,col]
        weights *= np.where(bit[:,i],q,64-q)
    check((weights.sum(axis=-1)==64**w).all(),"Unnormalized joint")
    return weights


def _wire(num,den):
    # At width eight the denominator may be 2^48. Extract the final bit
    # separately so that the numerator always fits in a signed int64.
    check(((num>0)&(num<den)&(den<=1<<48)).all(),"Invalid marginal")
    q,r = np.divmod(num<<15,den)
    return np.clip(2*q+(2*r+den//2)//den,1,65535).astype(np.int32)


def _disclose(mass,prev,words,w,n):
    """Sum out every suffix. At position i only bits 0 through i-1 index a node."""
    groups,k = mass.shape[:2]
    result = np.empty((groups,w,k),np.int32)
    rows = np.arange(groups)[:,None]
    for i in range(w-1,-1,-1):
        prefix = (words>>(w-i))[:,None]
        pairs = mass.reshape(groups,k,1<<i,2)
        num = pairs[rows,np.arange(k),prefix,(1-prev[:,i])[:,None]]
        mass = pairs[:,:,:,0]+pairs[:,:,:,1]
        result[:,i] = _wire(num,mass[rows,np.arange(k),prefix])
    return result.reshape(-1,k)[:n]


def _fixed(table,w,graphs,prev,words,n):
    unique,inverse = np.unique(graphs,axis=0,return_inverse=True)
    # Cap the temporary assignment tensor at 16 graphs per batch.
    parts = []
    for start in range(0,len(unique),16):
        mass = _mass(table,w,unique[start:start+16])
        parts.append(_disclose(mass,prev,words,w,n))
    return np.concatenate(parts,axis=1)[:,inverse.ravel()]


def members(y,maps):
    y,a = _bits(y),_validate(maps)
    out = np.empty((len(y),len(a),7),np.int32)
    for w in WIDTHS:
        prev,z,words = _groups(y,w)
        table = _tables(z,words,w)
        out[:,:,w-2] = _fixed(table,w,a[:,w-2,:w],prev,words,len(y))
    return out


def controls(y):
    """Prefix refitting, independent positions, chain, joint counts and adjacent pairs."""
    y = _bits(y)
    out = np.empty((len(y),5,7),np.int32)
    for w in WIDTHS:
        prev,z,words = _groups(y,w)
        table = _tables(z,words,w)
        graphs = np.zeros((3,w),np.int64)
        graphs[1,1:] = 1<<np.arange(w-1)
        graphs[2] = graphs[1] | (graphs[1]>>1)
        out[:,[1,2,4],w-2] = _fixed(table,w,graphs,prev,words,len(y))
        # Refit on all completed groups up to the preceding boundary. The
        # prefix tables already reconstruct counts for every candidate.
        policy = np.zeros((1,w),np.int64)
        if len(words)>32:
            loss = _loss(z[:-1],words[:-1],w,table[:-1])
            fits = _optimize(loss.cumsum(axis=0)[31::32],w,"factor")
            policy = np.vstack((policy,fits))
        replay = _mass(table,w,policy[np.arange(len(words))//32],dynamic=True)
        out[:,0,w-2] = _disclose(replay,prev,words,w,len(y))[:,0]
        joint = np.ones((len(words),1,1<<w),np.int64)
        np.cumsum(2*(words[:-1,None]==np.arange(1<<w)),axis=0,out=joint[1:,0])
        joint[1:,0] += 1
        out[:,3,w-2] = _disclose(joint,prev,words,w,len(y))[:,0]
    return out
