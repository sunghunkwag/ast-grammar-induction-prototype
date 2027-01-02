"""Sequential sparse dictionary replay of the external novelty experiment."""
from copy import deepcopy

import numpy as np

from judge.referee import _LOSS


_WIDTHS = range(2, 18)
_WAKE = 81 * 8
_TARIFF = np.asarray(_LOSS)
_ROUTES = (
    ((0, 0),),
    ((0, 1), (1, 0), (2, 0)),
    ((0, 1), (1, 0), (2, 1)),
    ((0, 1), (1, 1), (3, 0)),
    ((0, 1), (1, 1), (3, 1)),
)


def _bits(y):
    y = np.asarray(y)
    if (y.ndim != 1 or not 1 <= y.size <= 1600 or y.dtype.kind not in "biuf"
            or not np.all((y == 0) | (y == 1))):
        raise ValueError("Expected 1 to 1600 raw bits")
    return y.astype(np.int64).tolist()


class _Reader:
    """Store only visited words. Infer unseen mass by subtracting their tokens."""
    def __init__(self, width):
        self.width = width
        self.steps = 0
        self.entries = {}  # word -> (number of occurrences, last group index)
        self.previous = self.flags = self.last_event = self.repeated = 0
        self.flips = [0] * width
        self.decisions = {}
        self.used = 0

    def event(self, x):
        if x not in self.entries:
            return 0
        count, last = self.entries[x]
        age = self.steps - last
        if age == 1:
            return 1
        if age <= 4:
            return 2
        return 3 if count > 1 else 4

    def context(self):
        n = self.flags.bit_count()
        b = (n > 0) + (n >= 2) + (n >= 4)
        f = 0 < len(self.entries) <= 2 * self.repeated
        return 8*b + 2*min(self.last_event, 3) + f

    def finish(self, x, totals):
        leaf, ctx = self.event(x), self.context()
        a,b,c,d,e = totals
        free = (a and b+c+d+e, (b+c) and d+e, b and c, d and e)
        for node, side in _ROUTES[leaf]:
            if free[node]:
                key = ctx, node, side
                self.decisions[key] = self.decisions.get(key, 0) + 1
        if self.steps:
            diff = self.previous ^ x
            for j in range(self.width):
                self.flips[j] += (diff >> j) & 1
        freq = self.entries[x][0] if leaf else 0
        self.repeated += freq == 1
        self.entries[x] = freq + 1, self.steps
        self.flags = ((self.flags << 1) | (leaf == 0)) & 255
        self.previous, self.last_event = x, leaf
        self.steps += 1
        return leaf

    def begin(self):
        self.prefix = 0
        self.extra = 1 << 20
        self.denom = 2 * max(1, self.steps)
        self.num = [self.denom-2*c-1 if (self.previous >> j) & 1 else 2*c+1
                    for j,c in enumerate(self.flips)]
        self.candidates = []
        self.total = [(1 << self.width) + self.extra, 0, 0, 0, 0]
        for x in self.entries:
            leaf = self.event(x)
            count = self.extra
            for j in reversed(range(self.width)):
                one = (count*self.num[j] + self.denom//2) // self.denom
                count = one if (x >> j) & 1 else count - one
            weight = 1 + count
            self.candidates.append((x, leaf, weight))
            self.total[leaf] += weight
            self.total[0] -= weight
        self.remaining = self.total.copy()

    def choices(self):
        if self.used == 0:
            self.begin()
        j = self.width - self.used - 1
        self.right = (self.extra*self.num[j] + self.denom//2) // self.denom
        one = [(1 << j) + self.right, 0, 0, 0, 0]
        for x, leaf, weight in self.candidates:
            if (x >> j) & 1:
                one[leaf] += weight
                one[0] -= weight
        zero = [a-b for a,b in zip(self.remaining, one, strict=True)]
        if min(zero + one) < 0 or not sum(zero) or not sum(one):
            raise ArithmeticError("Invalid prefix partition")
        return zero, one

    def disclose(self, bit, mass):
        self.prefix = 2*self.prefix + bit
        self.used += 1
        self.extra = self.right if bit else self.extra - self.right
        self.remaining = mass
        if self.used == self.width:
            self.used = 0
            if mass[self.event(self.prefix)] != self.extra + 1 or sum(mass) != self.extra + 1:
                raise ArithmeticError("Invalid complete word mass")
            return self.finish(self.prefix, self.total)
        shift = self.width - self.used
        self.candidates = [row for row in self.candidates if row[0] >> shift == self.prefix]
        return -1


def _ledger(readers):
    out = np.zeros((16,32,4,2), dtype=np.uint16)
    for i, reader in enumerate(readers):
        for key, value in reader.decisions.items():
            out[i][key] = value
    return out


def counts(y):
    """Recompute training counts using dictionary cardinalities alone."""
    bits = ''.join(map(str, _bits(y)))
    readers = [_Reader(w) for w in _WIDTHS]
    for r in readers:
        w = r.width
        for start in range(0, len(bits)-w+1, w):
            totals = [(1 << w) - len(r.entries), 0, 0, 0, 0]
            for x in r.entries:
                totals[r.event(x)] += 1
            r.finish(int(bits[start:start+w], 2), totals)
    return _ledger(readers)


def _priors(tables, ctx, total):
    """Split mass along the event tree, forcing every one-sided branch."""
    q = tables[:, np.arange(16), ctx, :] / 256
    a,b,c,d,e = total.T > 0
    left = np.column_stack((a, b|c, b, d))
    right = np.column_stack((b|c|d|e, d|e, c, e))
    p = np.where(left & right, q, left)
    novel, recent, last, repeat = np.moveaxis(p, 2, 0)
    young = (1 - novel) * recent
    old = (1 - novel) * (1 - recent)
    return np.stack([novel, young*last, young*(1-last), old*repeat, old*(1-repeat)], axis=2)


class _State:
    def __init__(self, n):
        self.t = 0
        self.readers = [_Reader(w) for w in _WIDTHS]
        self.cost = np.zeros((n,16))

    def read(self, tables):
        branches = [r.choices() for r in self.readers]
        matches = np.asarray(branches, dtype=np.int64)
        totals = np.asarray([r.total for r in self.readers], dtype=np.int64)
        ctx = np.asarray([r.context() for r in self.readers], dtype=np.int64)
        priors = _priors(tables, ctx, totals)
        mass = np.zeros((*self.cost.shape, 2))
        for leaf in range(5):
            denom = np.maximum(totals[:,leaf,None], 1)
            mass += priors[:,:,leaf,None] * matches[:,:,leaf] / denom
        prob = mass[:,:,1] / (mass[:,:,0] + mass[:,:,1])
        members = np.ascontiguousarray(np.floor(65536 * prob + .5).clip(1,65535), dtype=np.int32)
        log_mass = -4.0 - self.cost
        weights = np.exp2(log_mass - log_mass.max(axis=1, keepdims=True))
        mean = (members * weights).sum(axis=1) / weights.sum(axis=1)
        codes = np.floor(mean + .5).clip(1,65535).astype(np.int32)
        return members, codes, branches, ctx, totals

    def disclose(self, bit, members, branches):
        self.cost += _TARIFF[members if bit else 65536-members]
        self.t += 1
        return [r.disclose(bit, choices[bit]) for r, choices in zip(self.readers, branches, strict=True)]


def _segment(state, bits, tables):
    n, k = len(bits), len(tables)
    members = np.empty((n,k,16), dtype=np.int32)
    codes = np.empty((n,k), dtype=np.int32)
    ctx = np.empty((n,16), dtype=np.int64)
    event = np.empty_like(ctx)
    total = np.empty((n,16,5), dtype=np.int64)
    match = np.empty_like(total)
    for i, bit in enumerate(bits):
        members[i], codes[i], branches, ctx[i], total[i] = state.read(tables)
        match[i] = [b[bit] for b in branches]
        event[i] = state.disclose(bit, members[i], branches)
    return dict(codes=codes, members=members, events=event, match=match, total=total, context=ctx)


def replay(y, tables):
    """Replay from empty histories, checking a copied wake after bit 648.

    For each width the groups tuple contains events, observed token mass,
    full leaf mass and context. A final partial group has event -1.
    """
    bits = _bits(y)
    tables = np.asarray(tables)
    if (tables.ndim != 4 or not 1 <= len(tables) <= 140 or tables.shape[1:] != (16,32,4)
            or tables.dtype != np.uint8 or not np.all(tables > 0)):
        raise ValueError("Expected 1 to 140 positive uint8 event tables")
    state = _State(len(tables))
    out = _segment(state, bits[:_WAKE], tables)
    if len(bits) > _WAKE:
        restored = deepcopy(state)
        rest = _segment(state, bits[_WAKE:], tables)
        repeat = _segment(restored, bits[_WAKE:], tables)
        for key, value in rest.items():
            if not np.array_equal(value, repeat[key]):
                raise ArithmeticError(f"Wake changed {key}")
            out[key] = np.concatenate((out[key], value))
        if (restored.t != state.t or not np.array_equal(state.cost, restored.cost) or
                any(vars(a) != vars(b) for a,b in zip(state.readers, restored.readers, strict=True))):
            raise ArithmeticError("Wake changed final state")
    groups = []
    for i,w in enumerate(_WIDTHS):
        end = np.minimum(np.arange(0,len(bits),w)+w, len(bits)) - 1
        groups.append(tuple(out[key][end,i].copy() for key in ("events","match","total","context")))
    return dict(codes=out["codes"], members=out["members"], counts=_ledger(state.readers), groups=groups)
