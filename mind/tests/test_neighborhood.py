import unittest

import numpy as np

from neighborhood.retrieve import allocate, forecast, normalize, paths
from neighborhood.score import MENUS, select, summarize


class MemoryTests(unittest.TestCase):
    def test_zero_prior_and_tie(self):
        a=np.zeros((2,64))
        a[1,:3]=1
        weights=allocate(normalize(a))
        np.testing.assert_array_equal(weights[0],np.full(64,4))
        np.testing.assert_array_equal(weights[1,:4],[86,85,85,0])

    def test_future(self):
        rng=np.random.default_rng(3)
        y=rng.integers(2,size=420)
        prior=rng.random(64)
        packets=rng.integers(1,65536,(420,27))
        old,ids=paths(packets,y,prior,11)
        self.assertEqual(len(ids),6)
        y[300:]^=1
        packets[301:]=65536-packets[301:]
        new,_=paths(packets,y,prior,11)
        np.testing.assert_array_equal(old[:301],new[:301])
        self.assertTrue(np.any(old[301:]!=new[301:]))

    def test_kernel(self):
        n=np.zeros((3,257),dtype=np.int64)
        n[1:,1]=1
        k=n.copy()
        n[2,0]=1
        q=forecast(np.full(3,16384),n,k)
        self.assertEqual(q.shape,(3,64))
        np.testing.assert_array_equal(q[0,:2],[16384,32768])
        self.assertEqual(q[2,2],int(65536*(.5+.25)/(1.5+1)+.5))
        self.assertEqual(q[2,3],int(65536*(.5+.5)/(1.5+1)+.5))

    def test_disjoint_controls(self):
        costs=np.full((8,388),30.)
        costs[:,200]=2
        costs[:,320]=4
        costs[:,66]=8
        for suffix,expected in (("",2),("_null",4),("_ref",8)):
            j=MENUS[suffix]
            self.assertEqual(select(costs,costs[0],j,False)[7],8*expected)
            paid=select(costs,np.zeros(388),j,True)
            self.assertEqual(paid[7],30+7*expected)
            changed=costs.copy()
            changed[3:,0]=0
            np.testing.assert_array_equal(paid[:3],select(changed,np.zeros(388),j,True)[:3])

    def test_missing_panel(self):
        with self.assertRaises(ValueError):
            summarize([])
