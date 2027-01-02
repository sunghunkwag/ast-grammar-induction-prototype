"""Sparse chronological check of the competing return clocks.

Reuses the spectrum replay's bit validation, posterior and segment loop only.
No features, training counts, or mass ledgers come from the batched judge.
"""
from collections import Counter
from copy import deepcopy

import numpy as np

from spectrum.replay import _bits, _segment, _State as _Posterior

_WIDTHS = range(2,18)
_WAKE = 648
_LIMIT = 128
_NEUTRAL = 150


class _Clocks:
    def __init__(self,width):
        self.width = width
        self.t = 0
        self.times = {}
        self.stats = [[0,0] for _ in range(_NEUTRAL+1)]

    def clocks(self):
        """Compute current risk cells without examining the next word."""
        cells = {}
        for word,times in self.times.items():
            if len(times)<2:
                continue
            gaps = sorted(j-i for i,j in zip(times,times[1:]))
            median = gaps[len(gaps)//2]
            age = self.t-times[-1]
            b = int(len(times)==4)
            d = min(age.bit_length()-1,4)
            s = int(gaps[0]!=gaps[-1])+int(gaps[-1]>2*gaps[0])
            u = (2*age>=median)+(age>=median)+(age>median)+(age>2*median)
            cells[word] = 75*b+15*d+5*s+u
        if len(cells)>114:
            raise ArithmeticError("Too many eligible clocks")
        return cells

    def record(self,cells,word):
        for c in cells.values():
            self.stats[c][1] += 1
        event = 0
        if word in cells:
            c = cells[word]
            self.stats[c][0] += 1
            event = 1+c
        self.times[word] = self.times.get(word,[])[-3:]+[self.t]
        self.t += 1
        return event


class _Reader(_Clocks):
    """Freeze a sparse partition at group start and filter on each revealed bit."""
    def __init__(self,width):
        super().__init__(width)
        self.used = self.prev = 0
        self.freq = Counter()
        self.edges = {}
        self.flips = [0]*width

    def token(self,word):
        x = 1<<20
        for j in range(self.width-1,-1,-1):
            one = (x*self.odds[j]+self.half)//(2*self.half)
            x = one if (word>>j)&1 else x-one
        return 1+x

    def begin(self):
        self.extra = 1<<20
        self.prefix = 0
        self.half = max(1,self.t)
        self.odds = [2*self.half-2*f-1 if (self.prev>>j)&1 else 2*f+1
                     for j,f in enumerate(self.flips)]
        self.risk = self.clocks()
        self.cells = sorted(set(self.risk.values()))
        if len(self.risk)<1<<self.width:
            self.cells.insert(0,_NEUTRAL)
        self.ids = [0 if c==_NEUTRAL else 1+c for c in self.cells]
        idx = {c:i for i,c in enumerate(self.cells)}
        self.total = [0]*len(self.cells)
        self.known = []
        direct = self.edges.get(self.prev,{})
        unseen = self.extra+(1<<self.width)
        for word,r in self.freq.items():
            i = idx[self.risk.get(word,_NEUTRAL)]
            b = self.token(word)
            unseen -= b
            a = b+4096*(r+4*direct.get(word,0))
            self.total[i] += a
            self.known.append((word,i,b,a))
        # Neutral singletons already contribute their full private mass.
        if self.ids[0]==0:
            self.total[0] += unseen
        expected = (1<<self.width)+self.extra+4096*(self.t+4*sum(direct.values()))
        if min(self.total)<=0 or sum(self.total)!=expected:
            raise ArithmeticError("Clock mass drift")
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
            one[0] += unseen
        zero = [r-o for r,o in zip(self.remaining,one,strict=True)]
        if min(zero+one)<0 or min(sum(zero),sum(one))<=0:
            raise ArithmeticError("Impossible branch")
        return zero,one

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
        word = self.prefix
        d = self.edges.get(self.prev,{}).get(word,0)
        expected = 1+self.extra+4096*(self.freq[word]+4*d)
        event = self.record(self.risk,word)
        if mass[self.ids.index(event)]!=expected or sum(mass)!=expected:
            raise ArithmeticError("Final word mass drift")
        if self.t>1:
            self.edges.setdefault(self.prev,Counter())[word] += 1
            for j in range(self.width):
                self.flips[j] += ((self.prev^word)>>j)&1
        self.freq[word] += 1
        self.prev = word
        return event


def _stats(readers):
    return np.array([r.stats for r in readers],dtype=np.uint32)


def counts(y):
    """Rebuild the training tables, including exposures during censored waits."""
    src = ''.join(map(str,_bits(y)))
    readers = [_Clocks(w) for w in _WIDTHS]
    for r in readers:
        for i in range(0,len(src)-r.width+1,r.width):
            r.record(r.clocks(),int(src[i:i+r.width],2))
    return _stats(readers)


class _State(_Posterior):
    def __init__(self,n):
        self.t = 0
        self.readers = [_Reader(w) for w in _WIDTHS]
        self.loss = np.zeros((n,16))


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

    Each ledger stores event ID (-1 on an incomplete tail), cells, matching
    and total private masses, exclusive bit ends and sorted IDs. ID zero is
    neutral, positive IDs are cell+1, and ID -1 marks zero-mass padding.
    """
    bits = _bits(y)
    tables = np.asarray(tables)
    if (tables.ndim!=3 or tables.shape[1:]!=(16,151) or not 1<=len(tables)<=140
            or tables.dtype!=np.uint16 or not ((tables>=128)&(tables<=32768)).all()
            or (tables[...,_NEUTRAL]!=2048).any()):
        raise ValueError("Expected 1 to 140 bounded uint16 clock tables")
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
            if first[-1][0]==-1:
                first.pop()
            first.extend(last)
    return dict(members=members,codes=codes,counts=_stats(state.readers),
                groups=[_pack(rows) for rows in records])
