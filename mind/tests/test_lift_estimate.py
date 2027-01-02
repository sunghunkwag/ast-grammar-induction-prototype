"""Synthetic checks of complete-block estimates and rational certificates."""
from fractions import Fraction
from math import prod, log2
import unittest
from unittest.mock import patch

import numpy as np

from lift import estimate as e


class Estimates(unittest.TestCase):
    def test_floor_once(self):
        for j in (1, 2, 1600, 32000):
            scale = 1 << j
            self.assertEqual(e._integer_price(Fraction(1, scale)), j)
            self.assertEqual(e._integer_price(Fraction(1, scale+1)), j)
            self.assertEqual(e._integer_price(Fraction(1, scale-1)), j-1)
            self.assertEqual(e._price(Fraction(1, scale)), j)
        self.assertEqual(e._integer_price(Fraction(3, 4)**4), 1)
        for p in (Fraction(1, 17), Fraction(5, 7), Fraction(1)):
            self.assertAlmostEqual(e._price(p), -log2(float(p)))
        with self.assertRaises(ValueError):
            e._integer_price(Fraction(0))

    def test_bracket(self):
        stream = [1, 1, 1, 0, 1, 0, 1, 1, 0, 1]
        hist = e._events(np.array(stream)[:, None], 2)
        grid = e._fit(hist)[0]
        pv, pd, chosen, bound, feasible = e._coordinate(hist[0], grid, stream)
        self.assertEqual(pv, Fraction(7**7 * 3**3, 10**10))
        self.assertEqual(pd, pv)
        self.assertEqual(chosen, max(pv, pd))
        self.assertLessEqual(feasible, bound)
        # Exhaust all integer weights on a separate small simplex.
        changes = [(v-u) % 2 for u, v in zip([0]+stream, stream)]
        for a in range(9):
            for b in range(9-a):
                for c in range(9-a-b):
                    weights = [a, b, c, 8-a-b-c]
                    prob = prod(Fraction(weights[x]+weights[2+y], 8)
                                for x, y in zip(stream, changes, strict=True))
                    self.assertLessEqual(prob, bound)
        with self.assertRaises(ValueError):
            e._coordinate(hist[0], grid, [0]*len(stream))

    def test_training_grid(self):
        history = np.array([[2, 0], [2, 1], [1, 3], [3, 1], [2, 1], [2, 2]])
        cells = e._events(history, 4)
        grid = e._fit(cells)
        self.assertEqual(grid.shape, (2, 2, 4))
        self.assertTrue((grid > 0).all())
        for vector, col in zip(grid, history.T.tolist(), strict=True):
            prior = [1/8]*8
            for _ in range(32):
                mass = [0.]*8
                old = 0
                for x in col:
                    y = 4 + (x-old) % 4
                    old = x
                    denom = prior[x]+prior[y]
                    mass[x] += prior[x]/denom
                    mass[y] += prior[y]/denom
                prior = [s/len(col) for s in mass]
            np.testing.assert_array_equal(vector.ravel(), [int(x*(1 << 24))+1 for x in prior])

    def test_competing_models_and_tails(self):
        stream = np.random.default_rng(442).integers(0, 2, 59, dtype=np.uint8)
        a = e._programs(stream, 3)
        self.assertEqual(a, e._programs(stream[:48], 3))
        self.assertEqual(len(a), 36)
        for value, change, selected, cap, feasible, joint in a:
            self.assertLessEqual(value, joint)
            self.assertGreaterEqual(selected, max(value, change))
            self.assertGreaterEqual(cap, max(feasible, selected))
        with patch.object(e.direct, "coordinates", return_value=np.array([])):
            with self.assertRaises(ValueError):
                e._programs(stream, 3)

    def test_zero_sequence(self):
        out = e.measure(np.zeros(1600, dtype=np.uint8))
        self.assertEqual(out["floors"].dtype, np.int64)
        self.assertEqual(out["prices"].shape, (3, 6))
        self.assertEqual(out["gap"].shape, (3, 2))
        self.assertTrue((out["floors"] == 0).all())
        for j, w in enumerate((2, 3, 4)):
            ticks = 1600//(4*w)
            ratio = (e.GRID + 2) / (e.GRID + 2*(1 << w))
            expected = -4*ticks*log2(ratio)
            np.testing.assert_allclose(out["prices"][j], [0, 0, 0, 0, expected, 0], atol=1e-10)
            np.testing.assert_allclose(out["gap"][j], [expected, expected], atol=1e-10)
        with self.assertRaises(ValueError):
            e.measure([1]*1599)
