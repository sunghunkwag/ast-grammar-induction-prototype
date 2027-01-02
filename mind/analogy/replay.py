"""Chronological audit of private transformations, independent of the batched judge.

Only the previous study's bit validation, common posterior and bit loop are
shared. Each width starts with empty state and sees one bit per disclosure.
"""
from collections import Counter, deque
from copy import deepcopy

import numpy as np

from spectrum.replay import _bits, _segment, _State as _Posterior

_WIDTHS = range(2,18)
_WAKE = 648
_LIMIT = 128
_OTHER = 108


def proposals(buffer,anchor,width,mode="both"):
    """Map values to (operator index, total votes, minimum origin distance).

    Pass the last or displaced anchor explicitly. Rotating only the origins
    changes distance comparisons while retaining every operation and vote.
    """
    if mode not in ("both","xor","add","rotated") or len(buffer)>128:
        raise ValueError("Invalid proposal rule or transition buffer")
    mask = (1<<width)-1
    out = {}
    origin = buffer[-1][0] if buffer else None
    for a,b in buffer:
        distance = (anchor^(origin if mode=="rotated" else a)).bit_count()
        origin = a
        for op,y in ((0,anchor^a^b),(1,(anchor+b-a)&mask)):
            if (mode=="xor" and op) or (mode=="add" and not op):
                continue
            if y in out:
                old,n,d = out[y]
                out[y] = (op if old==op else 2,n+1,min(d,distance))
            else:
                out[y] = (op,1,distance)
    return out


def cell(metadata,known,token,width):
    """Compute the cell for one word given its unweighted B token count."""
    if metadata is None:
        return _OTHER
    operator,votes,distance = metadata
    v = (votes>1)+(votes>3)
    match = (distance>0)+(4*distance>width)
    support = (token-1)<<width
    return 54*int(known)+18*operator+6*v+2*match+int(support>=1<<20)


def _exposure(cells,total):
    """Allocate integer quotas, breaking ties by cell even with residual first."""
    den = sum(total)
    q,r = zip(*(divmod(65536*n,den) for n in total),strict=True)
    out = list(q)
    winners = sorted(range(len(q)),key=lambda i:(-r[i],cells[i]))
    for i in winners[:65536-sum(q)]:
        out[i] += 1
    return out


class _Reader:
    def __init__(self,width):
        self.width = width
        self.t = self.used = self.prev = 0
        self.freq = Counter()
        self.edges = {}
        self.flips = [0]*width
        self.buffer = deque(maxlen=128)
        self.stats = [[0,0] for _ in range(_OTHER+1)]

    def token(self,word):
        mass = 1<<20
        for j in range(self.width-1,-1,-1):
            one = (mass*self.odds[j]+self.half)//(2*self.half)
            mass = one if (word>>j)&1 else mass-one
        return 1+mass

    def begin(self,pricing=True):
        self.extra = 1<<20
        self.prefix = 0
        self.half = max(1,self.t)
        self.odds = [2*self.half-2*f-1 if (self.prev>>j)&1 else 2*f+1
                     for j,f in enumerate(self.flips)]
        offers = proposals(self.buffer,self.prev,self.width)
        direct = self.edges.get(self.prev,{})
        full = self.extra+(1<<self.width)+4096*(self.t+4*sum(direct.values()))
        self.labels = {}
        total = Counter()
        rows = []
        for word,meta in offers.items():
            b = self.token(word)
            c = cell(meta,word in self.freq,b,self.width)
            a = b+4096*(self.freq[word]+4*direct.get(word,0))
            total[c] += a
            self.labels[word] = c
            if pricing:
                rows.append((word,c,b,a))
        # Residual mass follows by subtraction, avoiding enumeration at width 17.
        if len(offers)<1<<self.width:
            total[_OTHER] = full-sum(total.values())
        if sum(total.values())!=full or min(total.values())<=0:
            raise ArithmeticError("Proposal mass drift")
        self.cells = sorted(total,key=lambda c:(c+1)%109)
        self.total = [total[c] for c in self.cells]
        if not pricing:
            return
        self.ids = [(c+1)%109 for c in self.cells]
        index = {c:i for i,c in enumerate(self.cells)}
        self.remaining = self.total
        self.explicit = [(w,index[c],b,a) for w,c,b,a in rows]
        # Only frequency and transition terms for unproposed known words
        # need explicit tracking. Their B tokens stay in the residual tree.
        for word,n in self.freq.items():
            if word not in offers:
                self.explicit.append((word,0,0,4096*(n+4*direct.get(word,0))))

    def choices(self):
        if not self.used:
            self.begin()
        j = self.width-self.used-1
        self.right = (self.extra*self.odds[j]+self.half)//(2*self.half)
        residual = self.right+(1<<j)
        one = [0]*len(self.cells)
        for word,i,b,a in self.explicit:
            if (word>>j)&1:
                one[i] += a
                residual -= b
        if self.ids[0]==0:
            one[0] += residual
        elif residual:
            raise ArithmeticError("Unexpected residual")
        zero = [t-v for t,v in zip(self.remaining,one,strict=True)]
        if min(zero+one)<0 or min(sum(zero),sum(one))<=0:
            raise ArithmeticError("Impossible branch")
        return zero,one

    def finish(self,word):
        c = self.labels.get(word,_OTHER)
        self.stats[c][0] += 1
        for k,n in zip(self.cells,_exposure(self.cells,self.total),strict=True):
            self.stats[k][1] += n
        if self.t:
            self.buffer.append((self.prev,word))
            self.edges.setdefault(self.prev,Counter())[word] += 1
            for j in range(self.width):
                self.flips[j] += ((self.prev^word)>>j)&1
        self.freq[word] += 1
        self.prev = word
        self.t += 1
        return (c+1)%109

    def disclose(self,bit,mass):
        self.extra = self.right if bit else self.extra-self.right
        self.remaining = mass
        self.prefix = 2*self.prefix+bit
        self.used += 1
        j = self.width-self.used
        if j:
            self.explicit = [row for row in self.explicit if ((row[0]>>j)&1)==bit]
            return -1
        self.used = 0
        word = self.prefix
        d = self.edges.get(self.prev,{}).get(word,0)
        expected = 1+self.extra+4096*(self.freq[word]+4*d)
        event = self.finish(word)
        if mass[self.ids.index(event)]!=expected or sum(mass)!=expected:
            raise ArithmeticError("Final word mass drift")
        return event


def _stats(readers):
    return np.array([r.stats for r in readers],dtype=np.uint32)


def counts(y):
    """Train the exposure and hit census on complete groups alone."""
    src = ''.join(map(str,_bits(y)))
    readers = [_Reader(w) for w in _WIDTHS]
    for r in readers:
        for i in range(0,len(src)-r.width+1,r.width):
            r.begin(pricing=False)
            r.finish(int(src[i:i+r.width],2))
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
    the unproposed cell, positive IDs are cell+1, and ID -1 marks zero-mass padding.
    """
    bits = _bits(y)
    tables = np.asarray(tables)
    if (tables.ndim!=3 or tables.shape[1:]!=(16,109) or not 1<=len(tables)<=140
            or tables.dtype!=np.uint16 or not ((tables>=128)&(tables<=32768)).all()):
        raise ValueError("Expected 1 to 140 bounded uint16 analogy tables")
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
