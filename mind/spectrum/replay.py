"""Independent sparse, chronological replay of the frequency spectrum rule."""
from collections import Counter, deque
from copy import deepcopy

import numpy as np

from judge.referee import _LOSS

_WIDTHS = range(2,18)
_LOSS_TABLE = np.asarray(_LOSS)
_WAKE = 648
_LIMIT = 41


def _bits(y):
    src = np.asarray(y)
    if (src.ndim!=1 or not 1<=src.size<=1600 or src.dtype.kind not in 'biuf'
            or not ((src==0)|(src==1)).all()):
        raise ValueError("Expected 1 to 1600 raw bits")
    return src.astype(np.int64).tolist()


def _exposure(total):
    """Allocate exactly 4,096 votes. Input columns have increasing counts."""
    den = sum(total)
    q,r = zip(*(divmod(x*4096,den) for x in total),strict=True)
    out = list(q)
    for i in sorted(range(len(r)),key=r.__getitem__,reverse=True)[:4096-sum(q)]:
        out[i] += 1
    return out


class _Reader:
    """Track a single width. Only previous complete words enter the fitted counts."""
    def __init__(self,width):
        self.width = width
        self.t = self.used = 0
        self.freq = Counter()
        self.edges = {}
        self.prev = 0
        self.flips = [0]*width
        self.history = deque([{0:1<<width}],maxlen=33)
        self.stats = [[0,0] for _ in range(162)]

    def cell(self,r):
        n = self.history[-1][r]

        def trend(h):
            old = self.history[-1-min(h,self.t)].get(r,0)
            return int(n>=old)+int(n>old)

        return 27*min(r.bit_length(),5)+9*((n>=2)+(n>=5))+3*trend(8)+trend(32)

    def token(self,y):
        x = 1<<20
        for j in range(self.width-1,-1,-1):
            one = (x*self.odds[j]+self.half)//(2*self.half)
            x = one if (y>>j)&1 else x-one
        return 1+x

    def begin(self):
        self.extra = 1<<20
        self.prefix = 0
        self.half = max(1,self.t)
        self.odds = [2*self.half-2*f-1 if (self.prev>>j)&1 else 2*f+1
                     for j,f in enumerate(self.flips)]
        self.ids = sorted(self.history[-1])
        if len(self.ids)>_LIMIT:
            raise ArithmeticError("Too many occupied classes")
        self.cells = [self.cell(r) for r in self.ids]
        idx = {r:i for i,r in enumerate(self.ids)}
        self.total = [0]*len(self.ids)
        self.known = []
        direct = self.edges.get(self.prev,{})
        unseen = self.extra+(1<<self.width)
        for word,r in self.freq.items():
            b = self.token(word)
            unseen -= b
            a = b+4096*(r+4*direct.get(word,0))
            self.total[idx[r]] += a
            self.known.append((word,idx[r],b,a))
        if self.ids[0]==0:
            self.total[0] = unseen
        expected = (1<<self.width)+self.extra+4096*(self.t+4*sum(direct.values()))
        if min(self.total)<=0 or sum(self.total)!=expected:
            raise ArithmeticError("Class mass drift")
        self.remaining = self.total

    def choices(self):
        if self.used==0:
            self.begin()
        j = self.width-self.used-1
        self.right = (self.extra*self.odds[j]+self.half)//(2*self.half)
        unseen = self.right+(1<<j)
        one = [0]*len(self.ids)
        for word,i,b,a in self.known:
            if (word>>j)&1:
                one[i] += a
                unseen -= b
        if self.ids[0]==0:
            one[0] = unseen
        zero = [r-o for r,o in zip(self.remaining,one,strict=True)]
        if min(zero+one)<0 or min(sum(zero),sum(one))<=0:
            raise ArithmeticError("Impossible branch")
        return zero,one

    def finish(self,word):
        r = self.freq[word]
        self.stats[self.cell(r)][0] += 1
        for c,value in zip(self.cells,_exposure(self.total),strict=True):
            self.stats[c][1] += value
        pop = self.history[-1].copy()
        pop[r] -= 1
        if pop[r]==0:
            del pop[r]
        pop[r+1] = pop.get(r+1,0)+1
        self.history.append(pop)
        if self.t:
            self.edges.setdefault(self.prev,Counter())[word] += 1
            for j in range(self.width):
                self.flips[j] += ((self.prev^word)>>j)&1
        self.freq[word] += 1
        self.prev = word
        self.t += 1
        return r

    def disclose(self,bit,mass):
        self.extra = self.right if bit else self.extra-self.right
        self.remaining = mass
        self.prefix = 2*self.prefix+bit
        self.used += 1
        j = self.width-self.used
        if j:
            self.known = [row for row in self.known if ((row[0]>>j)&1)==bit]
            return -1
        self.used = 0
        r = self.freq[self.prefix]
        d = self.edges.get(self.prev,{}).get(self.prefix,0)
        expected = 1+self.extra+4096*(r+4*d)
        if mass[self.ids.index(r)]!=expected or sum(mass)!=expected:
            raise ArithmeticError("Final word mass drift")
        return self.finish(self.prefix)


