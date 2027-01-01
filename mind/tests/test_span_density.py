"""Synthetic tests for span dynamics, conditional scoring and exact searches."""
from math import log2
import unittest

import numpy as np

from span.density import best, fit, weights, wire


class SpanDensity(unittest.TestCase):
    def test_segment_then_width_order_and_independent_smoothing(self):
        rng = np.random.default_rng(49051)
        rows = rng.random((8,32,4,4))
        rows[:,::2] *= 1e-13
        expected = np.zeros((4,4))
        for segment in rows:
            for counts in segment:
                expected += counts
        cols = expected.sum(axis=0)+.5
        expected += .5
        transition,independent = fit(np.asfortranarray(rows))
        np.testing.assert_array_equal(transition,expected/expected.sum(axis=1,keepdims=True))
        np.testing.assert_array_equal(independent,np.tile(cols/cols.sum(),(4,1)))
        rows.fill(0)
        rows[3,12,1,2] = 2
        transition,independent = fit(rows)
        np.testing.assert_array_equal(transition[1],[.125,.125,.625,.125])
        np.testing.assert_array_equal(transition[[0,2,3]],np.full((3,4),.25))
        np.testing.assert_array_equal(independent,np.tile(transition[1],(4,1)))

    def test_fractional_membership_and_first_group(self):
        previous = np.zeros((12,32,4))
        previous[1:] = [.25,0,.75,0]
        matrix = np.eye(4)[[2,0,3,1]]
        for strength in (0,.25,.5,.75,1):
            q = weights(previous,matrix,strength)
            self.assertEqual((q.shape,q.dtype),((12,32,4),np.float64))
            np.testing.assert_array_equal(q[0],np.full((32,4),.25))
            target = (1-strength)*.25+strength*np.array([0,0,.25,.75])
            np.testing.assert_array_equal(q[1:],np.broadcast_to(target,q[1:].shape))

    def test_condition_before_rounding_and_zero_quartiles(self):
        like = np.zeros((2,32,4,2))
        # Only two spans of latent mass are possible on this prefix. The
        # second is four times less likely to have reached the prefix.
        like[:,:,0,0] = .5
        like[:,:,1,1] = .125
        self.assertTrue(np.all(wire(like,[.25]*4)==13107))
        self.assertTrue(np.all(wire(like,[.125,.5,.25,.125])==32768))
        np.testing.assert_array_equal(wire(like[:,:,:,::-1],[.25]*4),65536-wire(like,[.25]*4))

    def test_wire_endpoints_and_half_up(self):
        p = np.array([0.,1.,.5,1.5/65536,32768.5/65536])
        like = np.zeros((5,32,4,2))
        like[:,:,:,0] = (1-p)[:,None,None]
        like[:,:,:,1] = p[:,None,None]
        observed = wire(like,.25)
        self.assertEqual(observed.dtype,np.int64)
        np.testing.assert_array_equal(observed,np.repeat([[1],[65535],[32768],[2],[32769]],32,axis=1))

    def test_conditional_probabilities_and_suffix_isolation(self):
        rng = np.random.default_rng(1515)
        like = rng.random((41,32,4,2))*.5
        m = rng.random((41,32,4))
        m /= m.sum(axis=-1,keepdims=True)
        q = wire(like,m)
        for t in range(len(q)):
            for j in range(32):
                a,b = [sum(m[t,j,k]*like[t,j,k,c] for k in range(4)) for c in (0,1)]
                self.assertEqual(q[t,j],max(1,min(65535,int(65536*b/(a+b)+.5))))
        like[20:] = .25
        m[20:] = .25
        np.testing.assert_array_equal(q[:20],wire(like,m)[:20])

    def test_grid_matches_literal_costs_and_ties(self):
        rng = np.random.default_rng(241)
        y = rng.integers(0,2,17,dtype=np.uint8)
        methods = rng.integers(1,65536,(6,17,32),dtype=np.uint16)
        selected,totals = best(y,list(methods))
        expected = np.zeros((6,32),dtype=np.uint64)
        for i,paths in enumerate(methods):
            for j,path in enumerate(paths.T):
                expected[i,j] = sum(int((16-log2(int(v) if b else 65536-int(v)))*(1<<49))
                                    for b,v in zip(y,path,strict=True))
        np.testing.assert_array_equal(totals,expected)
        i,j = divmod(int(expected.argmin()),32)
        np.testing.assert_array_equal(selected,methods[i,:,j])
        self.assertEqual((selected.dtype,totals.dtype),(np.int64,np.uint64))
        methods = np.full((4,3,32),16384,dtype=np.uint16)
        methods[1,:,12] = [49152,32768,49152]
        methods[1,:,13] = [32768,49152,49152]
        methods[2,:,0] = [49152,49152,32768]
        np.testing.assert_array_equal(best([1,1,1],methods)[0],methods[1,:,12])

    def test_unsigned_high_loss(self):
        methods = np.full((4,1600,32),65535,dtype=np.uint16)
        selected,totals = best(np.zeros(1600,dtype=int),methods)
        self.assertTrue(np.all(selected==65535))
        self.assertTrue(np.all(totals==1600*16*(1<<49)))

    def test_reject_invalid_inputs(self):
        for rows in (np.zeros((0,32,4,4)),np.zeros((4,31,4,4)),np.full((1,32,4,4),-1)):
            with self.assertRaises(ValueError):
                fit(rows)
        previous = np.zeros((3,32,4))
        for m,s in ((np.eye(4),1.01),(np.eye(4),-.1),(np.ones((4,4)),1),(np.eye(3),1)):
            with self.assertRaises(ValueError):
                weights(previous,m,s)
        with self.assertRaises(ValueError):
            weights(previous+.1,np.eye(4))
        like = np.full((2,32,4,2),.25)
        for l,m in ((like,0),(like,np.nan),(like*0,.25),(-like,.25),(like[:,0],.25)):
            with self.assertRaises(ValueError):
                wire(l,m)
        q = np.ones((3,2,32),dtype=int)
        for y,v in (([2,0],q),([1,0],q*0),([1,0],q*65536),([1],q),([1,0],q.astype(float))):
            with self.assertRaises(ValueError):
                best(y,v)


if __name__=="__main__":
    unittest.main()
