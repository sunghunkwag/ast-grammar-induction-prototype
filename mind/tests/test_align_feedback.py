"""Counterfactual updates leave simultaneous issued actions and forecasts alone."""
import unittest

import numpy as np

from align import feedback as effect
from judge import align


class Feedback(unittest.TestCase):
    def test_endpoint_identity(self):
        rng = np.random.default_rng(123)
        y = rng.integers(0,2,256,dtype=np.uint8)
        for rule in (np.arange(16),rng.integers(0,20,16),np.zeros(16,dtype=int)):
            p = effect.intervene(y,rule)
            np.testing.assert_array_equal(p,effect.replay(y,rule))
            fixed = np.zeros((1,16),dtype=int)
            np.testing.assert_array_equal(p[:,30],align.predict(y,fixed)[:,0])
            np.testing.assert_array_equal(p[:,15],align.predict(y,rule[None])[:,0])
            np.testing.assert_array_equal(p[:,0],align.predict(y,rule[None],"teacher")[:,0])
            row = effect.decompose(y,p)
            if not rule.any():
                self.assertFalse(row["matrix"].any())
            p[64,1] += 1
            with self.assertRaises(ValueError):
                effect.decompose(y,p)

    def test_controlled_change(self):
        y = np.random.default_rng(19).integers(0,2,80,dtype=np.uint8)
        q = effect.intervene(y,np.full(16,18))
        self.assertTrue((q[64,:30]==q[64,0]).all())
        for k in range(16):
            np.testing.assert_array_equal(q[64:65+k,k],q[64:65+k,15])
            pivot = effect.ORDER[1,k]
            np.testing.assert_array_equal(q[64:80-k,pivot],q[64:80-k,0])
        y[69:] ^= 1
        np.testing.assert_array_equal(effect.intervene(y,np.full(16,18))[:70],q[:70])

    def test_checks(self):
        p = np.tile(np.array([200,199,204,203])*(1<<20),(9,8,1))
        m = np.zeros((9,8,2,15,15),int)
        m[:,:,:,0,1] = 4*(1<<20)
        c = np.zeros((16,9,2,325,3))
        c[:,:,1,[315,324,319],2] = [200,199,203]
        v = effect.analyze(p,m,c)
        self.assertTrue(v["persistent"] and v["dominant"])
        page = effect.render(dict(price=p,matrix=m,analysis=v,cpu_s=1,elapsed_s=1))
        self.assertIn("Later from back",page)
        m[:,:,1,0,:2] = np.array([2,2])*(1<<20)
        self.assertFalse(effect.analyze(p,m,c)["persistent"])
        m[4,0,1,1,14] += 1
        with self.assertRaises(ValueError):
            effect.analyze(p,m,c)

    def test_omission(self):
        p = np.tile(np.array([200,198,202,200])*(1<<20),(9,8,1))
        p[0,:,[2,3]] += 1<<20
        m = np.zeros((9,8,2,15,15),int)
        m[:,:,:,0,1]=2*(1<<20)
        m[0,:,:,0,1] += 1<<20
        c = np.zeros((16,9,2,325,3))
        c[:,:,1,[315,324,319],2] = [200,198,200]
        c[:,0,1,319,2] = 201
        v = effect.analyze(p,m,c)
        self.assertFalse(v["dominant"])
        self.assertTrue(v["persistent"])
