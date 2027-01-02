"""Exact private forecasts and one-step grammar fitting for the Parse screen."""
from functools import lru_cache
from math import prod

import numpy as np

from hiring.controls import check


def _bits(y):
    a = np.asarray(y)
    check(a.ndim == 1 and 1 <= len(a) <= 1600 and a.dtype.kind in "biu"
          and ((a == 0) | (a == 1)).all(), "Expected a bounded raw bit fragment")
    return bytes(a.astype(np.uint8, copy=False))


def _prob(num, den):
    return max(1, min(63, (num + den // 2) // den))


@lru_cache(maxsize=16)
def _terminals(y):
    # The context and delay statistics are frozen at every root boundary.
    src = bytes(32) + y
    seen, ones = [0]*512, [0]*512
    errors = [0]*32
    ctx = 0
    table = []
    for r in range(0, len(y), 32):
        d = min(range(32), key=lambda i: min(errors[i], r-errors[i])) + 1
        change = 64*errors[d-1] + 32
        ref = None
        if r >= 48:
            key = int.from_bytes(y[r-16:r], "big")
            ref = min(range(r-32, max(16, r-256)-1, -1),
                      key=lambda i: (key ^ int.from_bytes(y[i-16:i], "big")).bit_count())
        contexts = []
        for i in range(r, min(r+32, len(y))):
            q = _prob(64*ones[1] + 32, r+1)
            for depth in range(1, 9):
                idx = (1 << depth) | (ctx & ((1 << depth)-1))
                q = _prob(64*ones[idx] + 2*q, seen[idx]+2)
            lag = _prob(64*(r+1)-change if src[i+32-d] else change, r+1)
            repeat = 8 + 48*y[i-32] if r else 32
            match = 8 + 48*y[ref+i-r] if ref is not None else 32
            table.append((q, lag, repeat, match))
            contexts.append(ctx)
            ctx = (ctx*2 + y[i]) & 255
        if len(contexts) == 32:
            for i, old in enumerate(contexts, r):
                for depth in range(9):
                    idx = (1 << depth) | (old & ((1 << depth)-1))
                    seen[idx] += 1
                    ones[idx] += y[i]
                for k in range(32):
                    errors[k] += y[i] ^ src[i+31-k]
    return tuple(table)


def terminals(y):
    return np.array(_terminals(_bits(y)), dtype=np.int64)


def _apportion(v, reserve=True):
    """Allocate rows with stable first-index ties. Zero entries remain inert."""
    units = (v > 0).astype(np.int64) if reserve else np.zeros_like(v)
    total = v.sum(axis=-1, keepdims=True)
    check((total > 0).all(), "Empty production row")
    q, rem = np.divmod(v * (256-units.sum(axis=-1, keepdims=True)), total)
    q += units
    order = np.argsort(-rem, axis=-1, kind="stable")
    ranks = np.argsort(order, axis=-1)
    return q + (ranks < 256-q.sum(axis=-1, keepdims=True))


def seed():
    prior = np.zeros((4, 2, 16), np.int64)
    for i in range(4):
        prior[i, 0, :4*i+4] = [6, 6, 2, 2] + [5, 2, 2, 1]*i
        prior[i, 1, :4*i+4] = [2, 2, 6, 6] + [1, 2, 2, 5]*i
    return _apportion(prior)


def _bank(a, limit):
    a = np.asarray(a)
    check(a.ndim == 4 and a.shape[1:] == (4, 2, 16) and 1 <= len(a) <= 1024
          and a.dtype.kind in "iu" and (a >= 0).all() and (a <= limit).all()
          and all((a[:, i, :, 4*i+4:] == 0).all() for i in range(3)),
          "Invalid production bank")
    return a.astype(np.int64, copy=False)


def fit(stats):
    return _apportion(_bank(stats, 1 << 48) + 1024*seed())


def _validate(maps):
    a = _bank(maps, 256)
    check((a.sum(axis=-1) == 256).all(), "Unnormalized grammar")
    return a


def transform(maps, mode):
    a = _validate(maps).copy()
    if mode == "shuffle":
        for i in range(4, 16, 4):
            a[..., i:i+4] = a[..., i:i+4][..., ::-1].copy()
        return a
    if mode == "uniform":
        return _apportion(np.broadcast_to((seed() > 0).astype(np.int64), a.shape))
    if mode in ("flat", "leaf"):
        a[:, :3 if mode == "flat" else 4, :, 4:] = 0
    elif mode == "no_copy":
        a[..., 2:4] = 0
    else:
        raise ValueError("Unknown grammar control")
    return _apportion(a, reserve=False)


# The chart cell for [i,i+n) uses denominator 256**(2*n-1) times 64 per
# disclosed bit. A terminal takes one action, so its mass needs 2*n-2
# padding factors. Never expose a partial root to the training statistic.
@lru_cache(maxsize=16)
def _roots(y):
    table = _terminals(y)
    roots = []
    for r in range(0, len(y), 32):
        ticks = list(zip(table[r:r+32], y[r:r+32]))
        atoms = [ticks[j:j+8] for j in range(0, 32, 8)]
        emissions = [tuple(prod(q[k] if bit else 64-q[k] for q, bit in atom)
                           for k in range(4)) for atom in atoms]
        span = {}
        for i in range(4):
            mass = (1, 1, 1, 1)
            span[i, 0] = mass
            for n in range(1, 5-i):
                mass = tuple(a*b for a, b in zip(mass, emissions[i+n-1]))
                span[i, n] = mass
        roots.append((atoms, span))
    return roots


def _chart(span, grammar, predict=False, size=4):
    """Inside masses and optionally the four active-terminal coefficients.

    Each prefix entry holds a linear form for the next atom. Four unsigned
    integer coefficients share a Python integer in 256-bit lanes. Their sum
    never exceeds 2**249 even including both root types, so scalar multiply
    and addition preserve each lane exactly. No suffix enters a prefix form.
    """
    inside, prefix = {}, {}
    for n in range(1, size+1):
        for i in range(size+1-n):
            for t, w in enumerate(grammar[n-1]):
                x = (sum(a*b for a, b in zip(w, span[i, n])) << (16*(n-1)))
                if predict:
                    c = [sum((a*b) << (256*k) for k, (a, b) in enumerate(
                        zip(w, span[i, j]))) << (16*(n-1)) for j in range(n)]
                for j in range(1, n):
                    u, v, p, q = w[4*j:4*j+4]
                    left, right = (i, j), (i+j, n-j)
                    l0, l1 = inside[left]
                    r0, r1 = inside[right]
                    a, b = l0*u + l1*p, l0*v + l1*q
                    x += a*r0 + b*r1
                    if predict:
                        # For a left prefix the right child has unit mass.
                        # For a right prefix only the completed left child enters.
                        f, g = prefix[left]
                        for k in range(j):
                            c[k] += ((u+v)*f[k] + (p+q)*g[k]) << (16*(n-j)-8)
                        f, g = prefix[right]
                        for k in range(n-j):
                            c[j+k] += a*f[k] + b*g[k]
                inside.setdefault((i, n), []).append(x)
                if predict:
                    prefix.setdefault((i, n), []).append(c)
    return inside, prefix


def _posterior(span, grammar, size=4):
    """Differentiate the root sum with respect to every production mass."""
    inside, _ = _chart(span, grammar, size=size)
    outside = {key: [0, 0] for key in inside}
    outside[0, size] = [1, 1]
    uses = [[[0]*16 for _ in range(2)] for _ in range(4)]
    for n in range(size, 0, -1):
        for i in range(size+1-n):
            for t, w in enumerate(grammar[n-1]):
                o = outside[i, n][t]
                row = uses[n-1][t]
                for k, mass in enumerate(span[i, n]):
                    row[k] += (o*w[k]*mass) << (16*(n-1))
                for j in range(1, n):
                    left, right = (i, j), (i+j, n-j)
                    for k in range(4*j, 4*j+4):
                        a, b = (k//2) % 2, k % 2
                        l, r = inside[left][a], inside[right][b]
                        scale = o*w[k]
                        row[k] += scale*l*r
                        outside[left][a] += scale*r
                        outside[right][b] += scale*l
    den = sum(inside[0, size])
    return np.array([[[(v*65536 + den//2)//den for v in row]
                      for row in pair] for pair in uses], np.int64)


def counts(y):
    y = _bits(y)
    grammar = seed().tolist()
    return np.asarray([_posterior(span, grammar) for _, span in _roots(y)[:len(y)//32]],
                      np.int64).reshape(-1, 4, 2, 16)


def _issue(root, grammar):
    atoms, span = root
    inside, prefix = _chart(span, grammar, predict=True)
    f, g = prefix[0, 4]
    codes = []
    for atom, l, r in zip(atoms, f, g):
        a, b, c, d = (((l+r) >> (k*256)) & ((1 << 256)-1) for k in range(4))
        for (p, q, u, v), bit in atom:
            den = a+b+c+d
            w, x, y, z = a*p, b*q, c*u, d*v
            codes.append((((w+x+y+z) << 10) + den//2)//den)
            if bit:
                a, b, c, d = w, x, y, z
            else:
                a, b, c, d = (a << 6)-w, (b << 6)-x, (c << 6)-y, (d << 6)-z
    return codes, sum(inside[0, 4])


def members(y, maps, details=False):
    """Return wire codes and optionally complete-root numerators over 2**249."""
    y = _bits(y)
    bank, inverse = np.unique(_validate(maps), axis=0, return_inverse=True)
    roots = _roots(y)
    out = np.empty((len(y), len(bank)), np.int32)
    likelihoods = np.empty((len(y)//32, len(bank)), object)
    for p, grammar in enumerate(bank.tolist()):
        for r, root in enumerate(roots):
            q, mass = _issue(root, grammar)
            out[32*r:32*r+len(q), p] = q
            if r < len(likelihoods):
                likelihoods[r, p] = mass
    out = out[:, inverse.ravel()]
    if details:
        return out, likelihoods[:, inverse.ravel()]
    return out


def replay(y):
    """Use the prior-only fit initially, then add only closed roots."""
    bits = _bits(y)
    roots = _roots(bits)
    stats = np.zeros((len(roots), 4, 2, 16), np.int64)
    stats[1:] = counts(y)[:len(roots)-1].cumsum(axis=0)
    return np.array([q for root, grammar in zip(roots, fit(stats).tolist())
                     for q in _issue(root, grammar)[0]], np.int32)
