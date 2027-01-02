"""Checks of timing, sign, denominator, omission rules and independent path identity."""
from unittest import TestCase

import numpy as np

from consolidation import validation as v
from merging.veto import fees


def controlled():
    # Every home has a favorable positive stay and an unfavorable nonpositive return.
    counts = np.zeros((9,32,8),dtype=np.int64)
    counts[:,0,[2,4]] = 1
    prices = np.zeros((9,32,8,2),dtype=np.uint64)
    prices[:,0,2] = [3*v._UNIT,2*v._UNIT]
    prices[:,0,4] = [2*v._UNIT,3*v._UNIT]
    return dict(counts=counts,prices=prices)


class Timing(TestCase):
    def test_probe_after_validation(self):
        y = np.array([0,1]*5+[1])
        q = np.full((11,2),32768,dtype=np.int32)
        q[6:10,1] = [40000,35000,10000,64000]
        row = dict(cells=np.array([8,7,0,2],dtype=np.int8),immediate=q[:,0],removed=q[:,1])
        n,h,p,last = v.price_probe(y,2,row)
        self.assertEqual(last,2)
        self.assertEqual(n.tolist(),[1,0,0,0,0,0,0,1])
        self.assertTrue(np.array_equal(h,n*2))
        self.assertTrue(np.array_equal(p[7],fees(y[6:8],q[6:8])))
        self.assertTrue(np.array_equal(p[0],fees(y[8:10],q[8:10])))
        for i in (4,10):
            q[i,1] += 1
            with self.assertRaisesRegex(ValueError,"outside eligible"):
                v.price_probe(y,2,row)
            q[i,1] -= 1

    def test_pooled_effect(self):
        full,homes,single,pairs,stay,ret,passed = v.summary(controlled())
        self.assertTrue(passed)
        self.assertEqual(full,(18,36,18,.5,-.5,1.,.25,.25))
        self.assertEqual([len(homes),len(single),len(pairs)],[9,9,36])
        self.assertEqual(stay,(9,18,18,.5,None,None,0.,.5))
        self.assertEqual(ret,(9,18,0,None,-.5,None,.5,0.))

    def test_insufficient_support(self):
        x = controlled()
        x["prices"][1:,0,4,1] = 2*v._UNIT
        full,_,single,*_,passed = v.summary(x)
        self.assertGreater(full[-1],.001)
        self.assertEqual(single[0][-1],0)
        self.assertFalse(passed)
        x["counts"][:] = 0
        x["prices"][:] = 0
        self.assertFalse(v.summary(x)[-1])

    def test_high_total_prices(self):
        x = controlled()
        x["counts"][:,0] *= 300
        x["prices"][:,0] *= 3000
        self.assertEqual(v.summary(x)[0][3:],(5.,-5.,10.,2.5,2.5))

    def test_credit_hurts_erasure(self):
        x = controlled()
        x["prices"][:,0,2,1] = 3*v._UNIT+v._UNIT//2
        full,*_,passed = v.summary(x)
        self.assertGreater(full[5],0)
        self.assertLess(full[6],0)
        self.assertFalse(passed)


class Receipt(TestCase):
    def test_inventory_and_receipts(self):
        a = dict(credits=np.zeros((9,2,32,9),dtype=np.int64),
                 grown_masks=np.zeros((9,4),dtype=np.uint8),
                 hashes=np.full((9,9,2,92),b'x',dtype='S64'),
                 costs=np.ones((9,9,2,92,3)),
                 tags=np.full((9,2,256),b'x',dtype='S64'),
                 trace=np.ones((9,2,256,3)))
        x = controlled()
        a["credits"][:,1,:,:8] = x["counts"]
        a["credits"][:,1,:,8] = 1
        x.update(changed=x["counts"].copy(),last=np.full((9,32),8,dtype=np.int8),
                 tags=np.full((9,5),b'x',dtype="S64"),trace=np.ones((9,5,3)))
        v.validate(x,a)
        for k,idx,value in (("last",(1,0),2),("changed",(0,0,4),0),
                            ("tags",(0,3),b"y"),("trace",(0,1,2),2.)):
            saved = x[k][idx]
            x[k][idx] = value
            with self.assertRaises(ValueError):
                v.validate(x,a)
            x[k][idx] = saved
