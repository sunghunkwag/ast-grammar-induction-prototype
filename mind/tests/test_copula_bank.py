"""Synthetic checks of exact rank masses, balance and prefix-only forecasts."""
from fractions import Fraction
import unittest

import numpy as np

from interleave.mix import mixture
from judge import copula


def unpack(x, w, low):
    return [(x >> (i if low else w-1-i)) & 1 for i in range(w)]


def geometry(previous, w, private=True):
    size = 1 << w
    unit = max(8, size//4)
    seen = previous if private else []
    # Literal enumeration of every value, including unseen ones and all ties.
    step = (4+len(seen))*unit//8
    left = 0
    bins = []
    for x in range(size):
        right = left+4*unit//size+seen.count(x)*unit
        bins.append([max(0, min(right, step*(i+1))-max(left, step*i)) for i in range(8)])
        left = right
    assert left == 8*step
    return np.array(bins, dtype=np.int64)


def apportion(interval):
    shares = [Fraction(256*int(v), int(sum(interval))) for v in interval]
    a = [int(v) for v in shares]
    for i in sorted(range(8), key=lambda j: (a[j]-shares[j], j))[:256-sum(a)]:
        a[i] += 1
    return np.array(a, dtype=np.int64)


def wire(a, w, b):
    p = [int(a @ w @ v) for v in b]
    return min(65535, max(1, (2*65536*p[1]+sum(p))//(2*sum(p))))


class CopulaBank(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(791)
        cls.y = rng.integers(2, size=257)
        cls.foreign = copula.normalize(copula.counts(rng.integers(2, size=128)))
        cls.local = copula.normalize(copula.counts(rng.integers(2, size=165)))
        cls.f = copula.features(cls.y)

    def test_all_prefixes_and_completions(self):
        for w in range(2, 7):
            size = 1 << w
            previous = [0, 0, size-1, 1, size//2, 1, size//2, 2]
            for low in (False, True):
                bits = np.array([unpack(x, w, low) for x in range(size)])
                pos = np.arange(w*size) % w
                shifts = pos if low else w-1-pos
                placed = bits << shifts.reshape(-1, w)
                prefixes = (placed.cumsum(axis=1)-placed).ravel()
                group = np.full(w*size, len(previous))
                for private in (True, False):
                    bins = geometry(previous, w, private)
                    b = copula._masses(np.array(previous), w, low, private, group, pos, prefixes)
                    a = copula._rank(np.array(previous), w, private)[-1]
                    law = self.foreign[2*w-4+int(low)].astype(np.int64)
                    q = copula._wire(np.einsum('btk,k->bt', b, a @ law))
                    for j in range(w*size):
                        i, t = divmod(j, w)
                        matched = np.all(bits[:, :t] == bits[i, :t], axis=1)
                        expected = np.array([bins[matched & (bits[:, t] == bit)].sum(axis=0)
                                             for bit in (0, 1)])
                        np.testing.assert_array_equal(b[:, j], expected)
                        self.assertEqual(q[j], wire(a, law, expected))

    def test_observed_rank_counts_and_partial_tail(self):
        for low in (False, True):
            w = 5
            words = [0, 31, 0, 0, 0, 31, 12, 1, 0, 0, 19, 20, 4, 1]
            y = np.array([bit for x in words for bit in unpack(x, w, low)]+[0, 1, 1])
            index = 2*(w-2)+int(low)
            a = np.array([apportion(geometry(words[:j], w)[x]) for j, x in enumerate(words)])
            row = copula._record(y, w, low, True)
            np.testing.assert_array_equal(row["prior"][0], np.full(8, 32))
            np.testing.assert_array_equal(row["prior"][1:], a)
            np.testing.assert_array_equal(copula.counts(y)[index], a[:-1].T @ a[1:])
            np.testing.assert_array_equal(copula.counts(y)[index], copula.counts(y[:-3])[index])

    def test_balance_and_volume(self):
        zero = np.zeros((8, 8), dtype=np.uint32)
        counts = np.stack([zero, np.eye(8, dtype=np.uint32)*65536, zero, zero])
        counts[2, 2, 4] = 2**30
        counts[3, 4, 6] = 8*65536
        counts[3, 6, 5] = 4*65536
        q = copula.normalize(counts)
        self.assertEqual(q.dtype, np.uint16)
        np.testing.assert_array_equal(q[0], np.full((8, 8), 2048))
        np.testing.assert_array_equal(q[1], np.eye(8)*7680+1088)
        np.testing.assert_array_equal(q.sum(axis=-1), np.full((4, 8), 16384))
        np.testing.assert_array_equal(q.sum(axis=-2), np.full((4, 8), 16384))
        self.assertTrue((q > 0).all())
        np.testing.assert_array_equal(q[3], copula.normalize(8*counts[3], 8))
        # Uneven margins. Row 6 needs four units, column 5 also four,
        # leaving 52 total missing. The correction is 4*4/52.
        v = Fraction(4)+Fraction(16, 52)
        expected = int(((v+Fraction(1, 8))/9*Fraction(15, 16)+Fraction(1, 128))*16384)
        self.assertEqual(q[3, 6, 5], expected)

    def test_independence_online_and_revealed_pairs(self):
        y = self.y[:95]
        f = copula.features(y)
        fixed = copula.fixed(f)
        independent = np.empty((len(y), 32), dtype=np.int32)
        online = independent.copy()
        for k, (w, _) in enumerate(copula._REPS):
            stats = np.zeros((8, 8), dtype=np.int64)
            row = f["rows"][k]
            for g, start in enumerate(range(0, len(y), w)):
                a = row["prior"][g]
                law = copula.normalize(stats).astype(np.int64)
                for i in range(start, min(len(y), start+w)):
                    b = row["masses"][:, i]
                    independent[i, k] = wire(a, np.full((8, 8), 2048), b)
                    online[i, k] = wire(a, law, b)
                if g >= 1 and start+w <= len(y):
                    stats += np.outer(a, row["prior"][g+1])
        np.testing.assert_array_equal(fixed[:, 0], mixture(y, independent))
        np.testing.assert_array_equal(fixed[:, 1], mixture(y, online))

    def test_ablations_reset_and_causality(self):
        def forecasts(y):
            return copula.controls(copula.features(y), self.foreign, self.local, 7)
        q = forecasts(self.y)
        self.assertEqual(q.shape, (len(self.y), 10))
        self.assertEqual(q.dtype, np.int32)
        for t in (0, 13, 89, 248):
            other = self.y.copy()
            other[t:] ^= 1
            np.testing.assert_array_equal(forecasts(other)[:t+1], q[:t+1])
        np.testing.assert_array_equal(q, forecasts(self.y))
        np.testing.assert_array_equal(q[:, -1], np.full(len(q), 32768))
        perm = np.random.default_rng(7).permutation(8)
        tables = np.stack([self.local, self.foreign, self.foreign[:, perm], self.foreign.swapaxes(1, 2)])
        np.testing.assert_array_equal(q[:, [2, 4, 5, 6]], copula.paths(self.f, tables))
        for j in (0, 1):
            paths = copula.members(self.f, self.foreign[None])[:, 0, j::2]
            np.testing.assert_array_equal(q[:, 7+j], mixture(self.y, np.ascontiguousarray(paths)))
        self.assertTrue(all(np.any(col != q[:, 4]) for col in np.delete(q, 4, axis=1).T))
        self.assertTrue((forecasts([1]) == 32768).all())

    def test_limits(self):
        y = np.zeros(1600, dtype=np.int64)
        f = copula.features(y)
        q = copula.members(f, self.foreign[None])
        self.assertTrue(np.all((q > 0) & (q < 65536)))
        for bad in ([], [-1, 1], [[0, 1]], [1]*1601):
            with self.assertRaises(ValueError):
                copula.features(bad)
        for v in (0, -1, 10):
            with self.assertRaises(ValueError):
                copula.normalize(copula.counts(self.y), v)
        table = self.foreign.copy()
        table[0, 0, 0] += 1
        with self.assertRaises(ValueError):
            copula.members(f, table[None])
