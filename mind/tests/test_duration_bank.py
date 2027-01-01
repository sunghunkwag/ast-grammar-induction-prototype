"""Synthetic, chronological checks of run censoring and all duration controls."""
import unittest
from collections import defaultdict
from fractions import Fraction

import numpy as np

from interleave.mix import mixture
from judge import duration as d


def group(age):
    return sum(age >= boundary for boundary in (2, 3, 4, 5, 9, 17, 33, 65))


def raw(last, num, den):
    p = Fraction(num, den)
    if last:
        p = 1 - p
    return min(65535, max(1, int(65536 * p + Fraction(1, 2))))


def simulate(y, mask):
    """Run four independent count dictionaries, keyed by the number of earlier cuts."""
    paths = np.full((7, len(y), 32), 32768, np.int32)
    stats = np.zeros((32, 9, 2), np.int64)
    tails = np.zeros((32, 9), np.int64)
    for w, s in enumerate(range(2, 34)):
        prev = [None] * s
        age = [0] * s
        shuffle = np.random.default_rng(97000 + s).permutation(9).tolist()
        history = defaultdict(lambda: [0, 0])
        for t in range(len(y)):
            i = t % s
            last, a = prev[i], age[i]
            if last is None:
                prev[i], age[i] = int(y[t]), 1
                continue
            g = group(a)
            pending = []
            for path, rank in enumerate((g, shuffle[g], g, group(min(a, 4)))):
                position = 0 if path == 2 else i
                interval = (mask & ((1 << rank) - 1)).bit_count()
                counts = history[path, position, interval]
                n, e = counts
                paths[path, t, w] = raw(last, 2 * e + 1, 2 * n + 2)
                pending.append(counts)
            paths[4:, t, w] = (raw(last, 1, 4), raw(last, 1, a + 1), raw(last, a, a + 4))
            bit = int(y[t])
            event = int(last != bit)
            for counts in pending:
                counts[0] += 1
                counts[1] += event
            stats[w, g] += (1, event)
            prev[i], age[i] = bit, 1 if event else min(a + 1, 65)
        for a in age:
            if a:
                tails[w, group(a)] += 1
    return paths, stats, tails


class DurationBankTest(unittest.TestCase):
    def test_chronology(self):
        y = np.r_[np.ones(145, int), np.zeros(9, int),
                  np.random.default_rng(92).integers(2, size=127)]
        row = d.bank(y)
        self.assertEqual(row['table'].shape, (len(y), 256))
        self.assertEqual(row['table'].dtype, np.int32)
        self.assertEqual(row['fixed'].dtype, np.int32)
        for mask in (0, 1, 166, 255):
            paths, stats, tails = simulate(y, mask)
            np.testing.assert_array_equal(row['stats'], stats)
            np.testing.assert_array_equal(row['tails'], tails)
            np.testing.assert_array_equal(d.member(row, mask), paths[0])
            mixed = np.column_stack([mixture(y, p) for p in paths])
            np.testing.assert_array_equal(row['table'][:, mask], mixed[:, 0])
            np.testing.assert_array_equal(d.ablate(y, row, mask), mixed[:, 1:4])
            np.testing.assert_array_equal(row['fixed'], mixed[:, 4:])

    def test_unseen_suffix(self):
        y = np.random.default_rng(42).integers(2, size=189)
        altered = y.copy()
        altered[113:] ^= 1
        a, b = d.bank(y), d.bank(altered)
        for key in ('table', 'fixed'):
            np.testing.assert_array_equal(a[key][:114], b[key][:114])
        for mask in (0, 57, 255):
            np.testing.assert_array_equal(d.ablate(y, a, mask)[:114],
                                          d.ablate(altered, b, mask)[:114])
        training = d.bank(y, training=True)
        self.assertEqual(set(training), {'table', 'stats', 'tails'})
        for key in training:
            np.testing.assert_array_equal(training[key], a[key])

    def test_censoring(self):
        row = d.bank([0] * 147)
        self.assertEqual(row['stats'][..., 1].sum(), 0)
        for w, s in enumerate(range(2, 34)):
            self.assertEqual(row['stats'][w, :, 0].sum(), 147 - s)
            self.assertEqual(row['tails'][w].sum(), s)
        self.assertEqual(row['tails'][0, 8], 2)
        self.assertEqual(row['stats'][0, 8, 0], 147 - 2 * 65)
        first = d.bank([1])
        self.assertFalse(first['stats'].any())
        self.assertTrue(np.all(first['tails'][:, 0] == 1))
        self.assertTrue(np.all(first['table'] == 32768))
        self.assertTrue(np.all(first['fixed'] == 32768))

    def test_round_after_decoding(self):
        # A genuine half-code requires a larger denominator than reachable
        # here. Exercise the rounding operation directly in both directions.
        last = np.array([0, 1, -1], np.int32)
        np.testing.assert_array_equal(d._wire(last, 5, 131072), [3, 65534, 32768])
        np.testing.assert_array_equal(d._wire(last, 0, 1), [1, 65535, 32768])

    def test_bounds(self):
        for invalid in ([], [2], [0.5], [[0]], [0] * 1601):
            with self.assertRaises(ValueError):
                d.bank(invalid)
        row = d.bank([1, 0])
        for m in (-1, 256):
            with self.assertRaises(ValueError):
                d.member(row, m)
        with self.assertRaises(ValueError):
            d.ablate([1, 1], row, 0)
