"""Exhaustive small switching problems with unrestricted first and last spans."""
from itertools import product
import unittest

import numpy as np

from horizon.boundaries import solve


def brute(price, spacing):
    t, k = price.shape
    best = None
    for path in product(range(k),repeat=t):
        switches = [i for i in range(1,t) if path[i-1]!=path[i]]
        if any(b-a < spacing for a,b in zip(switches,switches[1:])):
            continue
        paid = sum(int(price[i,a]) for i,a in enumerate(path))
        if best is None or paid < best:
            best = paid
    return best


class Boundaries(unittest.TestCase):
    def test_all_binary_tables(self):
        for size in (1,2,3,4):
            for fees in product((0,1),repeat=2*size):
                a = np.array(fees,dtype=np.int64).reshape(size,2)
                for d in range(1,size+1):
                    self.assertEqual(solve(a,d),brute(a,d))

    def test_asymmetric(self):
        rng = np.random.default_rng(76101)
        for ticks in range(2,8):
            a = rng.integers(0,11,size=(ticks,3),dtype=np.int64)
            answers = [solve(a,d) for d in range(1,ticks+1)]
            self.assertEqual(answers,[brute(a,d) for d in range(1,ticks+1)])
            self.assertEqual(answers,sorted(answers))
            self.assertEqual(answers[0],int(a.min(axis=1).sum()))

    def test_endpoints(self):
        # A switch at tick 1 and another at tick 4 leave two one-tick
        # endpoint spans. Only the intervening three ticks constrain d.
        a = np.array([[0,5],[5,0],[5,0],[5,0],[0,5]],dtype=np.int64)
        self.assertEqual(solve(a,3),0)
        self.assertEqual(solve(a,4),5)
        self.assertEqual(solve(a,5),5)
        self.assertEqual(solve(a[:-1],4),0)
        self.assertEqual(solve(a[:,:1],np.int64(2)),15)

    def test_integer_precision(self):
        unit = 1<<59
        a = np.array([[unit+2,unit+1],[unit,unit+7],[unit+6,unit]],dtype=np.int64)
        for d in (1,2,3):
            answer = solve(a,d)
            self.assertIs(type(answer),int)
            self.assertEqual(answer,brute(a,d))
        with self.assertRaises(OverflowError):
            solve(np.full((2,1),np.iinfo(np.int64).max,dtype=np.int64),1)

    def test_invalid(self):
        a = np.ones((3,2),dtype=np.int64)
        for d in (0,-1,4,True):
            with self.assertRaises(ValueError):
                solve(a,d)
        with self.assertRaises(TypeError):
            solve(a,1.5)
        for invalid in (a[:0],a[:,:0],a[0],a.astype(float),-a):
            with self.assertRaises(ValueError):
                solve(invalid,1)
