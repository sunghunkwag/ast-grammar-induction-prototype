from itertools import permutations
from math import log2
import unittest

import numpy as np

from copula import bound


class BoundTest(unittest.TestCase):
    def test_assignment(self):
        x = np.random.default_rng(57491).integers(0,1<<45,size=(7,7))
        expected = max(sum(int(x[i,j]) for i,j in enumerate(p)) for p in permutations(range(7)))
        self.assertEqual(expected,bound.assignment(x))

    def test_closed_form(self):
        # Only one cell per group. Repeated diagonal is optimized by the identity.
        a = np.eye(8,dtype=int)*256
        b = np.eye(8,dtype=int)
        (low,high,gap),p = bound.solve(a,b,3)
        exact = sum(log2(i+4) for i in range(8))
        self.assertLessEqual(low/1e6,exact)
        self.assertLessEqual(exact,high/1e6)
        self.assertLess(high-low,2000)
        self.assertGreaterEqual(gap,0)
        p[0,0] += 1
        with self.assertRaisesRegex(ValueError,"witness"):
            bound.certify(*bound.factors(a,b,3),p)

    def test_uniform_and_large(self):
        for w in (2,8,17):
            n = (1600+w-1)//w
            a = np.full((n,8),32)
            capacity = (np.arange(n)+4)*max(8,2**(w-2))//8
            b = np.zeros_like(a)
            b[:,0] = capacity
            (lo,hi,gap),_ = bound.solve(a,b,w)
            self.assertLessEqual(lo,3*n*10**6)
            self.assertGreaterEqual(hi,3*n*10**6)
            self.assertLessEqual(hi-lo,2)
            self.assertEqual(gap,0)
            a[:,0],a[:,1:] = 256,0
            (lo,hi,_),_ = bound.solve(a,b,w)
            self.assertEqual(lo,0)
            self.assertLess(hi,100000)
            b[-1,0] += 1
            with self.assertRaises(ValueError):
                bound.solve(a,b,w)

    def test_bound_dominates_alternatives(self):
        rng = np.random.default_rng(9999)
        a = rng.multinomial(256,[1/8]*8,size=33)
        b = rng.integers(1,5,size=(33,8))
        h,d = bound.factors(a,b,4)
        (lo,hi,_),p = bound.solve(a,b,4)
        self.assertGreaterEqual(hi,lo)
        for _ in range(100):
            table = np.eye(8)[rng.permutation(8)]
            cost = -np.log2((h*table).sum(axis=(1,2))/d).sum()
            self.assertGreaterEqual(cost*1e6,lo)
