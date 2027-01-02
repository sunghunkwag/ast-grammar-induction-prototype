"""Independent graph scoring, layer-wise exact search and interval-mass replay."""
from functools import lru_cache
from math import log2
from struct import pack,unpack

import numpy as np


@lru_cache(None)
def _masks(w,i):
    return tuple(m for m in range(1<<w) if m.bit_count()<=2 and not (m>>i)&1)


def _bits(y):
    a = np.asarray(y)
    if (a.ndim!=1 or a.dtype.kind not in "biu" or not 1<=len(a)<=1600 or
            not ((a==0)|(a==1)).all()):
        raise ValueError("Expected one bounded bit stream")
    return a.astype(np.int64,copy=False)


def _groups(y,w):
    raw = np.pad(y,(0,-len(y)%w)).reshape(-1,w)
    ref = np.vstack((np.zeros((1,w),np.int64),raw[:-1]))
    return raw^ref,ref


def _indices(words,mask):
    code = np.zeros(len(words),np.int64)
    for i in range(words.shape[1]):
        if (mask>>i)&1:
            code = 2*code+words[:,i]
    return code


def _rates(words,child,mask):
    """Conditional tables for all groups from cumulative counts through the previous group."""
    key = _indices(words,mask)
    hit = key[:,None]==np.arange(1<<mask.bit_count())
    total = hit.cumsum(axis=0)-hit
    gain = hit*words[:,child,None]
    ones = gain.cumsum(axis=0)-gain
    return np.clip((64*ones+32+(total+1)//2)//(total+1),1,63),key


_FEE = np.array([0]+[int((6-log2(j))*(1<<20)+.5) for j in range(1,64)],np.int64)


def _prices(words):
    n,w = words.shape
    price = np.zeros((n,w,29),np.int64)
    for i in range(w):
        for k,m in enumerate(_masks(w,i)):
            q,keys = _rates(words,i,m)
            p = q[np.arange(n),keys]
            price[:,i,k] = _FEE[np.where(words[:,i],p,64-p)]
    return price


def train(y):
    y = _bits(y)
    out = np.zeros((7,8,29),np.int64)
    for w in range(2,9):
        changes,_ = _groups(y,w)
        out[w-2,:w] = _prices(changes[:len(y)//w]).sum(axis=0)
    return out


@lru_cache(None)
def _layers(w,mode):
    levels = []
    for size in range(1,w+1):
        sets = [s for s in range(1,1<<w) if s.bit_count()==size]
        rows = []
        for s in sets:
            choices = []
            for i in range(w):
                if not (s>>i)&1:
                    continue
                rem = s^(1<<i)
                for k,m in enumerate(_masks(w,i)):
                    if m&~rem:
                        continue
                    if mode=="ordered" and m>>i:
                        continue
                    if mode=="reverse" and m&((1<<i)-1):
                        continue
                    if mode=="forest" and m.bit_count()>1:
                        continue
                    choices.append((i,k,m,rem))
            rows.append(choices)
        # All subsets in a layer have the same number of legal actions,
        # including under each order restriction.
        levels.append((np.array(sets),*np.moveaxis(np.array(rows,np.int64),-1,0)))
    return levels


def _best(scores,mode):
    """Visit equal-cardinality subsets together. First minimum gives both tie breaks."""
    n,w,_ = scores.shape
    costs = np.zeros((n,1<<w),np.int64)
    sols = np.zeros((n,1<<w,w),np.int64)
    batch = np.arange(n)[:,None]
    for sets,i,k,mask,rem in _layers(w,mode):
        values = scores[:,i,k]+costs[:,rem]
        j = values.argmin(axis=2)
        row = np.arange(len(sets))
        costs[:,sets] = values[batch,row,j]
        sols[:,sets] = sols[batch,rem[row,j]]
        sols[batch,sets,i[row,j]] = mask[row,j]
    return sols[:,-1]


def fit(stats,mode="factor"):
    x = np.asarray(stats)
    if (mode not in ("factor","ordered","reverse","forest") or
            x.ndim!=4 or x.shape[1:]!=(7,8,29) or x.dtype.kind not in "iu" or
            len(x)<1 or x.min()<0 or x.max()>2**55):
        raise ValueError("Invalid search problem")
    graphs = np.zeros((len(x),7,8),np.int64)
    for w in range(2,9):
        graphs[:,w-2,:w] = _best(x[:,w-2,:w].astype(np.int64),mode)
    return graphs


def _graphs(maps):
    a = np.asarray(maps)
    if (a.ndim!=3 or a.shape[1:]!=(7,8) or not len(a) or a.dtype.kind not in "iu"
            or a.min()<0 or a.max()>255):
        raise ValueError("Invalid graph array")
    a = a.astype(np.int64,copy=False)
    for w in range(2,9):
        if a[:,w-2,w:].any():
            raise ValueError("Padding must be empty")
        for graph in np.unique(a[:,w-2,:w],axis=0).tolist():
            if any(m not in _masks(w,i) for i,m in enumerate(graph)):
                raise ValueError("Illegal parent mask")
            unseen = (1<<w)-1
            while unseen:
                ready = sum(1<<i for i,m in enumerate(graph) if (unseen>>i)&1 and not m&unseen)
                if not ready:
                    raise ValueError("Cycle")
                unseen ^= ready
    return a


def transform(maps,mode):
    a = _graphs(maps)
    if mode not in ("strip","shuffle"):
        raise ValueError("Invalid transformation")
    updated = np.zeros_like(a)
    for w in range(2,9):
        perm = np.random.default_rng(73400+w).permutation(w)
        for i in range(w):
            src = a[:,w-2,i]
            if mode=="strip":
                updated[:,w-2,i] = src&((1<<i)-1)
            else:
                updated[:,w-2,perm[i]] = sum(((src>>j)&1)<<perm[j] for j in range(w))
    return _graphs(updated)


@lru_cache(None)
def _words(w):
    # Most significant coordinate first makes all prefixes contiguous.
    return (np.arange(1<<w)[:,None]>>np.arange(w-1,-1,-1))&1


def _table(words,i,m):
    rates,_ = _rates(words,i,m)
    assignments = _words(words.shape[1])
    p = rates[:,_indices(assignments,m)]
    return np.where(assignments[:,i],p,64-p)


def _wire(one,total):
    # Double a half-scaled quotient. The product 65536*one can exceed int64.
    q,r = np.divmod(32768*one,total)
    return np.clip(2*q+(4*r+total)//(2*total),1,65535).astype(np.int32)


def _issue(mass,words,ref):
    n,w = words.shape
    cdf = np.empty((n,(1<<w)+1),np.int64)
    cdf[:,0] = 0
    np.cumsum(mass,axis=1,out=cdf[:,1:])
    indices = np.arange(n)
    start = np.zeros(n,np.int64)
    out = np.empty((n,w),np.int32)
    for i in range(w):
        stride = 1<<(w-1-i)
        left = cdf[indices,start]
        mid = cdf[indices,start+stride]
        right = cdf[indices,start+2*stride]
        out[:,i] = _wire(np.where(ref[:,i],mid-left,right-mid),right-left)
        start += stride*words[:,i]
    return out.ravel()


def _evaluate(y,w,maps,replay=False):
    """One private state per width. Factor tables are shared only for identical masks."""
    words,ref = _groups(y,w)
    graphs,lookup = np.unique(maps,axis=0,return_inverse=True)
    lookup = lookup.ravel()
    result = np.empty((len(y),len(graphs)),np.int32)
    cache = {}
    for j,g in enumerate(graphs.tolist()):
        mass = np.ones((len(words),1<<w),np.int64)
        for i,m in enumerate(g):
            if (i,m) not in cache:
                cache[i,m] = _table(words,i,m)
            mass *= cache[i,m]
        if not (mass.sum(axis=1)==64**w).all():
            raise ArithmeticError("Graph is not normalized")
        result[:,j] = _issue(mass,words,ref)[:len(y)]
    if replay:
        return result[np.arange(len(y)),lookup[np.arange(len(y))//(32*w)]]
    return result[:,lookup]


def members(y,maps):
    y,a = _bits(y),_graphs(maps)
    return np.stack([_evaluate(y,w,a[:,w-2,:w]) for w in range(2,9)],axis=2)


def controls(y):
    y = _bits(y)
    out = np.empty((len(y),5,7),np.int32)
    for w in range(2,9):
        words,ref = _groups(y,w)
        costs = _prices(words[:len(y)//w]).cumsum(axis=0)
        checkpoints = np.arange(32,len(words),32)
        plan = np.zeros((1+len(checkpoints),w),np.int64)
        if len(checkpoints):
            plan[1:] = _best(costs[checkpoints-1],"factor")
        out[:,0,w-2] = _evaluate(y,w,plan,True)
        fixed = np.array([[sum(1<<j for j in range(max(0,i-span),i)) for i in range(w)]
                          for span in (0,1,2)],np.int64)
        out[:,[1,2,4],w-2] = _evaluate(y,w,fixed)
        hist = np.zeros((len(words),1<<w),np.int64)
        if len(words)>1:
            idx = words[:-1] @ (1<<np.arange(w-1,-1,-1))
            hist[np.arange(1,len(words)),idx] = 2
        out[:,3,w-2] = _issue(1+hist.cumsum(axis=0),words,ref)[:len(y)]
    return out


class _Cursor:
    """Streaming checkpoint reference in disclosure order, low bit first."""

    def __init__(self,graph):
        self.graph = tuple(map(int,graph))
        w = len(graph)
        self.w = w
        self.i = self.ref = self.prefix = 0
        self.n = [[0]*4 for _ in graph]
        self.s = [[0]*4 for _ in graph]
        self.slot = [[sum(((x>>p)&1)<<k for k,p in
                          enumerate(j for j in range(w) if m>>j&1))
                      for x in range(1<<w)] for m in self.graph]

    def issue(self):
        # Directly enumerate only completions that have the observed prefix.
        total = one = 0
        for word in range(self.prefix,1<<self.w,1<<self.i):
            mass = 1
            for j in range(self.w):
                k = self.slot[j][word]
                denom = self.n[j][k]+1
                p = min(63,max(1,(64*self.s[j][k]+32+denom//2)//denom))
                mass *= p if (word>>j)&1 else 64-p
            total += mass
            if ((word^self.ref)>>self.i)&1:
                one += mass
        if self.i==0 and total!=64**self.w:
            raise ArithmeticError("Streaming normalization")
        return min(65535,max(1,(65536*one+total//2)//total))

    def reveal(self,b):
        self.prefix |= (int(b)^((self.ref>>self.i)&1))<<self.i
        self.i += 1
        if self.i==self.w:
            for j in range(self.w):
                k = self.slot[j][self.prefix]
                self.n[j][k] += 1
                self.s[j][k] += (self.prefix>>j)&1
            self.ref ^= self.prefix
            self.i = self.prefix = 0

    def save(self):
        return pack("<BBB"+"H"*(8*self.w),self.i,self.ref,self.prefix,
                    *(x for line in self.n+self.s for x in line))

    @classmethod
    def restore(cls,graph,buf):
        obj = cls(graph)
        obj.i,obj.ref,obj.prefix,*values = unpack("<BBB"+"H"*(8*obj.w),buf)
        for k,line in enumerate(obj.n+obj.s):
            line[:] = values[4*k:4*k+4]
        return obj


def wake(y,map,at=648):
    """Process a single graph bank. Between ticks reload only bounded causal state."""
    y = _bits(y)
    if not isinstance(at,(int,np.integer)) or not 0<at<len(y):
        raise ValueError("Invalid restart position")
    policy = _graphs(np.asarray(map)[None])[0]
    out = np.empty((len(y),7),np.int32)
    for k,w in enumerate(range(2,9)):
        g = policy[k,:w]
        state = _Cursor(g)
        for t in range(len(y)):
            if t==at:
                data = state.save()
                del state
                state = _Cursor.restore(g,data)
            out[t,k] = state.issue()
            state.reveal(y[t])
    return out
