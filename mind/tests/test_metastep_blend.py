"""Synthetic collections, causal arithmetic and archived mixture sanity checks."""
from itertools import combinations
from unittest.mock import patch
import unittest

import numpy as np

from judge import home
from metastep import blend


class Blend(unittest.TestCase):
    def test_schedule_inventory(self):
        cases = blend.collections()
        self.assertIsInstance(cases,tuple)
        self.assertEqual(len(cases),763)
        self.assertEqual(cases,tuple(sorted(set(cases),key=lambda c:(len(c),c))))
        self.assertEqual(cases[:28],tuple((p,) for p in blend.PAIRS))
        for c in cases:
            self.assertEqual(c,tuple(sorted(c)))
            self.assertTrue(all(0<m<256 and m.bit_count()==2 for m in c))
            self.assertTrue(all(not (u&v) for u,v in combinations(c,2)))
        self.assertIn((3,12,48,192),cases)
        counts = blend.physical()
        self.assertEqual(counts["by_size"],[28,210,420,105])
        self.assertEqual(counts["width_updates_per_engine"],6451200)
        self.assertEqual(counts["blend_codes_per_engine"],10987200)
        self.assertEqual(counts["blend_terms_per_engine"],30643200)
        self.assertEqual(counts["prefix_totals_per_engine"],20601)

    def test_rounding_and_clipping(self):
        q = np.full((3,28),512,dtype=np.uint16)
        q[1] = 65024
        first,second,third,fourth = [blend.PAIRS.index(m) for m in (3,12,48,192)]
        q[2,first] = 1000
        q[2,second] = 1001
        q[2,third] = 1000
        q[2,fourth] = 1001
        actual = blend.combine(q)
        np.testing.assert_array_equal(actual,blend.combine(q,True))
        np.testing.assert_array_equal(actual[:,:28],q)
        self.assertTrue((actual[0]==512).all())
        self.assertTrue((actual[1]==65024).all())
        for case,want in [((3,12),1001),((3,12,48),1000),((3,12,48,192),1001)]:
            self.assertEqual(actual[2,blend.CASES.index(case)],want)
        q[1] = 511
        with self.assertRaises(ValueError):
            blend.combine(q)

    def test_prices_and_unchanged_prefix(self):
        rng = np.random.default_rng(247)
        q = rng.integers(512,65025,(1600,4),dtype=np.int32)
        y = rng.integers(0,2,1600,dtype=np.int8)
        costs = blend.charge(y,q)
        np.testing.assert_array_equal(costs,home.price(y,q))
        q[800:] = 65536-q[800:]
        np.testing.assert_array_equal(costs[:,:2],blend.charge(y,q)[:,:2])
        q[:,0] = np.where(y,512,65024)
        np.testing.assert_array_equal(blend.charge(y,q)[0],[1400,5600,11200])
        with self.assertRaises(ValueError):
            blend.charge(y[:-1],q[:-1])

    def test_singletons_and_averaging_bounds(self):
        values = np.full((9,763,3),[200.,800.,1600.])
        a = dict(tags=np.full((9,136),b"x"*64),trace=np.full((9,136,3),[200.,800.,1600.]))
        blend.validate(values,a)
        for case,delta,expected in ((0,1,"singleton"),(28,2,"Jensen"),(156,-1,"Identical")):
            v = values.copy()
            v[4,case,-1] += delta
            with self.assertRaisesRegex(ValueError,expected):
                blend.validate(v,a)
        with self.assertRaises(ValueError):
            blend.validate(values[:,:762],a)

    def test_historical_policy_digest_is_required(self):
        y = np.zeros(1600,np.int64)
        training = np.zeros((9,8,5,8),np.int16)
        policy = np.full(28,b"?"*64)
        with patch.object(blend.direct,"members",side_effect=AssertionError("Policy unchecked")):
            with self.assertRaisesRegex(ValueError,"policy drift"):
                blend.calculate(y,training,0,policy,None,None)
