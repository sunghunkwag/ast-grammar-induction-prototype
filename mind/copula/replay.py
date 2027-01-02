"""Chronological rank replay with a sparse private distribution and a copied wake."""
from bisect import bisect_left, insort
from copy import deepcopy

import numpy as np

from judge.referee import _LOSS

_LAYOUT = tuple((w, low) for w in range(2,18) for low in (False,True))
_TARIFF = np.asarray(_LOSS)
_WAKE = 81*8


def _bits(y):
    y = np.asarray(y)
    if (y.ndim!=1 or not 1<=y.size<=1600 or y.dtype.kind not in "biuf"
            or not np.all((y==0)|(y==1))):
        raise ValueError("Expected 1 to 1600 raw bits")
    return y.astype(np.int64).tolist()


def _shares(mass):
    total = sum(mass)
    quotients = [256*x//total for x in mass]
    order = sorted(range(8),key=lambda i: -(256*mass[i]%total))
    for i in order[:256-sum(quotients)]:
        quotients[i] += 1
    return quotients


def _interval(a,b,cap):
    return [max(0,min(b,(i+1)*cap)-max(a,i*cap)) for i in range(8)]


def counts(y):
    """Historical counts from completed groups alone, without pricing any prefix."""
    bits = ''.join(map(str,_bits(y)))
    result = np.zeros((32,8,8),dtype=np.uint32)
    for r,(w,low) in enumerate(_LAYOUT):
        size = 1<<w
        unit = max(8,size//4)
        history,rows = [],[]
        for start in range(0,len(bits)-w+1,w):
            group = bits[start:start+w]
            x = int(group[::-1] if low else group,2)
            def edge(v):
                return v*(4*unit//size)+unit*bisect_left(history,v)
            cap = (len(history)+4)*unit//8
            rows.append(_shares(_interval(edge(x),edge(x+1),cap)))
            insort(history,x)
        if len(rows)>1:
            a = np.array(rows,dtype=np.uint32)
            result[r] = a[:-1].T @ a[1:]
    return result


class _Reader:
    """Mass endpoints from the ordered multiset of earlier completed values."""
    def __init__(self,w,low):
        self.w,self.low = w,low
        self.size = 1<<w
        self.unit = max(8,self.size//4)
        self.base = 4*self.unit//self.size
        self.history = []
        self.rank = [32]*8
        self.reset()

    def edge(self,x):
        return self.base*x + self.unit*bisect_left(self.history,x)

    def cut(self,target):
        # Values below lo are complete. The target might also split lo.
        lo,hi = 0,self.size
        while lo+1<hi:
            mid = (lo+hi)//2
            if self.edge(mid)<=target:
                lo = mid
            else:
                hi = mid
        return lo,target-self.edge(lo)

    def reset(self):
        self.prefix = self.used = 0
        self.cap = (len(self.history)+4)*self.unit//8
        self.remaining = [self.cap]*8
        if self.low:
            self.cuts = [self.cut(i*self.cap) for i in range(1,8)]+[(self.size,0)]

    def zero(self):
        if not self.low:
            a = self.prefix<<(self.w-self.used)
            b = a+(1<<(self.w-self.used-1))
            return _interval(self.edge(a),self.edge(b),self.cap)
        # The next zero retains one residue modulo step. Evaluate its mass
        # up to each rank cut, including the fraction of the split value.
        step,r = 2<<self.used,self.prefix
        selected = [v for v in self.history if v%step==r]
        before = 0
        out = []
        for x,part in self.cuts:
            count = (x+step-1-r)//step
            stop = count*self.base+bisect_left(selected,x)*self.unit
            if x%step==r:
                stop += part
            out.append(stop-before)
            before = stop
        return out

    def disclose(self,bit,accepted):
        self.prefix = self.prefix+(bit<<self.used) if self.low else 2*self.prefix+bit
        self.used += 1
        if self.used<self.w:
            self.remaining = accepted
            return
        if accepted!=_interval(self.edge(self.prefix),self.edge(self.prefix+1),self.cap):
            raise ArithmeticError("Completed rank interval drift")
        self.rank = _shares(accepted)
        insort(self.history,self.prefix)
        self.reset()


def _weights(tables):
    tables = np.asarray(tables)
    if (tables.ndim!=4 or not 1<=len(tables)<=140 or tables.shape[1:]!=(32,8,8)
            or tables.dtype!=np.uint16 or not np.all(tables>0)
            or not all(np.all(tables.sum(axis=d)==16384) for d in (2,3))):
        raise ValueError("Expected positive uint16 copulas with balanced margins")
    return np.ascontiguousarray(tables.transpose(1,0,2,3),dtype=np.int64)


class _State:
    def __init__(self,k):
        self.readers = [_Reader(*spec) for spec in _LAYOUT]
        self.cost = np.zeros((k,32))
        self.t = 0

    def read(self,weights):
        prior = np.array([r.rank for r in self.readers],dtype=np.int64)
        zero = np.array([r.zero() for r in self.readers],dtype=np.int64)
        one = np.array([r.remaining for r in self.readers],dtype=np.int64)-zero
        candidates = np.stack((zero,one),axis=-1)
        # A sums to 256 and row sums are 16384. Each candidate bin has
        # mass below 2^19, so the shifted numerator fits within 2^57.
        mass = (prior[:,None,None,:] @ weights @ candidates[:,None])[:,:,0,:]
        total = mass[:,:,0]+mass[:,:,1]
        member = np.ascontiguousarray(((65536*mass[:,:,1]+total//2)//total).T.clip(1,65535))
        log_mass = -5.0-self.cost
        weight = np.exp2(log_mass-log_mass.max(axis=1,keepdims=True))
        p = (member*weight).sum(axis=1)/weight.sum(axis=1)
        return prior,candidates,member,np.clip(np.floor(p+0.5),1,65535)

    def disclose(self,bit,member,accepted):
        self.cost += _TARIFF[member if bit else 65536-member]
        for reader,mass in zip(self.readers,accepted.tolist(),strict=True):
            reader.disclose(bit,mass)
        self.t += 1


def _segment(state,bits,weights):
    n,k = len(bits),len(state.cost)
    members = np.empty((n,k,32),dtype=np.int32)
    codes = np.empty((n,k),dtype=np.int32)
    a = np.empty((n,32,8),dtype=np.int64)
    b = np.empty_like(a)
    for t,bit in enumerate(bits):
        prior,candidates,member,p = state.read(weights)
        a[t],members[t],codes[t] = prior,member,p
        b[t] = candidates[:,:,bit]
        state.disclose(bit,member,b[t])
    return dict(codes=codes,members=members,a=a,b=b)


def replay(y,tables):
    """Return all wire forecasts and the observed likelihood factors per group.

    For group j starting at zero, B is measured in units of probability
    1 / ((j+4)*max(8,2**(width-2))). The final row includes a partial tail.
    """
    bits,weights = _bits(y),_weights(tables)
    state = _State(len(tables))
    out = _segment(state,bits[:_WAKE],weights)
    if len(bits)>_WAKE:
        restored = deepcopy(state)
        rest = _segment(state,bits[_WAKE:],weights)
        repeat = _segment(restored,bits[_WAKE:],weights)
        for key,row in rest.items():
            if not np.array_equal(row,repeat[key]):
                raise ArithmeticError(f"Wake changed {key}")
            out[key] = np.concatenate((out[key],row))
        if (state.t!=restored.t or not np.array_equal(state.cost,restored.cost)
                or any(vars(a)!=vars(b) for a,b in zip(state.readers,restored.readers,strict=True))):
            raise ArithmeticError("Wake changed final state")
    a,b = out.pop("a"),out.pop("b")
    groups = []
    events = np.zeros((32,8,8),dtype=np.uint32)
    for r,(w,_) in enumerate(_LAYOUT):
        end = np.minimum(np.arange(0,len(bits),w)+w,len(bits))-1
        groups.append((a[::w,r].copy(),b[end,r]))
        n = len(bits)//w
        if n>=2:
            ranked = np.array([_shares(x.tolist()) for x in b[end[:n],r]],dtype=np.uint32)
            events[r] = ranked[:-1].T @ ranked[1:]
    return dict(**out,counts=events,groups=groups)
