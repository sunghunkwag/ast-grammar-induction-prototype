"""Independent streaming verification by enumerating inverse lifting assignments."""
from functools import lru_cache
import json

import numpy as np

from judge.referee import _LOSS


def _bits(y):
    y = np.asarray(y)
    if y.ndim != 1 or not 1 <= len(y) <= 1600 or y.dtype.kind not in 'biu' or not ((y == 0) | (y == 1)).all():
        raise ValueError("Expected 1 to 1,600 bits")
    return y.astype(np.int64).tolist()


def _undo(c, d, choice, k):
    """Recover the raw pair for one output coordinate pair."""
    r = (d + k//2) % k - k//2
    shift = (0, 0, r//2, (-r)//2, 0, (-r)//2)[choice]
    a = (c - shift) % k
    b = (d + (0, a, a, a, -a, -a)[choice]) % k
    return a*k + b


@lru_cache(maxsize=3)
def _tables(w):
    if w not in (2, 3, 4):
        raise ValueError("Unknown width")
    k = 1 << w
    raw = np.array([[_undo(c, d, s, k) for c in range(k) for d in range(k)]
                    for s in range(6)], np.int64)
    if not (np.sort(raw, axis=1) == np.arange(k*k)).all():
        raise ArithmeticError("Incomplete inverse")
    # The inverse permutation places the (c,d) assignments in raw order.
    order = np.argsort(raw, axis=1)
    first = np.repeat(order, 6, axis=0)
    second = np.tile(order, (6, 1)).reshape(36, k, k)
    return first//k, first % k, second//k, second % k


def coordinates(y, w):
    """Return the four coordinates for each closed block and each ordinary rule."""
    x = np.array(_bits(y), np.int64)
    a, d, c, f = _tables(w)
    n = len(x) // (4*w)
    pairs = x[:n*4*w].reshape(n, 2, 2*w) @ (1 << np.arange(2*w-1, -1, -1))
    left, right = pairs.T
    index = np.arange(36)[:, None], a[:, left], a[:, right]
    return np.stack((c[index], f[index], d[:, left], d[:, right]), axis=2).transpose(1, 0, 2)


class _Stream:
    """Keep counts over closed roots and at most one prefix of raw observations."""

    def __init__(self, w, programs, cross=False):
        self.w = w
        self.k = 1 << w
        self.programs = list(programs)
        self.cross = cross
        self.a, self.d, self.c, self.f = [table[self.programs] for table in _tables(w)]
        self.b, self.e = (self.d, self.a) if cross else (self.a, self.d)
        self.p = np.arange(len(programs))
        self.coord = np.arange(4)
        self.z = np.arange(self.k)
        self.prev = np.zeros((len(programs), 4), np.int64)
        self.values = np.zeros((len(programs), 4, self.k), np.int64)
        self.changes = np.zeros_like(self.values)
        self.prefix = self.length = 0
        self.left = None
        self.cdf = None

    def _cumulative(self):
        """Sum assignments compatible with each next pair before reading its bits."""
        p = self.p
        diffs = (self.z - self.prev[:, :, None]) % self.k
        mass = 1 + self.values + np.take_along_axis(self.changes, diffs, axis=2)
        if self.left is None:
            # Sum C,F weights across every possible partner of A. The fourth
            # marginal integrates to one, and the third supplies D.
            paired = (mass[p[:, None, None], 0, self.c] *
                      mass[p[:, None, None], 1, self.f])
            weight = paired.sum(axis=2)[p[:, None], self.a] * mass[p[:, None], 2, self.d]
        else:
            # A and D are now determined. D cancels in the conditional ratio.
            a = self.a[:, self.left]
            index = p[:, None], a[:, None], self.b
            weight = (mass[p[:, None], 0, self.c[index]] *
                      mass[p[:, None], 1, self.f[index]] *
                      mass[p[:, None], 3, self.e])
        self.cdf = np.zeros((len(p), self.k*self.k+1), np.int64)
        np.cumsum(weight, axis=1, out=self.cdf[:, 1:])

    def forecast(self):
        if self.cdf is None:
            self._cumulative()
        span = 1 << (2*self.w - self.length)
        upper = (self.prefix + 1)*span
        one = self.cdf[:, upper] - self.cdf[:, upper-span//2]
        total = self.cdf[:, upper] - self.cdf[:, upper-span]
        return np.clip((65536*one + total//2)//total, 128, 65408)

    def disclose(self, bit):
        self.prefix = 2*self.prefix + bit
        self.length += 1
        if self.length < 2*self.w:
            return
        if self.left is None:
            self.left = self.prefix
        else:
            index = self.p, self.a[:, self.left], self.b[:, self.prefix]
            row = np.stack((self.c[index], self.f[index], self.d[:, self.left],
                            self.e[:, self.prefix]), axis=1)
            self.values[self.p[:, None], self.coord, row] += 1
            self.changes[self.p[:, None], self.coord, (row-self.prev) % self.k] += 1
            self.prev = row
            self.left = None
        self.cdf = None
        self.prefix = self.length = 0

    def save(self):
        return json.dumps([self.w, self.programs, self.cross, self.prev.tolist(),
                           self.values.tolist(), self.changes.tolist(),
                           self.prefix, self.length, self.left]).encode()

    @classmethod
    def restore(cls, raw):
        w, ids, cross, prev, vals, changes, prefix, length, left = json.loads(raw)
        stream = cls(w, ids, cross)
        stream.prev[:] = prev
        stream.values[:] = vals
        stream.changes[:] = changes
        stream.prefix, stream.length, stream.left = prefix, length, left
        return stream


def bank(y, cross=False):
    bits = _bits(y)
    result = np.empty((len(bits), 3, 36), np.int32)
    for i in range(3):
        stream = _Stream(i+2, range(36), cross)
        for tick, bit in enumerate(bits):
            result[tick, i] = stream.forecast()
            stream.disclose(bit)
    return result


def wake(y, law, at=648):
    bits = _bits(y)
    law = np.asarray(law)
    if (law.shape != (3,) or law.dtype.kind not in "iu" or not ((law >= 0) & (law < 36)).all()
            or not 0 <= at <= len(bits)):
        raise ValueError("Invalid restart")
    states = [_Stream(w, [j]) for w, j in enumerate(law.tolist(), 2)]
    out = np.empty((len(bits), 3), np.int32)
    for t, bit in enumerate(bits):
        if t == at:
            states = [_Stream.restore(model.save()) for model in states]
        for i, model in enumerate(states):
            out[t, i] = model.forecast()[0]
            model.disclose(bit)
    return out


def train(y):
    q = bank(y)
    costs = np.asarray(_LOSS)[np.where(np.asarray(y)[:, None, None], q, 65536-q)]
    return np.floor(costs*(1 << 20) + .5).astype(np.int64).sum(axis=0)


def _minimum(stats, ids):
    stats = np.asarray(stats)
    if stats.ndim != 3 or stats.shape[1:] != (3, 36) or stats.dtype.kind not in "iu":
        raise ValueError("Invalid historical price table")
    return np.array([[min(ids, key=row.__getitem__) for row in sample]
                     for sample in stats], np.int64)


def fit(stats):
    return _minimum(stats, range(36))


def transform(stats, laws, mode):
    rules = np.asarray(laws, np.int64)
    if mode == "cross":
        return rules.copy()
    if mode == "single":
        return rules - rules % 6
    if mode == "no_update":
        replace = np.array([0, 1, 1, 1, 4, 4], np.int64)
        return 6*replace[rules//6] + replace[rules % 6]
    if mode == "shallow":
        return _minimum(stats, range(0, 36, 6))
    if mode == "detail":
        return _minimum(stats, [0, 1, 4, 6, 7, 10, 24, 25, 28])
    raise ValueError("Unknown control")
