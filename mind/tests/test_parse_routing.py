"""Check the repeatability oracle and exact maximum over shared subsets."""
from itertools import product
import unittest

import numpy as np

from parse import routing as r


class Repeatability(unittest.TestCase):
    def test_same_question(self):
        q = np.tile([1,20,45,63],(6,1))
        y = np.array([0,1,1,0,1,0])
        a = r.compute(0,y,q,q[:1])
        self.assertEqual(a["occupied"].tolist(),[1]*8)
        self.assertEqual(a["coverage"].tolist(),[0]*6+[6])
        self.assertLess(a["prices"][8],a["prices"][9])
        self.assertLess(a["prices"][9],a["prices"][6])
        self.assertEqual(a["prices"][9],6*r.S)
        for k in range(7):
            hard,soft = r.best(q[0].tolist(),k,6)
            self.assertEqual(soft,min(k*r.UNITS[i]+(6-k)*r.UNITS[65536-i] for i in range(1024,64513)))

    def test_keys(self):
        rng = np.random.default_rng(55)
        bank = rng.integers(1,64,(14,4))
        q = rng.integers(1,64,(127,4))
        q[:7] = bank[:7]
        q[-7:] = q[:7]
        a = r.compute(0,rng.integers(0,2,len(q)),q,bank)
        self.assertEqual(a["coverage"][-1],14)
        self.assertEqual(a["distinct"].tolist(),[14,7])
        self.assertEqual(a["single"][6],113)

    def test_shared(self):
        y = np.array([[1,1,1],[0,0,0],[1,0,0]])
        q = np.tile([[1,12,27,63],[54,3,12,38],[1,12,27,63]],(3,1,1))
        result = r.subsets(y,q)["shared"]
        for m in range(8):
            def cost(a,b):
                return sum(r.UNITS[int(p)*1024 if bit else (64-int(p))*1024]
                           for h in range(3) if m>>h&1
                           for bit,p in zip(y[h],(a,b,a),strict=True))
            n = min(cost(*k) for k in product(q[0,0],q[0,1]))
            x,z = result[m,0].tolist()
            self.assertEqual(n,(x<<32)+z)

    def test_large_price(self):
        y = np.ones((9,1600),np.uint8)
        q = np.ones((*y.shape,4),np.int64)
        v = r.subsets(y,q)["shared"]
        for x,z in v[511].tolist():
            self.assertEqual((x<<32)+z,14400*6*r.S)

    def test_public(self):
        y = np.tile(np.arange(1600)%2,(9,1))
        q = np.full((9,1600,4),32)
        data = r.home.stack([r.one(x,z,z) for x,z in zip(y,q,strict=True)])
        data.update(r.subsets(y,q))
        a = dict(costs=np.full((16,9,2,364,3),1800.))
        doc = r.analyze(data,a)
        self.assertEqual(len(set(doc["rates"][0])),1)
        self.assertEqual(doc["below"],[False]*12)
        data["shared"][1,0,1] += 1
        with self.assertRaises(ValueError):
            r.analyze(data,a)
