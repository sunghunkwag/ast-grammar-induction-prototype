"""Check retrospective age partitions by enumeration on synthetic fragments."""
from fractions import Fraction
from math import log2
import unittest

import numpy as np

from duration import intervals
from judge import duration


def price(assigned):
    return int((16 - log2(assigned)) * (1 << 49))


def simulate(y, s, mask):
    """Scalar reference with no interval histogram or DP."""
    age = [0] * s
    previous = [None] * s
    counts = {}
    path, charged, visits = [], [], []
    for t, bit in enumerate(y):
        p = t % s
        last, a = previous[p], age[p]
        if last is None:
            q = 32768
        else:
            visits.append(a)
            rank = sum((mask >> j) & 1 for j in range(a - 1))
            events, stays = counts.get((p, rank), (0, 0))
            prob = Fraction(2 * events + 1, 2 * (events + stays + 1))
            if last:
                prob = 1 - prob
            q = min(65535, max(1, int(65536 * prob + Fraction(1, 2))))
            counts[p, rank] = (events + int(bit != last), stays + int(bit == last))
        path.append(q)
        charged.append(q if bit else 65536 - q)
        age[p] = 1 if last != bit else min(65, a + 1)
        previous[p] = bit
    return path, charged, visits


class IntervalTest(unittest.TestCase):
    def test_all_partitions(self):
        # Every interval on the visited ages occurs in this enumeration.
        # Sorting by mask also orders tied final cuts by earliest start.
        y = np.random.default_rng(0).integers(2, size=38).tolist()
        s = 3
        visits = simulate(y, s, 0)[2]
        runs = [simulate(y, s, m) for m in range(1 << (max(visits) - 1))]
        costs = [[sum(map(price, assigned[p::s])) for p in range(s)]
                 for _, assigned, _ in runs]
        shared = min(range(len(runs)), key=lambda m: sum(costs[m]))
        local = [min(range(len(runs)), key=lambda m: costs[m][p]) for p in range(s)]
        self.assertGreater(len(set(local)), 1)
        out = intervals.solve(y, s)
        self.assertEqual(out['common'], sum(costs[shared]))
        self.assertEqual(out['separate'], sum(costs[m][p] for p, m in enumerate(local)))
        self.assertEqual(out['common_mask'], shared)
        np.testing.assert_array_equal(out['separate_masks'], local)
        np.testing.assert_array_equal(out['common_path'], runs[shared][0])
        np.testing.assert_array_equal(out['separate_path'],
                                      [runs[local[t % s]][0][t] for t in range(len(y))])
        np.testing.assert_array_equal(out['minimum'], np.min([r[1] for r in runs], axis=0))
        self.assertIs(type(out['terms']), int)
        self.assertEqual(out['terms'], sum(a * (66 - a) for a in visits))

    def test_last_cut_and_restricted(self):
        y = np.repeat([0, 1, 0, 1], 130)
        out = intervals.solve(y, 2)
        self.assertEqual(int(out['common_mask']), 1 << 63)
        self.assertEqual(out['separate_masks'].tolist(), [1 << 63] * 2)
        row = duration.bank(y)
        for s in (2, 11, 33):
            out = intervals.solve(y, s)
            expected = []
            for mask in range(256):
                codes = duration.member(row, mask)[:, s - 2]
                expected.append(sum(map(price, np.where(y, codes, 65536 - codes))))
            np.testing.assert_array_equal(out['restricted'], expected)
            self.assertLessEqual(out['separate'], out['common'])
            self.assertLessEqual(out['common'], min(expected))
            for name in ('separate', 'common', 'common_mask', 'separate_masks', 'restricted'):
                self.assertEqual(out[name].dtype, np.uint64)
            for name in ('minimum', 'separate_path', 'common_path'):
                self.assertEqual(out[name].dtype, np.int32)

    def test_censoring_and_capped_age(self):
        y = [1] * 397
        out = intervals.solve(y, 2)
        path, observed, ages = simulate(y, 2, 0)
        self.assertEqual(out['terms'], sum(a * (66 - a) for a in ages))
        self.assertEqual(out['common'], sum(map(price, observed)))
        np.testing.assert_array_equal(out['common_path'], path)
        self.assertEqual(out['common_mask'], 0)

    def test_exact_ties_and_initial(self):
        out = intervals.solve([1, 1, 0], 33)
        self.assertTrue(np.all(out['minimum'] == 32768))
        self.assertEqual(out['terms'], 0)
        self.assertEqual(out['common_mask'], 0)
        self.assertFalse(out['separate_masks'].any())
        self.assertTrue(np.all(out['restricted'] == 3 * (1 << 49)))
        # Force equally cheap last cuts after ages 6 and 64.
        costs = np.zeros((1, 66, 66), np.uint64)
        costs[:, :, 65] = 1
        costs[:, [6, 64], 65] = 0
        self.assertEqual(intervals._partition(costs)[1].tolist(), [1 << 5])

    def test_bounds(self):
        for y, s in (([], 2), ([0] * 1601, 2), ([[1]], 2), ([2], 2), ([1], 1), ([1], 34)):
            with self.assertRaises(ValueError):
                intervals.solve(y, s)
