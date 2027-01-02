"""Matched-event denominators and exact shadow prices."""
import unittest

import numpy as np

from pulse import pairing as p


class Pairing(unittest.TestCase):
    def test_match(self):
        # Returns of one block are much more frequent than returns of another.
        y = np.repeat([0,1,0,1,1,1],16)
        g = np.tile([-1.,-3.,1.,6.,3.,0.],(8,1))
        counts,m = p.matched(y,g)
        np.testing.assert_array_equal(counts,[2,4,2,1])
        np.testing.assert_array_equal(m[:,0],[[-2,2.5],[-2,3.5],[-2,2],[-2,2.5]])

    def test_absent(self):
        y = np.unpackbits(np.arange(10,dtype=">u2").view(np.uint8))
        counts,m = p.matched(y,np.ones((8,10)))
        np.testing.assert_array_equal(counts,[10,0,0,0])
        self.assertFalse(m.any())
        counts,m = p.matched(np.tile(y,2),np.ones((8,20)))
        np.testing.assert_array_equal(counts,[10,10,10,0])
        self.assertFalse(m[3].any())

    def test_distinctions(self):
        n = np.tile([75,25,8,2],(9,1))
        m = np.tile([.5,.75],(9,4,8,1))
        for r in p.contrasts(n,m):
            self.assertFalse(r["reversal"])
            self.assertTrue(r["contrast"])
        m[1:,:,:,0] = -1
        self.assertTrue(all(r["reversal"] for r in p.contrasts(n,m)))
        m[0,:,:,0] = 7
        self.assertFalse(any(r["reversal"] for r in p.contrasts(n,m)))

    def test_prices(self):
        c = p.capacity.SCALE
        q = np.full((8,1600,13),6*c,np.int64)
        q[:,::2,7] = 2*c
        q[:,1::2,9] = 2*c
        q[:,:,0] = c+1
        out = p.switching(q)
        np.testing.assert_array_equal(out[0,:,0],[6400,6400,3200,1600,1600,1600])
        np.testing.assert_array_equal(out[0,:,1],[0,0,0,1600,1600,1600])
        a = dict(costs=np.full((16,9,2,390,3),7000.))
        rates = p.bounds(np.stack([out]*9),a)
        self.assertEqual(len(rates),10)
        self.assertTrue(rates[0][5]>rates[0][2]>rates[0][0])
        out[0,0,0] = 1
        with self.assertRaises(ValueError):
            p.bounds(np.stack([out]*9),a)
