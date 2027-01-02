"""Exact price and representation checks on bounded synthetic histories."""
from fractions import Fraction
import unittest

import numpy as np

from lift import diagnostic as d


class Limits(unittest.TestCase):
    def test_products(self):
        y = np.ones(160,np.uint8)
        q = np.full((160,3,36),32768,np.int32)
        baseline = d.envelope(y,q)
        np.testing.assert_array_equal(baseline,[[160,159]]*3)
        for t in range(0,160,16):
            q[t:t+16,0,t//16] = 49152
        floors = d.envelope(y,q)
        for row,k in zip(floors,(1,4,10),strict=True):
            p = Fraction(3,4)**(16*k)*Fraction(1,2)**(160-16*k)
            for cost,v in zip(row,(p,p*Fraction(257,256)**160),strict=True):
                self.assertLessEqual(v*(1<<int(cost)),1)
                self.assertGreater(v*(2<<int(cost)),1)
        q[0,1,3] = 127
        with self.assertRaises(ValueError):
            d.envelope(y,q)

    def test_entropy(self):
        constant = np.zeros(192,np.uint8)
        np.testing.assert_array_equal(d.entropy(constant),np.zeros((3,36)))
        y = np.unpackbits(np.arange(128,dtype=np.uint8))
        entropy = d.entropy(y)
        self.assertEqual(entropy[0,0],7)
        self.assertTrue((entropy>=0).all() and (entropy<=8+1e-12).all())
        np.testing.assert_array_equal(d.entropy(y[:-1])[1],entropy[1])

    def test_omissions(self):
        x = np.zeros((9,8,6))
        x[0,:,1] = 1
        x[:,:,2] = 0.25
        s = d.compare_rates(x)
        self.assertEqual(s["passed"],[False,True,False,False,False])
        self.assertEqual(s["omitted"][0][0],0)
        self.assertEqual(s["mean"][2],0.)
        prices = dict(costs=np.ones((16,9,2,377,3))*1000)
        prices["costs"][:,:,:,364:] = 0.01
        floors = np.tile([900,1000,1001],(9,1))
        gain = d.savings(floors,prices)
        self.assertTrue(gain[0][0]>gain[0][1]>0)
        self.assertEqual(gain[0][2],0.)
        self.assertEqual(gain,[gain[0]]*10)

    def test_policy_inventory(self):
        x = np.full((9,8,3,36),1000,np.int64)
        x[:,:,:,14] = 1
        z = d.gather(dict(training=x))
        self.assertEqual(z.shape,(9,8,6,3))
        np.testing.assert_array_equal(z[2,2,:,0],[14,0,12,0,7,0])
