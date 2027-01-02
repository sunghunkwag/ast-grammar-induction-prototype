"""Chronological sparse-graph replay independent of the batched scoring kernel."""
from collections import Counter
from copy import deepcopy

import numpy as np

from judge.referee import _LOSS


_WIDTHS = range(2, 18)
_WAKE = 81 * 8
_TARIFF = np.asarray(_LOSS)


def _bits(y):
    y = np.asarray(y)
    if (y.ndim != 1 or not 1 <= y.size <= 1600 or y.dtype.kind not in "biuf"
            or not np.all((y == 0) | (y == 1))):
        raise ValueError("Expected 1 to 1600 raw bits")
    return y.astype(np.int64).tolist()


def _peers(x, outgoing):
    """Each other source contributes its common successors except the candidate."""
    votes = Counter()
    neighbors = outgoing.get(x, {})
    if neighbors:
        for u,targets in outgoing.items():
            if u != x:
                shared = len(neighbors.keys() & targets.keys())
                if shared:
                    for y in targets:
                        weight = shared - (y in neighbors)
                        if weight:
                            votes[y] += weight
    return votes


def _winners(mass, totals):
    """Keep exact ties in the ratios without floating-point comparisons."""
    best = [0]
    for k in range(1,5):
        j = best[0]
        gap = mass[k]*totals[j] - mass[j]*totals[k]
        if gap > 0:
            best = [k]
        elif gap == 0:
            best.append(k)
    return best


