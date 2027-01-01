import unittest

import numpy as np

from judge import home
from judge.pooling import events,wire
from pooling import screen as s


class Probe(unittest.TestCase):
    def test_prior_isolation(self):
        rng = np.random.default_rng(7)
        loss = rng.integers(0,100000,(9,8,64,5)).astype(object)
        p = s.fit((loss,None),5,3)
        q = s.fit((loss,None),5,11)
        np.testing.assert_array_equal(p[0],q[0])
        np.testing.assert_array_equal(np.sort(p[0]),np.sort(p[1]))
        loss[5] = 0
        r = s.fit((loss,None),5,3)
        np.testing.assert_array_equal(p[:2],r[:2])
        self.assertFalse(r[2].any())

    def test_aggregate_before_argmin(self):
        loss = np.full((8,64,5),2**64+6,dtype=object)
        loss[:,0,0] = 2**64
        loss[:,0,3] = 2**64-1
        self.assertEqual(s.rule(loss).tolist(),[3]+63*[0])

    def test_timing_and_order(self):
        rng = np.random.default_rng(26)
        y = rng.integers(2,size=1600)
        native = rng.integers(1,65536,(1600,6))
        bank = rng.integers(0,5,(3,64),dtype=np.uint8)
        def run(bits):
            cells,action,bayes = events(bits)
            private = s.private(bits,cells,action)
            records = [[(bits,cells,action,bayes,private)]]
            return s.probe((None,records),bank,0,0,16,bits,native)
        q,stats = run(y)
        self.assertEqual(q.shape,(1600,176))
        self.assertEqual(stats["occupancy"].sum(),12800)
        np.testing.assert_array_equal(stats["usage"].sum(axis=1),12800)
        cells,action,bayes = events(y)
        np.testing.assert_array_equal(q[:,80:88],wire(bayes))
        for k in range(5):
            np.testing.assert_array_equal(q[:,16*k:16*k+8],wire(action[...,k]))
        np.testing.assert_array_equal(q[:,112:120],wire(s.choose(action,bank[0][cells])))
        np.testing.assert_array_equal(q[:,120:128],
            wire(.5*(s.choose(action,bank[0][cells])+native[:,[1]]/65536)))
        costs = home.price(y,q)[:,-1].reshape(11,16)
        self.assertTrue(np.all(costs[-1]<=costs[[0,1,2,3,4,7,8,9]]))
        z = y.copy()
        z[593:] ^= 1
        other,_ = run(z)
        np.testing.assert_array_equal(q[:594,:160],other[:594,:160])
        self.assertTrue(np.any(q[594:,:160]!=other[594:,:160]))

    def test_same_lag_controls(self):
        indices = np.arange(9)%8
        a = dict(costs=np.zeros((16,9,2,183,3)))
        for w,i in enumerate(indices):
            a["costs"][0,w,1,7+16*5+i] = [25,100,200]
        other = dict(lags=indices+1,grown=np.ones((9,4,3)),
                     changes=np.zeros((9,3)),grown_rules=np.zeros((9,4,64)))
        self.assertEqual(s.history(other,a)["means"][4],1.)
