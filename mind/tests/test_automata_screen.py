import unittest

import numpy as np

from automata import screen as s
from judge import home


class Integration(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(58)
        self.stats = np.zeros((6,4),dtype=np.int64)
        self.training = [[-self.rng.random((5,513)) for _ in range(8)] for _ in range(9)]

    def test_exclusion(self):
        first = s.fit_sources(self.training,4,self.stats)
        self.training[4] = [np.zeros((4,513))]*8
        second = s.fit_sources(self.training,4,self.stats)
        for j in (0,1,3,4):
            np.testing.assert_array_equal(first[j],second[j])
        self.assertTrue(np.any(first[2]!=second[2]))
        self.training[2][-1] = np.zeros((6,513))
        third = s.fit_sources(self.training,4,self.stats)
        np.testing.assert_array_equal(third[4][:3],second[4][:3])
        self.assertTrue(np.any(third[4][3]!=second[4][3]))

    def test_full_trace(self):
        bank = s.fit_sources(self.training,0,self.stats)
        y = self.rng.integers(2,size=1600)
        q,g,cert,first = s.price_record(y,5,bank,self.stats)
        self.assertEqual(q.shape,(16,1600,10))
        self.assertEqual(g.shape,(1600,4))
        self.assertEqual(first,32)
        np.testing.assert_array_equal(q[:8,:,4],q[8:,:,4])
        np.testing.assert_array_equal(q[:,:400,2],q[:,:400,3])
        costs = home.price(y,q[0])[:,-1]
        self.assertLessEqual(abs(costs[9]-cert[0]),cert[2]+1e-7)
        self.assertTrue(np.all(costs[[2,4,5,6,8,9]]+1e-7>=cert[0]-cert[1]-cert[2]))
        for t in (400,799,1201):
            z = y.copy()
            z[t:] ^= 1
            alt,new,_,_ = s.price_record(z,5,bank,self.stats)
            np.testing.assert_array_equal(alt[:,:t+1,:9],q[:,:t+1,:9])
            np.testing.assert_array_equal(new[:t+1],g[:t+1])

    def test_matched_shuffle(self):
        w = self.rng.dirichlet(np.ones(513))
        a = s.permute(w,7)
        rng = np.random.default_rng(7)
        np.testing.assert_array_equal(a[:256],w[rng.permutation(256)])
        np.testing.assert_array_equal(a[256:512],w[256+rng.permutation(256)])
        self.assertEqual(a[-1],w[-1])

    def test_private_refits(self):
        y = self.rng.integers(2,size=1600)
        z = y.copy()
        z[800:] ^= 1
        p = s.private_weights(y,8,self.stats)
        alt = s.private_weights(z,8,self.stats)
        np.testing.assert_array_equal(p[:3],alt[:3])
        self.assertTrue(np.any(p[3]!=alt[3]))
        self.assertEqual(self.stats[3,0],6)