class _Reader:
    """One graph and bit predictor at a single width, advanced only on disclosure."""
    def __init__(self, width):
        self.width = width
        self.steps = self.used = 0
        self.previous = self.repeated = 0
        self.flips = [0]*width
        self.frequency = Counter()
        self.outgoing = {}
        self.incoming = {}
        self.credits = [[0]*5 for _ in range(16)]

    def begin(self):
        x = self.previous
        direct = self.outgoing.get(x, {})
        reverse = self.incoming.get(x, {})
        peers = _peers(x, self.outgoing)
        self.peer_total = sum(peers.values())
        degree = sum(direct.values())
        b = (degree >= 1) + (degree >= 2) + (degree >= 5)
        self.context = 4*b + 2*self.repeated + (len(reverse) >= 2)
        f = self.frequency
        self.structural = (f, direct or f, reverse or f, peers or f)
        self.prefix = 0
        self.extra = 1 << 20
        self.denom = 2 * max(1,self.steps)
        self.num = [self.denom-2*c-1 if (x >> j) & 1 else 2*c+1
                    for j,c in enumerate(self.flips)]
        base = (1 << self.width) + self.extra
        self.total = [base] + [sum(row.values()) or base for row in self.structural]
        self.remaining = self.total.copy()

    def _one(self, j, extra):
        return (extra*self.num[j] + self.denom//2) // self.denom

    def choices(self):
        if not self.used:
            self.begin()
        j = self.width - self.used - 1
        self.right = self._one(j,self.extra)
        prefix = 2*self.prefix+1
        base = (1 << j) + self.right
        one = [base] + [sum(v for x,v in row.items() if x >> j == prefix)
                        if row else base for row in self.structural]
        zero = [a-b for a,b in zip(self.remaining,one,strict=True)]
        if min(zero + one) < 0 or not min(one[0],zero[0]):
            raise ArithmeticError("Invalid graph partition")
        return zero, one

    def finish(self, y, mass):
        x = self.previous
        event = 0 if y not in self.frequency else 1 + (y in self.outgoing.get(x,{}))
        best = _winners(mass,self.total)
        for k in best:
            self.credits[self.context][k] += 60//len(best)
        if self.steps:
            self.outgoing.setdefault(x,Counter())[y] += 1
            self.incoming.setdefault(y,Counter())[x] += 1
            for j in range(self.width):
                self.flips[j] += ((x ^ y) >> j) & 1
        self.repeated = int(event == 2)
        self.frequency[y] += 1
        self.previous = y
        self.steps += 1
        return event

    def disclose(self, bit, mass):
        self.prefix = 2*self.prefix + bit
        self.used += 1
        self.extra = self.right if bit else self.extra - self.right
        self.remaining = mass
        if self.used < self.width:
            return -1
        self.used = 0
        if mass != self.votes(self.prefix,self.extra+1):
            raise ArithmeticError("Inconsistent complete word votes")
        return self.finish(self.prefix,mass)

    def votes(self, y, base):
        return [base] + [row.get(y,0) if row else base for row in self.structural]


def _ledger(readers):
    return np.array([reader.credits for reader in readers],dtype=np.uint16)


def counts(y):
    """Refit on whole observations, ignoring trailing partial groups."""
    bits = ''.join(map(str,_bits(y)))
    readers = [_Reader(w) for w in _WIDTHS]
    for r in readers:
        w = r.width
        for start in range(0,len(bits)-w+1,w):
            r.begin()
            word = int(bits[start:start+w],2)
            extra = 1 << 20
            for j in reversed(range(w)):
                one = r._one(j,extra)
                extra = one if (word >> j) & 1 else extra-one
            r.finish(word,r.votes(word,extra+1))
    return _ledger(readers)


class _State:
    def __init__(self, n):
        self.t = 0
        self.readers = [_Reader(w) for w in _WIDTHS]
        self.cost = np.zeros((n,16))

    def read(self, tables):
        branches = [r.choices() for r in self.readers]
        matches = np.asarray(branches,dtype=np.int64)
        totals = np.asarray([r.total for r in self.readers],dtype=np.int64)
        ctx = np.asarray([r.context for r in self.readers],dtype=np.int64)
        priors = tables[:, np.arange(16), ctx, :]
        mass = np.zeros((*self.cost.shape, 2))
        for k in range(5):
            mass += priors[:,:,k,None] * matches[:,:,k] / totals[:,k,None]
        prob = mass[:,:,1] / (mass[:,:,0] + mass[:,:,1])
        members = np.ascontiguousarray(np.floor(65536 * prob + .5).clip(1,65535),dtype=np.int32)
        log_mass = -4.0 - self.cost
        weights = np.exp2(log_mass - log_mass.max(axis=1,keepdims=True))
        mean = (members * weights).sum(axis=1) / weights.sum(axis=1)
        codes = np.floor(mean + .5).clip(1,65535).astype(np.int32)
        return members, codes, branches, ctx, totals

    def disclose(self, bit, members, branches):
        self.cost += _TARIFF[members if bit else 65536-members]
        self.t += 1
        return [r.disclose(bit,choices[bit]) for r,choices in zip(self.readers,branches,strict=True)]


def _segment(state, bits, tables):
    n,k = len(bits),len(tables)
    members = np.empty((n,k,16),dtype=np.int32)
    codes = np.empty((n,k),dtype=np.int32)
    ctx = np.empty((n,16),dtype=np.int64)
    event = np.empty_like(ctx)
    peers = np.empty_like(ctx)
    available = np.empty_like(ctx)
    total = np.empty((n,16,5),dtype=np.int64)
    match = np.empty_like(total)
    for i,bit in enumerate(bits):
        members[i],codes[i],branches,ctx[i],total[i] = state.read(tables)
        match[i] = [b[bit] for b in branches]
        available[i] = [r.peer_total for r in state.readers]
        peers[i] = np.where(available[i],match[i,:,4],0)
        event[i] = state.disclose(bit,members[i],branches)
    return dict(codes=codes,members=members,events=event,match=match,total=total,context=ctx,peers=peers,available=available)


def replay(y, tables):
    """Replay from empty state, copying after bit 648 for a second continuation.

    Each width yields events (new value 0, new link 1, repeated link 2, tail -1),
    observed matching and total masses after fallback, context, and raw peer
    votes for the observed prefix before fallback. peer_totals holds the
    number of raw votes for all candidates at the same group boundaries.
    """
    bits = _bits(y)
    tables = np.asarray(tables)
    if (tables.ndim != 4 or not 1 <= len(tables) <= 140 or tables.shape[1:] != (16,16,5)
            or tables.dtype != np.uint16 or not np.all(tables > 0)
            or not np.all(tables.sum(axis=-1) == 4096)):
        raise ValueError("Expected 1 to 140 positive uint16 graph tables summing to 4096")
    state = _State(len(tables))
    out = _segment(state,bits[:_WAKE],tables)
    if len(bits) > _WAKE:
        restored = deepcopy(state)
        rest = _segment(state,bits[_WAKE:],tables)
        repeat = _segment(restored,bits[_WAKE:],tables)
        for key,value in rest.items():
            if not np.array_equal(value,repeat[key]):
                raise ArithmeticError(f"Wake changed {key}")
            out[key] = np.concatenate((out[key],value))
        if (restored.t != state.t or not np.array_equal(state.cost,restored.cost) or
                any(vars(a) != vars(b) for a,b in zip(state.readers,restored.readers,strict=True))):
            raise ArithmeticError("Wake changed final state")
    groups,peer_totals = [],[]
    for i,w in enumerate(_WIDTHS):
        end = np.minimum(np.arange(0,len(bits),w)+w,len(bits))-1
        peer_totals.append(out['available'][end,i].copy())
        groups.append(tuple(out[key][end,i].copy() for key in ("events","match","total","context","peers")))
    return dict(codes=out["codes"],members=out["members"],counts=_ledger(state.readers),groups=groups,
                peer_totals=peer_totals)
