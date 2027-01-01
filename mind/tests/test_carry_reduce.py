"""Synthetic cross-checks for the batched width reduction."""
from math import log2
import unittest

import numpy as np

from carry.reduce import collapse,fit,prior
from interleave.mix import mixture
from judge.carry import MEMORYLESS


class WidthReduction(unittest.TestCase):
    def test_codes_and_prices(self):
        rng = np.random.default_rng(107)
        y = rng.integers(2,size=43)
        raw = rng.integers(1,65536,size=(len(y),256,32),dtype=np.uint16)
        raw[:,2,:] = 65535
        raw[:,3,:] = 1
        raw[0,0,:16] = 1
        raw[0,0,16:] = 2
        q,by_width,totals = collapse(y,raw)
        self.assertEqual(q.dtype,np.int64)
        self.assertEqual(by_width.dtype,np.uint64)
        self.assertEqual(totals.dtype,np.uint64)
        self.assertEqual(q[0,0],2)
        for j in range(256):
            np.testing.assert_array_equal(q[:,j],mixture(y,raw[:,j]))

        def exact(codes):
            return sum(int((16-log2(v if bit else 65536-v))*(1<<49))
                       for v,bit in zip(codes.tolist(),y,strict=True))
        np.testing.assert_array_equal(totals,[exact(col) for col in q.T])
        for j in (0,2,3,7,8,119,255):
            np.testing.assert_array_equal(by_width[j],[exact(col) for col in raw[:,j].T])

    def test_suffix_and_single_tick(self):
        rng = np.random.default_rng(882)
        y = rng.integers(2,size=83)
        raw = rng.integers(1,65536,size=(32,256,len(y)),dtype=np.uint16).T
        expected = collapse(y,raw)[0]
        np.testing.assert_array_equal(collapse(y[:1],raw[:1])[0],expected[:1])
        y[53:] ^= 1
        raw[54:] = 324
        np.testing.assert_array_equal(collapse(y,raw)[0][:54],expected[:54])

    def test_normalize_before_averaging(self):
        unit = 1<<49
        rows = np.full((2,16),1024*unit,dtype=np.uint64)
        rows[0,0] = 0
        rows[1,1] += np.uint64(unit)
        expected = np.array([1.]*16)
        expected[1] = .5
        expected /= expected.sum()
        expected[0] += 1.
        expected = 31/64*expected+1/512
        np.testing.assert_allclose(prior(rows),expected,rtol=1e-15)
        np.testing.assert_allclose(prior(np.tile(rows,(32,1))),expected,rtol=1e-14)
        large = np.uint64(22000*unit)
        np.testing.assert_array_equal(prior(rows+large),prior(rows))

    def test_panel_refit(self):
        rng = np.random.default_rng(12)
        loss = rng.integers(100,180,size=(9,8,2,256),dtype=np.uint64)*(1<<49)
        for seed in (1,2,8,9,16):
            for w in (0,4,8):
                rows = np.stack([loss[k,(seed-1)%8] for k in range(9) if k!=w])
                weights,small = fit(loss,w,seed)
                self.assertEqual(weights.shape,(4,256))
                np.testing.assert_array_equal(weights[0],prior(rows[:,0]))
                np.testing.assert_array_equal(weights[1],weights[0,np.random.default_rng(seed).permutation(256)])
                np.testing.assert_array_equal(weights[2],prior(loss[w,:,0]))
                np.testing.assert_array_equal(weights[3],prior(rows[:,1]))
                np.testing.assert_array_equal(small,prior(rows[:,0,:][:,MEMORYLESS]))
                self.assertFalse(np.allclose(small,weights[0,list(MEMORYLESS)]/weights[0,list(MEMORYLESS)].sum()))
                other = loss.copy()
                other[w] = 42
                changed,restricted = fit(other,w,seed)
                np.testing.assert_array_equal(weights[[0,1,3]],changed[[0,1,3]])
                np.testing.assert_array_equal(small,restricted)

    def test_bad_inputs(self):
        q = np.ones((3,256,32),dtype=np.uint16)
        with self.assertRaises(ValueError):
            collapse([0,2,1],q)
        with self.assertRaises(ValueError):
            collapse([0,1,0],q[:,:,:31])
        q[0,3,2] = 0
        with self.assertRaises(ValueError):
            collapse([0,1,0],q)
        with self.assertRaises(ValueError):
            prior(np.empty((0,256),dtype=np.uint64))
        with self.assertRaises(ValueError):
            prior(np.zeros((8,16),dtype=float))
        with self.assertRaises(ValueError):
            fit(np.zeros((9,8,2,256),dtype=np.uint64),1,0)
