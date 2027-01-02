"""Sequential check of partial changes using bit sets of completed observations.

Each integer represents one bit position across earlier changes. Intersecting
these sets in reverse prefix order finds the longest supported context without
building a context table. Historical prices and the online choices are rebuilt
from these traces. Only the common final width mixture is shared with scoring.
"""
from copy import deepcopy
from dataclasses import dataclass, field
from math import log2

import numpy as np

from interleave.mix import mixture


_WIDTHS = range(2,18)
_GRID = np.arange(17,dtype=np.int64)
_COST = np.array([0]+[int((16-log2(i))*(1<<20)+.5) for i in range(1,65536)],
                 dtype=np.int64)
_WAKE = 648


def _bits(y):
    y = np.asarray(y)
    if (y.ndim!=1 or not 1<=len(y)<=1600 or y.dtype.kind not in "biuf"
            or not np.all((y==0)|(y==1))):
        raise ValueError("Expected 1 through 1600 binary observations")
    return y.astype(np.int64,copy=False)


def _laws(p):
    p = np.asarray(p)
    if (p.ndim!=3 or p.shape[1:]!=(16,36) or not 1<=len(p)<=256
            or p.dtype.kind not in "iu" or not np.all((p>=0)&(p<=16))):
        raise ValueError("Unexpected partial-change policy")
    return p.astype(np.int64,copy=False)


def _kt(n,h):
    ratio,remainder = divmod((2*h+1)*65536,2*n+2)
    return ratio+int(remainder>n)


@dataclass
class _Reader:
    width: int
    mode: str
    n: int = 0
    anchor: tuple = ()
    word: list = field(default_factory=list)
    columns: list = field(init=False)

    def __post_init__(self):
        self.columns = [0]*self.width

    def predict(self):
        if not self.anchor:
            return 32768,32768,0,0
        j = len(self.word)
        col = self.columns[j]
        short = _kt(self.n,col.bit_count())
        eligible = (1<<self.n)-1
        depth = 0
        for i in reversed(range(max(0,j-2) if self.mode=="short" else 0,j)):
            ones = self.columns[i]
            change = self.word[i]^self.anchor[i]
            selected = eligible & (ones if change else ~ones)
            if not selected:
                if self.mode=="exact":
                    depth,eligible = 0,(1<<self.n)-1
                break
            depth += 1
            eligible = selected
        count = eligible.bit_count()
        long = _kt(count,(eligible&col).bit_count())
        d = sum(depth>=k for k in (2,4,8))
        c = sum(count>=k for k in (2,8))
        b = sum(abs(short-long)>=k for k in (4096,16384))
        return short,long,self.anchor[j],9*d+3*c+b

    def disclose(self,bit):
        self.word.append(bit)
        if len(self.word)!=self.width:
            return
        if self.anchor:
            for i,(a,b) in enumerate(zip(self.anchor,self.word,strict=True)):
                self.columns[i] |= (a^b)<<self.n
            self.n += 1
        if self.mode=="raw":
            self.anchor = (0,)*self.width
        elif self.mode=="displaced":
            self.anchor = tuple(self.word[1:]+self.word[:1])
        else:
            self.anchor = tuple(self.word)
        self.word.clear()


def _advance(reader,y):
    for bit in y:
        yield reader.predict()
        reader.disclose(bit)


def _trace(y,mode="normal",wake=False):
    bits = y.tolist()
    traces = []
    for w in _WIDTHS:
        reader = _Reader(w,mode)
        if wake and len(bits)>_WAKE:
            path = list(_advance(reader,bits[:_WAKE]))
            fork = deepcopy(reader)
            suffix = list(_advance(reader,bits[_WAKE:]))
            if suffix!=list(_advance(fork,bits[_WAKE:])) or reader!=fork:
                raise ArithmeticError("Private change-state restart drift")
            path.extend(suffix)
        else:
            path = list(_advance(reader,bits))
        traces.append(path)
    # Four matrices with time on rows and width on columns.
    return tuple(np.asarray(traces,dtype=np.int64).transpose(2,1,0))


