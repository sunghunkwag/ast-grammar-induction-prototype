from fractions import Fraction
from itertools import product
from math import prod
import unittest

from span.capacity import bound, candidate, D, measure


class Capacity(unittest.TestCase):
    def test_uniform_information_zero(self):
        data = [[k]*16 for k in (1,10,20)]
        m = candidate(data)
        self.assertEqual(m,[[D//4]*4]*4)
        x,y,u,v = bound(data,m)
        self.assertEqual((x,u),(y,v))

    def test_tangent_covers_all_deterministic_matrices(self):
        rows = [[(i*i+k*i+3*k)%17 for i in range(16)] for k in range(1,9)]
        for proposal in (candidate(rows),[[D//4]*4]*4):
            x,y,u,v = bound(rows,proposal)
            self.assertGreaterEqual(u*y,v*x)
            for index in product(range(4),repeat=4):
                ratio = prod(Fraction(4*sum(a[4*i+j] for i,j in enumerate(index)),sum(a)) for a in rows)
                self.assertLessEqual(ratio,Fraction(u,v))

    def test_interior_maximum_and_first_group(self):
        rows = [([1]*4,[2]*4,4),([1,0,0,0],[1,0,0,0],1),([1,0,0,0],[0,1,0,0],1)]
        static,z = measure(rows)
        self.assertEqual(static,Fraction(1,32))
        self.assertLessEqual(z["fit"],2)
        self.assertGreater(z["fit"],1.99999)
        self.assertGreaterEqual(z["upper"],2-1e-10)
        self.assertLess(z["upper"],2.00001)
        self.assertIn(z["cap"],(2,3))

    def test_reject_malformed_groups(self):
        good = [[D//4]*4]*4
        for coeff in ([],[[0]*16],[[1]*15],[[-1]*16]):
            with self.assertRaises(ValueError):
                bound(coeff,good)
        with self.assertRaises(ValueError):
            bound([[1]*16],[[D//4]*4]*3)
