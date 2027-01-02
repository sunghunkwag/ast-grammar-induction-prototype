"""Independent bit-at-a-time check of the registered movement filter."""
import json

import numpy as np


def _bits(y):
    y = np.asarray(y)
    if (y.ndim != 1 or not 1 <= len(y) <= 1600 or y.dtype.kind not in 'biu'
            or not ((y == 0) | (y == 1)).all()):
        raise ValueError("Expected 1 to 1,600 bits")
    return y.astype(np.int64).tolist()


class _Counts:
    """One history, one symbol width. Only closed blocks enter the ledger."""

    def __init__(self, w):
        self.k = 1 << w
        self.table = np.zeros((2, 6, 16), np.int64)
        self.levels = np.zeros((4, self.k), np.int64)
        self.prev = [0]*4
        self.states = []

    def append(self, symbols):
        delta = [(a-b) % self.k for a, b in zip(symbols, self.prev, strict=True)]
        s = int(sum(self.k <= 4*d <= 3*self.k for d in delta) >= 2)
        for j, d in enumerate(delta):
            self.table[s, j, d] += 1
            self.levels[j, symbols[j]] += 1
        if self.states:
            self.table[self.states[-1], 4, s] += 1
        self.states.append(s)
        self.prev = list(symbols)

    def finish(self):
        seq = self.states[::2] + self.states[1::2]
        for a, b in zip(seq, seq[1:]):
            self.table[a, 5, b] += 1
        return self.table


def train(y):
    bits = _bits(y)
    tables = []
    for w in (2, 3, 4):
        counts = _Counts(w)
        block = []
        value = 0
        for i, b in enumerate(bits, 1):
            value = value*2 + b
            if i % w == 0:
                block.append(value)
                value = 0
            if len(block) == 4:
                counts.append(block)
                block = []
        tables.append(counts.finish())
    return np.stack(tables)


def _apportion(weights):
    """Integer largest remainders, resolving ties in original order."""
    n = weights.shape[-1]
    q, r = np.divmod((64-n)*weights, weights.sum(axis=-1, keepdims=True))
    order = np.argsort(-r, axis=-1, kind='stable')
    rank = np.argsort(order, axis=-1)
    return q + 1 + (rank < (64-n)-q.sum(axis=-1, keepdims=True))


def _learn(t, k):
    result = np.zeros((*t.shape[:-2], 5, 16), dtype=np.int64)
    result[..., :4, :k] = _apportion(t[..., :4, :k] + 1)
    result[..., 4, :2] = _apportion(t[..., 4, :2] + 1)
    return result


def fit(stats):
    t = np.asarray(stats, np.int64)
    if t.shape[-4:] != (3, 2, 6, 16) or (t < 0).any():
        raise ValueError("Training layout or counts")
    return np.stack([_learn(t[..., i, :, :, :], k) for i, k in enumerate((4, 8, 16))], axis=-4)


def transform(stats, laws, mode):
    out = laws.copy()
    for i, k in enumerate((4, 8, 16)):
        src = stats[..., i, :, :, :]
        dst = out[..., i, :, :, :]
        if mode == 'shuffled':
            dst[..., 4, :2] = _apportion(src[..., 5, :2]+1)
        elif mode == 'reset':
            blocks = src[..., 0, :k].sum(axis=-1)
            dst[..., 4, :2] = _apportion(blocks+1)[..., None, :]
        elif mode == 'pooled':
            dst[..., :4, :k] = _apportion(src[..., :4, :k].sum(axis=-3, keepdims=True)+1)
            dst[..., 4, :2] = 32
        elif mode == 'shared':
            dst[..., :4, :k] = _apportion(src[..., :4, :k].sum(axis=-2, keepdims=True)+1)
        elif mode != 'independent':
            raise ValueError("Unregistered transformation")
    return out