def _coded(s,l,a,k):
    changed = s+(k*(l-s)+8)//16
    return np.where(a,65536-changed,changed)


def _prices(y,trace,online=False):
    s,l,a,c = trace
    table = np.zeros((16,36,17),dtype=np.int64)
    choices = np.full_like(c,8)
    for i,w in enumerate(_WIDTHS):
        code = _coded(s[:,i,None],l[:,i,None],a[:,i,None],_GRID)
        paid = _COST[np.where(y[:,None],code,65536-code)]
        if not online:
            end = len(y)//w*w
            np.add.at(table[i],c[w:end,i],paid[w:end])
            continue
        table[i] += 16384*(_GRID-8)**2
        for start in range(w,len(y),w):
            target = c[start:start+w,i]
            # Repeated cells in this word all see the same frozen ledger.
            choices[start:start+w,i] = table[i,target].argmin(axis=1)
            if len(target)==w:
                np.add.at(table[i],target,paid[start:start+w])
    return choices if online else table


def counts(y):
    """Historical loss units for each width, cell and action."""
    y = _bits(y)
    return _prices(y,_trace(y))


def _path(trace,k):
    return _coded(*trace[:3],k)


def _forecast(trace,law):
    return _path(trace,law[np.arange(16),trace[3]])


def replay(y,laws):
    """Recreate every raw width forecast and the common posterior mixture."""
    y,laws = _bits(y),_laws(laws)
    trace = _trace(y,wake=True)
    members = np.stack([_forecast(trace,law) for law in laws],axis=1).astype(np.int32)
    codes = np.column_stack([mixture(y,np.ascontiguousarray(members[:,i]))
                             for i in range(len(laws))]).astype(np.int32)
    return dict(members=members,codes=codes,S=trace[0],L=trace[1],anchor=trace[2],cell=trace[3])


def posterior(y,members,codes):
    """Audit the mixing tolerance by exact products, returning decisions checked."""
    y = _bits(y)
    q,p = np.asarray(members),np.asarray(codes)
    if (p.ndim!=2 or len(p)!=len(y) or not p.shape[1] or q.shape!=(*p.shape,16)
            or any(v.dtype.kind not in "iu" or not np.all((v>0)&(v<65536)) for v in (p,q))):
        raise ValueError("Invalid posterior paths")
    for j in range(p.shape[1]):
        mass = [1]*16
        for bit,row,actual in zip(y.tolist(),q[:,j].tolist(),p[:,j].tolist(),strict=True):
            total = sum(mass)
            right = [v*x for v,x in zip(mass,row,strict=True)]
            if abs(sum(right)-actual*total)>total:
                raise ArithmeticError("Final code outside one unit of the exact posterior")
            mass = right if bit else [(v<<16)-r for v,r in zip(mass,right,strict=True)]
    return p.size


def prepare(y):
    """Reusable private control traces for several panels on the same input."""
    y = _bits(y).copy()
    traces = {mode:_trace(y,mode) for mode in ("normal","displaced","short","exact","raw")}
    return y,traces,_prices(y,traces["normal"],online=True)


def controls(y,laws,local,cache=None):
    """Reconstruct all 13 columns before width mixing in the registered order."""
    y,laws = _bits(y),_laws(laws)
    local = _laws(np.asarray(local)[None])[0]
    if len(laws)!=4:
        raise ValueError("Expected the paired fit and three projections")
    stream,traces,online = prepare(y) if cache is None else cache
    if not np.array_equal(stream,y):
        raise ValueError("Control replay used the wrong fragment")
    normal = traces["normal"]
    rows = [_path(normal,0),_path(normal,online),_forecast(normal,local),_path(normal,8),
            _forecast(normal,laws[0]),_forecast(traces["displaced"],laws[0])]
    rows.extend(_forecast(normal,law) for law in laws[1:])
    rows.extend(_forecast(traces[mode],laws[0]) for mode in ("short","exact","raw"))
    rows.append(_path(normal,16))
    return np.stack(rows,axis=1).astype(np.int32)
