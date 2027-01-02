"""Exact finite calibration examples and decision exclusions."""
from itertools import product
from math import log2
import unittest

import numpy as np

from setread import calibration as cal


class Calibration(unittest.TestCase):
    def test_pool_ties(self):
        y = np.array([0,1,0,0,1,1,0,1])
        q = np.array([512,600,600,600,600,601,601,800])
        blocks = cal.optimum(y,q)
        self.assertEqual(blocks,[(512,1,0),(601,6,3),(800,1,1)])
        self.assertEqual(cal.lower(blocks),6)
        for v in (0,1):
            self.assertEqual(cal.lower(cal.optimum(y*0+v,q)),0.)

    def test_exhaustive(self):
        # All labels on six unique ordered codes. Independently minimize
        # over every subset of the five possible block boundaries.
        for values in product((0,1),repeat=6):
            y = np.array(values)
            best = 100.
            for mask in range(32):
                ends = [0,*[i+1 for i in range(5) if mask>>i&1],6]
                loss,prior = 0.,-1.
                for i,j in zip(ends,ends[1:]):
                    p = sum(values[i:j])/(j-i)
                    if p<prior:
                        break
                    prior = p
                    loss -= sum(log2(p if x else 1-p) for x in values[i:j])
                else:
                    best = min(best,loss)
            self.assertAlmostEqual(cal.lower(cal.optimum(y,np.arange(512,518))),best,places=11)

    def test_charges(self):
        q = np.full((16,9,299),1000.)
        q[:,:,0] = 6400-5504-51200/65536
        q[:,:,291:] = 1.
        v = np.full((9,10),q[0,0,0]-128)
        # Local and Kernel belong only to the original fixed baseline.
        v[:,-2:] = 0.
        self.assertEqual(cal.savings(q,v),[2,2])
        v[1:,1:8] += 64.
        a,b = cal.savings(q,v,0)
        self.assertEqual((a,b),(1.125,2))

    def test_reference(self):
        rng = np.random.default_rng(18425)
        a = dict(costs=rng.uniform(700,1100,(16,9,2,299,3)))
        _,x = cal.reference(a)
        self.assertEqual(x.shape,(9,10))
        np.testing.assert_array_equal(x[:,8],a["costs"][0,:,1,284,-1])
        np.testing.assert_array_equal(x[:,9],a["costs"][0,:,1,287,-1])
        v = np.stack([x-1,np.ones_like(x),np.full_like(x,2)],axis=-1)
        self.assertTrue(cal.analyze(a,v)["all_below"])
        v[0,0,1] = 3
        with self.assertRaises(ValueError):
            cal.analyze(a,v)
