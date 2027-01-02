"""Synthetic tests for exact uniform posterior checks."""
import unittest

import numpy as np

from copula.posterior import verify
from interleave.mix import mixture


class PosteriorTests(unittest.TestCase):
    def test_prefix_and_suffix(self):
        rng = np.random.default_rng(881)
        y = rng.integers(2,size=171)
        q = rng.integers(1,65536,size=(len(y),3,32),dtype=np.int32)
        def predict(bits):
            return np.column_stack([mixture(bits,np.ascontiguousarray(q[:,i])) for i in range(3)])
        codes = predict(y)
        other = y.copy()
        other[57:] ^= 1
        changed = predict(other)
        np.testing.assert_array_equal(codes[:58],changed[:58])
        self.assertFalse(np.array_equal(codes[58:],changed[58:]))
        self.assertEqual(verify(y,q,codes),513)
        self.assertEqual(verify(other,q,changed),513)
        self.assertEqual(verify(other[:58],q[:58],codes[:58]),174)
        with self.assertRaises(ValueError):
            verify(other,q,codes)

    def test_timing_and_uniform_start(self):
        # Two equal sets predict 1/4 and 3/4. The first bit tilts the
        # posterior. Its opposite cancels that tilt before tick three.
        y = np.array([1,0,1])
        q = np.empty((3,2,32),dtype=np.uint16)
        q[:,:,:16],q[:,:,16:] = 16384,49152
        expected = np.array([[32768,32768],[40960,40960],[32768,32768]])
        self.assertEqual(verify(y,q,expected),6)
        for t,bad in ((0,40960),(1,32768),(2,40960)):
            shifted = expected.copy()
            shifted[t,1] = bad
            with self.assertRaisesRegex(ValueError,f"tick {t}, fit 1"):
                verify(y,q,shifted)
        self.assertEqual(verify(1-y,q,65536-expected),6)

    def test_one_unit_exactly(self):
        q = np.full((2,2,32),23001,dtype=np.int32)
        codes = np.array([[23000,23002],[23002,23000]])
        self.assertEqual(verify([1,0],q,codes),4)
        for sign in (-1,1):
            bad = q.copy()
            # Even 1 + 1/32 must fail, despite rounding to the same mean.
            bad[0,0 if sign>0 else 1,0] += sign
            with self.assertRaises(ValueError):
                verify([1,0],bad,codes)
            wrong = codes.copy()
            wrong[1,0] = 23001+2*sign
            with self.assertRaises(ValueError):
                verify([1,0],q,wrong)

    def test_exact_long_products(self):
        y = np.arange(1600)%2
        q = np.full((1600,1,32),65535,dtype=np.uint16)
        q[:,:,::2] = 1
        codes = np.where(y[:,None],2,32768)
        self.assertEqual(verify(y,q,codes),1600)
        codes[-1,0] += 2
        with self.assertRaisesRegex(ValueError,"tick 1599"):
            verify(y,q,codes)

    def test_invalid_inputs(self):
        y = np.array([0,1])
        q = np.full((2,1,32),32768,dtype=np.int32)
        p = q[:,:,0]
        for invalid in ([0,-1],[0,0.5],[],[[0,1]],np.zeros(1601)):
            with self.assertRaises(ValueError):
                verify(invalid,q,p)
        for members,codes in ((q[0],p),(q[:1],p),(q[:,:,:31],p),(q[:,:0],p[:,:0]),
                              (q,p.ravel()),(q,p[:1]),(q.astype(float),p),(q,p.astype(float)),
                              (q*0,p),(q,p*0),(q*2,p),(q,p*2)):
            with self.assertRaises(ValueError):
                verify(y,members,codes)
