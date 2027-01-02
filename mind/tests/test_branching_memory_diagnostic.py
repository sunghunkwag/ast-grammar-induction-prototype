"""Synthetic contrasts and conservative coding bounds."""
from fractions import Fraction
from unittest import TestCase

import numpy as np

from branching_memory import diagnostic as d,envelope
from innovation.screen import sha
from judge import home


def fixture():
    counts = np.zeros((9,32,4),dtype=np.int64)
    counts[:,0,2:] = 1
    prices = np.zeros((9,32,4,3),dtype=np.uint64)
    prices[:,0,2] = np.array([3,4,2])*d._UNIT
    prices[:,0,3] = np.array([2,3,3])*d._UNIT
    masks = np.zeros((16,9,2,7),dtype=np.uint8)
    masks[:,:,1,0] = 4
    masks[:8,:,1,2] = 12
    return dict(masks=masks),dict(counts=counts,prices=prices)


class BranchProbes(TestCase):
    def test_window_ends_and_unprobed_last_decision(self):
        y = np.array([0,1]*5+[1])
        q = np.full((11,2),32768,dtype=np.int32)
        q[6:10] = [[40000,35000],[23000,27000],[10000,20000],[64000,53000]]
        row = dict(cells=np.array([[4],[2],[3],[0]],dtype=np.int8),
                   codes=np.full((11,16),32768,dtype=np.int32),probe=q)
        n,p,h,last = d.isolate(y,2,row)
        self.assertEqual((last,n.tolist()),(0,[0,0,1,1]))
        self.assertTrue(np.all(h[2:]==2))
        self.assertTrue(np.array_equal(p[2,1:],d.fees(y[6:8],q[6:8])))
        self.assertTrue(np.array_equal(p[3,1:],d.fees(y[8:10],q[8:10])))
        for i in (4,10):
            q[i,1] += 1
            with self.assertRaisesRegex(ValueError,"ineligible"):
                d.isolate(y,2,row)
            q[i,1] -= 1

    def test_ties_partial_and_adaptive_history(self):
        y = np.ones(9,dtype=int)
        codes = np.full((9,16),32768,dtype=np.int32)
        codes[4:8,2:4] = 60000
        codes[8,7] = 65535
        winners,path,cost,prices,minimum = d.choices(y,codes,2)
        self.assertEqual(winners.tolist(),[0,0,2,2,7])
        self.assertEqual(cost,d.fees(y,path[:,None])[0])
        self.assertTrue(np.all(prices>cost))
        self.assertTrue(np.all(minimum==32768))
        codes[0,0] = 0
        with self.assertRaises(ValueError):
            d.choices(y,codes,2)

    def test_averaged_rules(self):
        a,x = fixture()
        full,homes,single,pairs,passed = d.strata(a,x)
        self.assertEqual((len(homes),len(single),len(pairs)),(9,9,36))
        self.assertTrue(passed)
        self.assertEqual(full[2],(9,18,-.5,.5,.5,0.,.25))
        self.assertEqual(full[3],(9,18,-.5,-.5,0.,.5,.25))
        self.assertEqual(full[4],(18,36,-.5,0.,.25,.25,.25))
        self.assertIsNone(full[0][2])
        x["prices"][1:,0,2,2] = 3*d._UNIT
        self.assertFalse(d.strata(a,x)[-1])
        x["counts"][:] = 0
        x["prices"][:] = 0
        self.assertFalse(d.strata(a,x)[-1])

    def test_price_pooling_above_uint64(self):
        a,x = fixture()
        x["counts"] *= 400
        x["prices"] *= 4000
        self.assertEqual(d.strata(a,x)[0][2][3],5)


class Envelope(TestCase):
    def test_integer_bound(self):
        self.assertEqual(envelope.allowance([1]*8),8)
        self.assertEqual(envelope.allowance([2,2]),2)
        self.assertEqual(envelope.allowance([65535]*1600),1)
        with self.assertRaises(ValueError):
            envelope.allowance([0])
        floor = envelope.floor_codes()
        self.assertEqual((len(floor),floor[0],floor[4],floor[-1]),(1600,32765,16381,38))
        self.assertLess(4+envelope.allowance(floor)+envelope.MARGIN,Fraction(d.CHARGE)/50)

    def test_ideal_private_replay(self):
        y = np.arange(1600)%2
        table = np.full((1600,16),32768,dtype=np.int32)
        ref = dict(private_tag=sha(table[:,0],"<u2").encode(),
                   private_price=home.price(y,table[:,:1])[0])
        self.assertEqual(envelope.certify(y,table,ref).tolist(),[1,3])
        ref["private_tag"] = b"a"*64
        with self.assertRaisesRegex(ValueError,"comparator"):
            envelope.certify(y,table,ref)

    def test_nested_fallback(self):
        x = dict(envelope=np.tile([1,3],(9,1)))
        c = np.full((16,9,2,126,3),1600.)
        c[:,:,1,114,2] = 1599
        c[:,:,1,117,2] = 1598
        c[:,:,1,125,2] = 1596
        a = dict(costs=c)
        envelope.verify(a,x)
        _,gains = envelope.totals(a,x,[0])
        self.assertEqual(gains[:3],[64,48,32])
        c[0,0,1,125,2] = 1500
        with self.assertRaisesRegex(ValueError,"exceeds"):
            envelope.verify(a,x)