def _stats(readers):
    return np.array([r.stats for r in readers],dtype=np.uint32)


def counts(y):
    """Rebuild hit and exposure tables without pricing or partial groups."""
    src = ''.join(map(str,_bits(y)))
    readers = [_Reader(w) for w in _WIDTHS]
    for r in readers:
        for i in range(0,len(src)-r.width+1,r.width):
            r.begin()
            r.finish(int(src[i:i+r.width],2))
    return _stats(readers)


class _State:
    def __init__(self,n):
        self.t = 0
        self.readers = [_Reader(w) for w in _WIDTHS]
        self.loss = np.zeros((n,16))

    def read(self,tables):
        branches = [r.choices() for r in self.readers]
        n = max(len(r.ids) for r in self.readers)
        cells = np.zeros((16,n),dtype=np.int64)
        masses = np.zeros((16,n,2),dtype=np.int64)
        for i,(r,pair) in enumerate(zip(self.readers,branches,strict=True)):
            cells[i,:len(r.ids)] = r.cells
            masses[i,:len(r.ids)] = np.asarray(pair).T
        factors = tables[:,np.arange(16)[:,None],cells]
        values = np.einsum("nwc,wcb->nwb",factors,masses,dtype=np.int64)
        den = values.sum(axis=2)
        q = (65536*values[:,:,1]+den//2)//den
        members = np.ascontiguousarray(q.clip(1,65535),dtype=np.int32)
        log_weight = -4.-self.loss
        weight = np.exp2(log_weight-log_weight.max(axis=1,keepdims=True))
        mean = (weight*members).sum(axis=1)/weight.sum(axis=1)
        codes = np.floor(mean+.5).clip(1,65535).astype(np.int32)
        return branches,members,codes


def _segment(state,bits,tables):
    members = np.empty((len(bits),len(tables),16),dtype=np.int32)
    codes = np.empty((len(bits),len(tables)),dtype=np.int32)
    records = [[] for _ in _WIDTHS]
    for i,bit in enumerate(bits):
        branches,members[i],codes[i] = state.read(tables)
        state.loss += _LOSS_TABLE[members[i] if bit else 65536-members[i]]
        state.t += 1
        for rows,r,pair in zip(records,state.readers,branches,strict=True):
            event = r.disclose(bit,pair[bit])
            if event!=-1 or i==len(bits)-1:
                rows.append((event,r.cells,r.remaining,r.total,state.t,r.ids))
    return members,codes,records


def _pack(rows):
    event,cell,match,total,end,ids = zip(*rows,strict=True)
    def pad(columns,fill=0):
        res = np.full((len(columns),_LIMIT),fill,dtype=np.int64)
        for row,values in zip(res,columns,strict=True):
            row[:len(values)] = values
        return res
    return (np.array(event,dtype=np.int64),pad(cell),pad(match),pad(total),
            np.array(end,dtype=np.int64),pad(ids,-1))


def replay(y,tables):
    """Return forecasts and group ledgers, checking a wake after bit 648.

    Each width's ledger records prior count (-1 on a tail), cell indices,
    matching A, total A, exclusive bit end, and class IDs in ascending order.
    A class ID of -1 marks padding, with zero mass and cell index.
    """
    bits = _bits(y)
    tables = np.asarray(tables)
    if (tables.ndim!=3 or tables.shape[1:]!=(16,162) or not 1<=len(tables)<=140
            or tables.dtype!=np.uint16 or not ((tables>=128)&(tables<=32768)).all()):
        raise ValueError("Expected 1 to 140 bounded uint16 spectrum tables")
    state = _State(len(tables))
    members,codes,records = _segment(state,bits[:_WAKE],tables)
    if len(bits)>_WAKE:
        other = deepcopy(state)
        a,b,rows = _segment(state,bits[_WAKE:],tables)
        x,z,repeat = _segment(other,bits[_WAKE:],tables)
        if not np.array_equal(a,x) or not np.array_equal(b,z) or rows!=repeat:
            raise ArithmeticError("Wake changed predictions or ledger")
        if (state.t!=other.t or not np.array_equal(state.loss,other.loss)
                or any(vars(r)!=vars(s) for r,s in zip(state.readers,other.readers,strict=True))):
            raise ArithmeticError("Wake changed final state")
        members = np.concatenate((members,a))
        codes = np.concatenate((codes,b))
        for first,last in zip(records,rows,strict=True):
            # A word straddling the wake contributes only once, at its true end.
            if first[-1][0]==-1:
                first.pop()
            first.extend(last)
    return dict(members=members,codes=codes,counts=_stats(state.readers),
                groups=[_pack(rows) for rows in records])
