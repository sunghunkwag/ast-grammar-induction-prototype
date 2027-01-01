from itertools import product
from math import prod
import unittest

import numpy as np

from causes import normalization as n
from judge.causes import width


class Envelope(unittest.TestCase):
    def test_frozen_at_byte_start(self):
        rng = np.random.default_rng(47433)
        y = rng.integers(2,size=216)
        paths = n.members(y)
        for s in range(8,34):
            np.testing.assert_array_equal(paths[:,s-8],width(y,s)[0][:,17])
        y[128:] ^= 1
        np.testing.assert_array_equal(n.members(y)[:136],paths[:136])

    def test_envelope(self):
        q = np.random.default_rng(64).integers(1,65536,size=(8,4))
        self.assertEqual(n.normalizer(q[:,[0,0]]),n.DEN)
        exhaustive = sum(max(prod(p if y else 65536-p for p,y in zip(row,x,strict=True))
                             for row in q.T.tolist()) for x in product((0,1),repeat=8))
        self.assertEqual(n.normalizer(q),exhaustive)
        self.assertGreater(exhaustive,n.DEN)
        self.assertLess(exhaustive,4*n.DEN)

    def test_floor(self):
        self.assertTrue(n.validate_interval([1<<16]*200,16,0))
        self.assertFalse(n.validate_interval([1<<16]*200,16,1))
        self.assertFalse(n.validate_interval([(1<<17)-1],16,1))
        self.assertTrue(n.validate_interval([(1<<17)-1],16,0))
        self.assertFalse(n.validate_interval([n.DEN*2],128,0))
        self.assertTrue(n.validate_interval([n.DEN*2],128,1))

    def test_certificate(self):
        y = np.arange(320)%2
        q = n.members(y)
        reference = n._PRICES[np.where(y[:,None],q,65536-q)].sum(axis=0,dtype=np.uint64)
        cert = n.certificate(y,reference)
        numerators = [n.normalizer(x) for x in q.reshape(-1,8,26)]
        self.assertEqual(cert["floor"],-n.ceil_bits(n.DEN**len(numerators),prod(numerators)))
        with self.assertRaises(ValueError):
            n.certificate(y,reference+1)