class _Stream:
    """Integrate a whole symbol, then bisect its CDF using only the known prefix."""

    def __init__(self, w, law, independent=False):
        self.w = w
        self.k = 1 << w
        self.law = law
        self.independent = independent
        self.prev = [0]*4
        self.block = []
        self.weights = np.full((len(law), 2, 4 if independent else 1), 512, np.int64)
        self.lo, self.hi = 0, self.k
        self.cdf = None

    def price(self):
        if self.cdf is None:
            j = len(self.block)
            prior = self.weights[:, :, j if self.independent else 0]
            mass = np.roll(self.law[:, :, j, :self.k], self.prev[j], axis=-1)
            absolute = (mass*prior[:, :, None]).sum(axis=1)
            self.cdf = np.empty((len(self.law), self.k+1), np.int64)
            self.cdf[:, 0] = 0
            np.cumsum(absolute, axis=1, out=self.cdf[:, 1:])
        end = self.cdf[:, self.hi]
        total = end - self.cdf[:, self.lo]
        right = end - self.cdf[:, (self.lo+self.hi)//2]
        # The smallest branch has at least 1/64 of the conditional mass.
        return (131072*right + total) // (2*total)

    def read(self, bit):
        mid = (self.lo+self.hi)//2
        if bit:
            self.lo = mid
        else:
            self.hi = mid
        if self.lo+1 != self.hi:
            return False
        j = len(self.block)
        d = (self.lo-self.prev[j]) % self.k
        self.weights[:, :, j if self.independent else 0] *= self.law[:, :, j, d]
        self.block.append(self.lo)
        self.lo, self.hi = 0, self.k
        self.cdf = None
        if len(self.block) < 4:
            return False
        denom = self.weights.sum(axis=1)
        numer = (self.weights*self.law[:, :, 4, 1, None]).sum(axis=1)*16
        high = (2*numer + denom) // (2*denom)
        self.weights[:, 0], self.weights[:, 1] = 1024-high, high
        self.prev, self.block = self.block, []
        return True

    def save(self):
        # Read-only laws are supplied on restore. Rebuild the CDF on demand.
        return json.dumps([self.prev, self.block, self.lo, self.hi, self.weights.tolist()]).encode()

    @classmethod
    def restore(cls, w, law, data):
        stream = cls(w, law)
        stream.prev, stream.block, stream.lo, stream.hi, weights = json.loads(data)
        stream.weights[:] = weights
        return stream


def _checked(laws):
    t = np.asarray(laws)
    if (t.ndim != 5 or t.shape[1:] != (3, 2, 5, 16) or not len(t) or
            t.dtype.kind not in 'iu' or (t < 0).any() or (t > 64).any() or
            not (t.sum(axis=-1) == 64).all()):
        raise ValueError("Law layout or row sum")
    for i, k in enumerate((4, 8, 16)):
        p = t[:, i]
        if ((p[:, :, :4, :k] == 0).any() or (p[:, :, 4, :2] == 0).any() or
                p[:, :, :4, k:].any() or p[:, :, 4, 2:].any()):
            raise ValueError("Emission or transition support")
    return t.astype(np.int64, copy=False)


def _paths(bits, laws, independent=False, at=None):
    result = np.empty((len(bits), len(laws), 3), np.int32)
    for j, w in enumerate((2, 3, 4)):
        stream = _Stream(w, laws[:, j], independent)
        for i, b in enumerate(bits):
            if i == at:
                data = stream.save()
                del stream
                stream = _Stream.restore(w, laws[:, j], data)
            result[i, :, j] = stream.price()
            stream.read(b)
    return result


def members(y, laws, mode='pulse'):
    if mode not in ('pulse', 'shuffled', 'independent', 'reset', 'pooled', 'shared'):
        raise ValueError("Unknown filter")
    return _paths(_bits(y), _checked(laws), mode == 'independent')


def wake(y, law, at=648):
    bits = _bits(y)
    if not 0 <= at < len(bits):
        raise ValueError("Wake needs a subsequent prediction")
    return _paths(bits, _checked(np.asarray(law)[None]), at=at)[:, 0]


def _refit(panel, counts):
    k = counts.k
    panel[0] = _learn(counts.table, k)
    movement = counts.table[:, :4, :k].sum(axis=0)
    panel[2, :, :4, :k] = _apportion(movement+1)
    panel[3, :, :4, :k] = _apportion(movement.sum(axis=0)+1)
    raw = _apportion(counts.levels+1)
    # Level uses absolute symbols. Undo the filter's later displacement shift.
    for j, z in enumerate(counts.prev):
        panel[4, :, j, :k] = np.roll(raw[j], -z)


def controls(y):
    bits = _bits(y)
    result = np.empty((len(bits), 5, 3), np.int32)
    for j, w in enumerate((2, 3, 4)):
        counts = _Counts(w)
        k = counts.k
        laws = np.zeros((5, 2, 5, 16), np.int64)
        low = np.array([1 << (k//2-min(d, k-d)) for d in range(k)], np.int64)
        laws[1, 0, :4, :k] = _apportion(low)
        laws[1, 1, :4, :k] = 64//k
        laws[1, :, 4, :2] = [[56, 8], [8, 56]]
        laws[2:, :, 4, :2] = 32
        stream = _Stream(w, laws)
        _refit(laws, counts)
        for i, b in enumerate(bits):
            result[i, :, j] = stream.price()
            if stream.read(b) and i+1 < len(bits):
                counts.append(stream.prev)
                _refit(laws, counts)
    return result
