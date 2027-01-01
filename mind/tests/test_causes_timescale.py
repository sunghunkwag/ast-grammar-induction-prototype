from fractions import Fraction
from itertools import product
import unittest

import numpy as np

from causes import timescale as t


class Timescale(unittest.TestCase):
    def test_choices(self):
        a = np.array([[1,2],[1,2],[3,2],[5,2]])
        row = t.bound(a,(4,2,1))
        for n,v in zip((4,2,1),row["best"],strict=True):
            best = min(
                sum(int(t._PRICES[x[p[i//n]]]) for i,x in enumerate(a))
                for p in product(range(2),repeat=4//n))
            self.assertEqual(v,best)
        self.assertEqual(row["rounding"],4)
        self.assertGreater(row["best"][0],row["best"][1])

    def test_exact_bayesian_restarts(self):
        a = np.array([[1,4],[32768,3],[50,20],[10,65000]])
        for n in (1,2,4):
            row = t.bound(a,(n,))
            largest = 1
            optimistic = 1
            for k in range(0,4,n):
                block = a[k:k+n].tolist()
                largest *= max(t.prod(v) for v in zip(*block))
                all_weights = []
                for w in range(8):
                    mass = [w,7-w]
                    block_prob = Fraction(1)
                    for pair in block:
                        before = sum(mass)
                        mass = [v*u for v,u in zip(mass,pair,strict=True)]
                        block_prob *= 1+Fraction(sum(mass),before)
                    all_weights.append(block_prob)
                optimistic *= max(all_weights)
            self.assertLessEqual(optimistic,largest*(1<<row["rounding"]))

    def test_invalid(self):
        with self.assertRaises(ValueError):
            t.bound(np.array([[100,0]]),(1,))
        with self.assertRaises(ValueError):
            t.bound(np.ones((5,3),dtype=int),(2,))
