import unittest

import numpy as np

from partial import capacity,depths,replay
from test_partial_verify import blank


class Depths(unittest.TestCase):
    def test_endpoint_agreement(self):
        rng = np.random.default_rng(7703)
        y = rng.integers(2,size=1600)
        trace = replay.replay(y,np.zeros((1,16,36),dtype=np.uint8))
        _,free = capacity.measure(y,trace)
        tables = []
        for i,w in enumerate(range(2,18)):
            m = depths.ranges(y,w)
            np.testing.assert_array_equal(m,depths.direct(y,w))
            s,l,a = (trace[k][:,i] for k in ("S","L","anchor"))
            pair = np.stack((s,l),axis=1)
            np.testing.assert_array_equal(np.sort(np.where(a[:,None],65536-pair,pair),axis=1),m[:,0])
            tables.append(depths.values(m,y))
        v = np.stack([tables]*9)
        x = dict(free=np.stack([free]*9),widths=np.tile(np.arange(3,11),(9,1)))
        depths.validate(v,x)
        for row,_ in depths.contrasts(v,x):
            np.testing.assert_allclose(row[...,0],row[...,1]+row[...,2],atol=1e-10)
        self.assertIn("230,400",depths.render(dict(cpu_s=1,elapsed_s=1),v,x,blank()))
        v[4,0,0,0] -= 1
        with self.assertRaisesRegex(ValueError,"Free bound"):
            depths.validate(v,x)

    def test_prefix_disclosure_and_empty_history(self):
        for n in (1,10,127):
            y = np.random.default_rng(n).integers(2,size=n)
            for w in (2,8,17):
                a = depths.ranges(y,w)
                self.assertTrue(np.all(a[:w]==32768))
                np.testing.assert_array_equal(a,depths.direct(y,w))
                y2 = y.copy()
                y2[n//2:] ^= 1
                np.testing.assert_array_equal(a[:n//2+1],depths.ranges(y2,w)[:n//2+1])

    def test_advantage_due_entirely_to_answer(self):
        y = np.zeros(1600,dtype=np.int64)
        m = np.tile([[32768,32768],[16384,49152]],(1600,1,1))
        fees = depths.values(m,y)
        self.assertTrue(np.all(fees[:,0]>fees[:,1]))
        np.testing.assert_array_equal(fees[:,4],fees[:,5])
        self.assertTrue((fees[:,9:]==0).all())

    def test_omission_and_window_requirement(self):
        t = np.ones((9,8,5))
        views = [(t.copy(),None) for _ in range(4)]
        self.assertTrue(depths.favorable(views))
        views[3][0][1:,:,2] = 0
        self.assertFalse(depths.favorable(views))
