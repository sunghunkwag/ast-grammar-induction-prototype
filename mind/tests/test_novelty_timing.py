from itertools import product
from math import log2,prod
import unittest
import numpy as np

from novelty import timing


class TimingTest(unittest.TestCase):
    def test_exact_conditioning(self):
        rng = np.random.default_rng(5152)
        for n in range(9):
            left = rng.integers(1,256,n).tolist()
            weights = {}
            for y in product((0,1),repeat=n):
                weights[y] = prod((q if t else 256-q)/256 for t,q in zip(y,left))
            for y,p in weights.items():
                count = sum(v for z,v in weights.items() if sum(z)==sum(y))
                np.testing.assert_allclose(timing.split(left,y),[-log2(p),-log2(p/count),-log2(count)],atol=1e-12)

    def test_forced_and_tail(self):
        total = np.array([[1,0,0,0,0],[2,1,0,0,0],[0,1,1,2,1],[1,1,1,1,1],[1]*5])
        g = np.array([0,1,4,3,-1]),None,total,np.zeros(5,int)
        a = np.full((32,4),97,dtype=np.uint8)
        b = np.full_like(a,142)
        x = timing.trials(g,a,b)
        np.testing.assert_array_equal(x[:,:2],[[2,0],[2,0],[0,0],[2,1]])
        np.testing.assert_allclose(x[:,2],x[:,4],atol=1e-12)
        np.testing.assert_allclose(x[:,2],x[:,7],atol=1e-12)

    def test_omission_and_drift(self):
        a = np.zeros((9,8,4,9))
        timing.validate(a)
        a[0,0,2,3] = 1.
        with self.assertRaises(ValueError):
            timing.validate(a)
        v = np.ones((9,8,2,5))
        self.assertEqual(timing.checks(v),[True,True])
        v[0,:,1,2] = -7
        self.assertEqual(timing.checks(v),[True,False])
