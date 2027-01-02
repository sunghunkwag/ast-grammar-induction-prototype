"""Synthetic checks on the two state bounds and block partitions."""
import unittest

import numpy as np

from pulse import diagnostic as d
from judge import pulse


class Limits(unittest.TestCase):
    def test_flat(self):
        laws = pulse.fit(np.zeros((1,3,2,6,16),np.int64))
        z = d.limits(np.ones(1600,np.uint8),laws)
        np.testing.assert_array_equal(z,[[1600,1597,1600,1597]]*3)

    def test_partials(self):
        rng = np.random.default_rng(440)
        laws = pulse.fit(np.stack([pulse.train(rng.integers(0,2,520)) for _ in range(7)]))
        for n in range(1,52):
            y = rng.integers(0,2,n)
            z = d.limits(y,laws)
            self.assertTrue((z[:,:2]>=z[:,2:]).all())
            self.assertTrue((z[:,0]>=z[:,1]).all())
            p = d.screen.combine(y,pulse.members(y,laws),pulse)
            loss = d.home.price(y,p)[:,2]
            self.assertGreaterEqual(loss.min()+1e-8,z[:,1].min())

    def test_coordination(self):
        laws = pulse.fit(np.zeros((1,3,2,6,16),np.int64))
        laws[0,0,0,:4,:4] = [61,1,1,1]
        laws[0,0,1,:4,:4] = [1,61,1,1]
        y = np.array([0,0,0,1]*2)
        self.assertEqual(d.products(y,laws,0),([61**2,61**4],24))
        self.assertEqual(d.recount(y,laws,0),([61**2,61**4],24))

    def test_first(self):
        y = np.repeat([1,0,0,1,0,0],16)
        extra = np.full((8,len(y),13),32768)
        extra[:,32:] = np.where(y[None,32:,None],16384,49152)
        e = d.events(y,extra)
        np.testing.assert_array_equal(e["count"],[2,4])
        self.assertTrue((e["cost"][0]==32).all())
        self.assertTrue((e["cost"][1]==128).all())
