"""Scalar and exhaustive checks on synthetic observations only."""
from itertools import product
from math import log2
import unittest

import numpy as np

from judge.pooling import events
from pooling.tables import optimal, private, totals


def _code(p):
    return min(65535,max(1,int(65536*p+.5)))


def _units(q,y):
    return int((16-log2(q if y else 65536-q))*(1 << 49))


class TableChecks(unittest.TestCase):
    def test_exact_earlier_only(self):
        rng = np.random.default_rng(3501)
        y = rng.integers(2,size=300)
        cells,a,_ = events(y)
        expected = [[0]*5 for _ in range(64)]
        chosen = private(y,cells,a)
        self.assertEqual(chosen.dtype,np.int64)
        for t,bit in enumerate(y):
            for lag,c in enumerate(cells[t]):
                row = expected[c]
                self.assertEqual(chosen[t,lag],row.index(min(row)))
            for lag,c in enumerate(cells[t]):
                for i,p in enumerate(a[t,lag]):
                    expected[c][i] += _units(_code(p),bit)
        np.testing.assert_array_equal(totals(y,cells,a),expected)
        z = y.copy()
        z[149:] ^= 1
        c,b,_ = events(z)
        np.testing.assert_array_equal(private(z,c,b)[:150],chosen[:150])

    def test_no_intra_tick_update(self):
        y = np.array([1,0,1])
        c = np.ones((3,8),dtype=int)
        a = np.broadcast_to([.25,.375,.5,.625,.75],(3,8,5))
        # All eight simultaneous lag proposals use the same earlier evidence.
        np.testing.assert_array_equal(private(y,c,a),np.repeat([[0],[4],[2]],8,axis=1))

    def test_optima_exhaustive(self):
        rng = np.random.default_rng(144)
        y = rng.integers(2,size=17)
        c = rng.integers(3,size=(17,8))
        a = rng.random((17,8,5))
        delayed = rng.integers(1,65536,size=17)
        q,best = optimal(y,c,a,delayed)
        self.assertEqual((q.shape,q.dtype),((17,16),np.int64))
        self.assertEqual((best.shape,best.dtype),((16,64),np.uint8))
        self.assertFalse(best[:,3:].any())
        for k in range(16):
            lag = k%8
            def path(rule):
                codes = []
                for t in range(17):
                    p = a[t,lag,rule[c[t,lag]]]
                    if k>=8:
                        p = (p+delayed[t]/65536)/2
                    codes.append(_code(p))
                return sum(_units(v,b) for v,b in zip(codes,y,strict=True)),rule,codes
            loss,rule,codes = min(path(r) for r in product(range(5),repeat=3))
            np.testing.assert_array_equal(best[k,:3],rule)
            np.testing.assert_array_equal(q[:,k],codes)
            for j in range(5):
                self.assertLessEqual(loss,path([j]*3)[0])

    def test_extrema_and_wide_counts(self):
        y = np.zeros(1600,dtype=int)
        c = np.full((1600,8),63)
        a = np.ones((1600,8,5))
        costs = totals(y,c,a)
        self.assertEqual(costs[63,0],1600*8*16*(1<<49))
        self.assertIsInstance(costs[63,0],int)
        self.assertGreater(costs[63,0],int(np.iinfo(np.uint64).max))
        self.assertFalse(private(y,c,a).any())
        q,best = optimal(y,c,a,np.full(1600,65535))
        self.assertFalse(best.any())
        self.assertTrue(np.all(q==65535))

    def test_invalid_inputs(self):
        y = np.array([0,1])
        c = np.zeros((2,8),dtype=int)
        a = np.full((2,8,5),.5)
        for b,d,e in ((y+1,c,a),(y,c-1,a),(y,c+64,a),(y,c,a[:,:,:4]),(y,c,a*np.nan)):
            with self.assertRaises(ValueError):
                totals(b,d,e)
        with self.assertRaises(ValueError):
            optimal(y,c,a,np.array([0,65535]))


if __name__=="__main__":
    unittest.main()
