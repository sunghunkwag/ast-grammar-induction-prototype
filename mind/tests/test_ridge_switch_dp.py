"""Small exact switch oracles and description-length enclosure checks."""
from decimal import Decimal,localcontext
from itertools import product
from math import comb
import unittest

import numpy as np

from ridge.switch_dp import S,description,position,width


def exhaustive(fees,w):
    n,actions = fees.shape
    rows = np.full(n-w+1,np.iinfo(np.int64).max,dtype=np.int64)
    for path in product(range(actions),repeat=n):
        switches = sum(path[t]!=path[t-w] for t in range(w,n))
        charge = sum(int(fees[t,k]) for t,k in enumerate(path))
        rows[switches] = min(rows[switches],charge)
    return rows


class SwitchCosts(unittest.TestCase):
    def test_single_position_all_counts(self):
        rng = np.random.default_rng(305)
        for n,k in ((1,17),(2,8),(6,3),(8,2)):
            for scale in (1,S):
                a = rng.integers(0,8,size=(n,k),dtype=np.int64)*scale
                saved = a.copy()
                a.flags.writeable = False
                p = position(a)
                self.assertEqual(p.dtype,np.int64)
                np.testing.assert_array_equal(p,exhaustive(a,1))
                np.testing.assert_array_equal(a,saved)

    def test_count_is_exact_and_ties_use_a_different_action(self):
        a = np.array([[0,7],[0,7],[0,7],[0,7]],dtype=np.int64)
        np.testing.assert_array_equal(position(a),[0,7,7,14])
        tied = np.array([[0,0,3],[0,4,4],[0,0,0]],dtype=np.int64)
        np.testing.assert_array_equal(position(tied),[0,0,0])

    def test_interleaved_and_partial_words(self):
        rng = np.random.default_rng(350)
        for w,n,k in ((2,2,3),(2,7,3),(3,8,2),(4,9,2),(7,8,2)):
            # Noncontiguous input with ties in the underlying costs.
            a = rng.integers(0,4,size=(n,2*k),dtype=np.int64)[:,::2]
            q = width(a,w)
            self.assertEqual(q.dtype,np.int64)
            np.testing.assert_array_equal(q,exhaustive(a,w))
        alternating = np.tile(np.array([[0,5],[5,0]],dtype=np.int64),(3,1))
        np.testing.assert_array_equal(width(alternating,2),[0,5,5,10,10])

    def test_two_revisions_and_price_limits(self):
        for w in (2,17):
            a = np.full((1600,17),7*S,dtype=np.int64)
            for start,end,k in ((0,200,1),(200,800,4),(800,1600,6)):
                a[start:end,k] = 0
            got = width(a,w)
            self.assertEqual(len(got),1601-w)
            self.assertTrue((got[:2*w]>0).all())
            self.assertEqual(got[2*w],0)
            self.assertEqual(got[0],800*7*S)
            self.assertTrue((got>=0).all())
            a.fill(7*S)
            self.assertTrue((width(a,w)==1600*7*S).all())

    def test_description_encloses_direct_high_precision_log(self):
        with localcontext() as ctx:
            ctx.prec = 75
            for w in (2,8,17):
                n = 1600-w
                actual = description(w)
                self.assertEqual(actual.shape,(n+1,))
                self.assertEqual(actual.dtype,np.int64)
                for k in (0,1,2,n//3,n//2,n//2+1,n-2,n-1,n):
                    # Construct the whole combinatorial count directly,
                    # independently of the cumulative ratio recurrence.
                    size = (n+1)*17**w*comb(n,k)*16**k
                    exact = Decimal(size).ln()*S/Decimal(2).ln()
                    gap = exact-int(actual[k])
                    self.assertGreaterEqual(gap,0)
                    self.assertLess(gap,4*(w+1+2*k))

    def test_invalid(self):
        for bad in (np.zeros((0,2),dtype=np.int64),np.zeros((2,2)),
                    np.zeros((2,1),dtype=np.int64),np.zeros((2,18),dtype=np.int64),
                    np.zeros((2,2,3),dtype=np.int64),np.full((2,2),-1,dtype=np.int64),
                    np.full((2,2),7*S+1,dtype=np.int64)):
            with self.assertRaises(ValueError):
                position(bad)
        for w in (1,18,3.1):
            with self.assertRaises(ValueError):
                description(w)
        with self.assertRaises(ValueError):
            width(np.zeros((3,2),dtype=np.int64),4)
        with self.assertRaises(ValueError):
            width(np.zeros((1601,2),dtype=np.int64),2)
        with self.assertRaises(ValueError):
            position(np.zeros((801,2),dtype=np.int64))
