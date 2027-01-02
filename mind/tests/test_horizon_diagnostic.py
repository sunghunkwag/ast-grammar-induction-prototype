"""Synthetic closed-window and price checks. No home observations are needed."""
from fractions import Fraction
import unittest
from unittest.mock import patch

import numpy as np

from horizon import queued,diagnostic as d
from judge import horizon as net


class Diagnostics(unittest.TestCase):
    def test_group_and_queue(self):
        maps = np.stack([net.axis(),net.random_map()])
        y = np.random.default_rng(431).integers(0,2,677,dtype=np.uint8)
        q = d.forecast(y,maps)
        self.assertEqual(q.shape,(637,3,16,8))
        np.testing.assert_array_equal(q,queued.forecast(y,maps,648))
        for t in (33,34,40,41,59,648):
            z = y.copy()
            z[t:] ^= 1
            np.testing.assert_array_equal(q[:t-32],d.forecast(z,maps)[:t-32])

    def test_position_excludes_unresolved_rows(self):
        y = np.zeros(60,dtype=np.uint8)
        q = d.forecast(y,net.axis()[None])
        for w in range(2,18):
            first = ((7//w)+1)*w
            self.assertTrue((q[:first,:,w-2]==32768).all())
            self.assertTrue((q[first,1,w-2]==16384).all())

    def test_zero_and_exact_capture(self):
        gram = np.zeros((9,8,4,16,16),np.int64)
        maps = np.stack([net.axis(),np.zeros((16,16),np.int64)])
        self.assertEqual(list(d.overlap(gram,0,maps)),[0,0])
        gram[0,4,0] = np.eye(16,dtype=np.int64)
        self.assertEqual(list(d.overlap(gram,0,maps)),[Fraction(1,4),0])

    def test_roles(self):
        c = np.zeros((16,9,2,338,3))
        c[:,:,1,[327,335,336,332],2] = [300,260,280,230]
        r = d.roles(c)
        self.assertEqual(r.shape,(9,8,8))
        self.assertEqual(list(200*r[4,3]),[40,20,50,30,45,25,70,10])
        self.assertTrue(np.all(r[:,:,4]+r[:,:,5]==r[:,:,6]))

    def test_strict_and_exact_omissions(self):
        x = np.full((9,8,2),Fraction(1,7))
        self.assertTrue(d.passes(x))
        x[0,:,1] = -1
        self.assertFalse(d.passes(x))
        x[0,:,1] += Fraction(1,10**32)
        self.assertTrue(d.passes(x))

    def test_inventory(self):
        for p in (np.ones((9,36,8)),np.ones((9,36,7),np.int64),np.zeros((9,36,8),np.int64),
                  np.full((9,36,8),7*d.N+1,np.int64)):
            with self.assertRaises(ValueError):
                d.values(p,{})

    def test_decisions_and_rendering(self):
        data = dict(training=np.zeros((9,8,4,16,16),np.int64))
        e = np.zeros((9,8,7))
        e[:,:,0] = 1
        loss = np.ones((9,8,8,8),np.int64)
        loss[:,:,0,1:] = 0
        split = np.ones((9,8,8))
        with patch.object(d,"values",return_value=(e,loss,split)):
            x = d.analyze(None,data)
            self.assertTrue(x["delayed_structure"] and x["roles"])
            self.assertFalse(x["first"])
            doc = dict(price=[],analysis=x,cpu_s=1,elapsed_s=1)
            self.assertIn("64,696,320",d.render(doc,data))
            e[:,:,1] = 1
            split[:,:,5] = 0
            loss[:,:,0,0] = 0
            x = d.analyze(None,data)
            self.assertFalse(x["delayed_structure"] or x["roles"])
            self.assertTrue(x["first"] and x["later"])
