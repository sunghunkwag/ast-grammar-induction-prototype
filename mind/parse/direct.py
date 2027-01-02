"""Independent Parse calculation by enumerating terminal assignments.

A tree labels each of the four atoms with one of four terminals. Collapse
trees with the same labels before weighting by any observations. With a
common denominator of 2**57 even the unconditional root fits in int64.
Likelihoods and posterior statistics use unbounded Python integers.
"""
from functools import lru_cache
import json

import numpy as np


def _bits(y):
    y = np.asarray(y)
    if y.ndim != 1 or len(y) > 1600 or not ((y == 0) | (y == 1)).all():
        raise ValueError("expected up to 1600 raw bits")
    return y.astype(np.int64).tolist()


def _clip(a, b):
    return min(63, max(1, (a + b // 2) // b))


class _History:
    """Deferred counts and a rolling raw prefix. Bit zero is most recent."""

    def __init__(self):
        self.t = self.history = self.delay = self.ref = 0
        self.errors = [0] * 33
        self.freq = [[0, 0] for _ in range(512)]

    def offer(self):
        r = self.t // 32 * 32
        if self.t == r:
            self.delay = min(range(1, 33), key=lambda d:
                             min(self.errors[d], r - self.errors[d]))
            self.ref = min(range(32, min(256, r - 16) + 1), default=0,
                           key=lambda d: ((self.history ^ (self.history >> d))
                                          & 65535).bit_count())
        for depth in range(9):
            zero, one = self.freq[(1 << depth) | (self.history % (1 << depth))]
            if depth:
                context = _clip(64 * one + 2 * context, zero + one + 2)
            else:
                context = _clip(64 * one + 32, zero + one + 1)
        e = self.errors[self.delay]
        if (self.history >> (self.delay - 1)) & 1:
            e = r - e
        lag = _clip(64 * e + 32, r + 1)
        repeat = 8 + 48 * ((self.history >> 31) & 1) if r else 32
        match = 8 + 48 * ((self.history >> (self.ref - 1)) & 1) if self.ref else 32
        return context, lag, repeat, match

    def see(self, bit):
        self.history = ((self.history << 1) | bit) & ((1 << 272) - 1)
        self.t += 1
        if self.t % 32 == 0:
            for d in range(1, 33):
                self.errors[d] += ((self.history ^ (self.history >> d))
                                   & 0xffffffff).bit_count()
            h = self.history
            for _ in range(32):
                b = h & 1
                h >>= 1
                for depth in range(9):
                    self.freq[(1 << depth) | (h % (1 << depth))][b] += 1


def terminals(y):
    state = _History()
    q = []
    for bit in _bits(y):
        q.append(state.offer())
        state.see(bit)
    return np.asarray(q, np.int64).reshape(-1, 4)


def _row(v, reserve=1):
    total = sum(v)
    pairs = [divmod((256 - reserve * len(v)) * w, total) for w in v]
    row = [a + reserve for a, _ in pairs]
    for i in sorted(range(len(row)), key=lambda j: -pairs[j][1])[:256 - sum(row)]:
        row[i] += 1
    return row


def seed():
    prior = np.zeros((4, 2, 16), np.int64)
    for i in range(4):
        prior[i, 0, :4*i+4] = _row([6, 6, 2, 2] + [5, 2, 2, 1] * i)
        prior[i, 1, :4*i+4] = _row([2, 2, 6, 6] + [1, 2, 2, 5] * i)
    return prior


def fit(stats):
    stats = np.asarray(stats, np.int64)
    out = np.zeros_like(stats)
    for src, dest in zip((stats + 1024 * seed()).reshape(-1, 8, 16),
                         out.reshape(-1, 8, 16)):
        for j, row in enumerate(src.tolist()):
            k = 4 * (1 + j // 2)
            dest[j, :k] = _row(row[:k])
    return out


def transform(maps, mode):
    out = np.array(maps, np.int64, copy=True, order="C")
    for rows in out.reshape(-1, 8, 16):
        for j, row in enumerate(rows):
            k = 4 * (1 + j // 2)
            if mode == "shuffle":
                row[4:k] = row[4:k].reshape(-1, 4)[:, ::-1].copy().ravel()
            elif mode == "uniform":
                row[:k] = _row([1] * k)
            elif mode == "flat" and k == 16:
                continue
            elif mode in ("leaf", "flat", "no_copy"):
                if mode == "no_copy":
                    row[2:4] = 0
                else:
                    row[4:] = 0
                row[:k] = _row(row[:k].tolist(), 0)
            else:
                raise ValueError(mode)
    return out


@lru_cache(maxsize=1)
def _trees():
    """Enumerate all 176,520 unmerged typed parses once under the seed."""
    prior = seed().tolist()

    @lru_cache(None)
    def expand(n, t):
        trees = []
        for a, w in enumerate(prior[n-1][t][:4*n]):
            node = ((n - 1) * 2 + t) * 16 + a
            if a < 4:
                trees.append((a * (4**n - 1) // 3, w * 256**(2*n-2), (node,)))
            else:
                j, code = divmod(a, 4)
                for l, u, left in expand(j, code // 2):
                    for r, v, right in expand(n-j, code % 2):
                        trees.append((l * 4**(n-j) + r, w*u*v, (node,) + left + right))
        return trees

    mass = [0] * 256
    uses = [[0] * 256 for _ in range(128)]
    for t in (0, 1):
        for seq, weight, actions in expand(4, t):
            mass[seq] += weight
            for a in actions:
                uses[a][seq] += weight
    expand.cache_clear()
    return mass, [[(i, x) for i, x in enumerate(row) if x] for row in uses]


def _posterior(atoms):
    mass, uses = _trees()
    p = [1]
    for atom in atoms:
        p = [u * v for u in p for v in atom]
    z = sum(a * b for a, b in zip(mass, p))
    values = [(65536 * sum(w * p[i] for i, w in row) + z // 2) // z for row in uses]
    return np.asarray(values, np.int64).reshape(4, 2, 16)


def counts(y):
    bits = np.asarray(_bits(y), np.int64)
    q = terminals(bits)
    like = np.where(bits[:, None], q, 64 - q)
    blocks = like[:32*(len(bits)//32)].reshape(-1, 4, 8, 4).prod(axis=2)
    return np.asarray([_posterior(root) for root in blocks.tolist()],
                      np.int64).reshape(-1, 4, 2, 16)


def _compile(rule):
    """Collect root mass for all terminal prefixes of lengths 1 through 4."""
    spans = {}
    for n in range(1, 5):
        for t in (0, 1):
            row = rule[n-1, t]
            dist = np.zeros(4**n, np.int64)
            dist[::(4**n-1)//3] = row[:4] * 256**(2*n-2)
            for a in range(4, 4*n):
                j, pair = divmod(a, 4)
                prod = np.multiply.outer(spans[j, pair//2], spans[n-j, pair%2])
                dist += row[a] * prod.ravel()
            spans[n, t] = dist
    root = spans[4, 0] + spans[4, 1]
    if root.sum() != 1 << 57 or np.any(root < 0):
        raise ValueError("invalid grammar")
    return [root.reshape(4**i, 4, -1).sum(axis=2).tolist() for i in range(4)]


def _weights(prefix, table):
    a = b = c = d = 0
    for p, (u, v, w, x) in zip(prefix, table):
        a += p * u
        b += p * v
        c += p * w
        d += p * x
    return a, b, c, d


def _block(rows, bits, grammar, out):
    prefix = [1]
    for t, (u, v, w, x) in enumerate(rows):
        if t % 8 == 0:
            a, b, c, d = _weights(prefix, grammar[t//8])
            U = V = W = X = 1
        z = a + b + c + d
        out.append(((a*u + b*v + c*w + d*x) * 1024 + z//2) // z)
        if not bits[t]:
            u, v, w, x = 64-u, 64-v, 64-w, 64-x
        a, b, c, d = a*u, b*v, c*w, d*x
        if t < 24:
            U, V, W, X = U*u, V*v, W*w, X*x
            if t % 8 == 7:
                prefix = [p * l for p in prefix for l in (U, V, W, X)]
    return a + b + c + d


def members(y, maps, details=False):
    bits = _bits(y)
    rows = terminals(bits).tolist()
    blocks = [(rows[t:t+32], bits[t:t+32]) for t in range(0, len(bits), 32)]
    maps = np.asarray(maps, np.int64).reshape(-1, 4, 2, 16)
    codes = np.empty((len(bits), len(maps)), np.int32)
    nums = np.empty((len(bits)//32, len(maps)), object)
    for k, rule in enumerate(maps):
        grammar = _compile(rule)
        out = []
        for i, (q, actual) in enumerate(blocks):
            p = _block(q, actual, grammar, out)
            if details and len(actual) == 32:
                nums[i, k] = p
        codes[:, k] = out
    return (codes, nums) if details else codes


def replay(y):
    bits = _bits(y)
    rows = terminals(bits).tolist()
    stats = np.zeros((4, 2, 16), np.int64)
    closed = counts(bits)
    out = []
    for t in range(0, len(bits), 32):
        _block(rows[t:t+32], bits[t:t+32], _compile(fit(stats)), out)
        if t + 32 <= len(bits):
            stats += closed[t//32]
    return np.asarray(out, np.int32)


def wake(y, rule, at=648):
    """Save and restore the online state without replaying previous bits."""
    history = _History()
    grammar = _compile(np.asarray(rule, np.int64))
    prefix, weights, atom = [], [], []
    out = []
    for t, bit in enumerate(_bits(y)):
        if t == at:
            blob = json.dumps([vars(history), prefix, weights, atom]).encode()
            state, prefix, weights, atom = json.loads(blob)
            history = _History()
            vars(history).update(state)
        if t % 32 == 0:
            prefix = [1]
        if t % 8 == 0:
            weights = _weights(prefix, grammar[(t//8) % 4])
            atom = [1] * 4
        q = history.offer()
        z = sum(weights)
        num = sum(a * b for a, b in zip(q, weights))
        out.append((1024 * num + z//2) // z)
        history.see(bit)
        for i in range(4):
            atom[i] *= q[i] if bit else 64 - q[i]
        weights = [w * (p if bit else 64-p) for w, p in zip(weights, q)]
        if t % 8 == 7 and t % 32 != 31:
            prefix = [u * v for u in prefix for v in atom]
    return np.asarray(out, np.int32)
