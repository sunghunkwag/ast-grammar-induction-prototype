"""Synthetic checks of independent forward sensitivities and packed clocks."""
import unittest

import numpy as np

from featurefit import direct as baseline
from judge import metastep as production
from metastep import direct


class Direct(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(2381)
        self.y = rng.integers(0,2,193,dtype=np.int8)
        self.params = rng.uniform(-.4,.4,8)
        self.policies = rng.integers(-1817,1817,(4,8),dtype=np.int16)

    def test_packing(self):
        for size,start in ((1,0),(11,3),(83,8),(193,83),(193,188)):
            y = self.y[:size].astype(float)
            order,slices,clock,w,_,bits = direct._layout(y,start)
            np.testing.assert_array_equal(np.sort(16*clock+w),np.arange(16*start,16*size))
            np.testing.assert_array_equal(bits,y[clock])
            for j,(s,h) in enumerate(slices):
                np.testing.assert_array_equal((clock[s]-start)//(w[s]+2),j)
                np.testing.assert_array_equal(clock[s]%(w[s]+2),direct._POSITION[order[h]])
                np.testing.assert_array_equal(w[s]+2,direct._WIDTH[order[h]])

    def test_tangents_and_one_step_credit(self):
        y = self.y[:43]
        for kind in range(5):
            loss,g = direct.objective(y,self.params,kind=kind)
            other,b = production.objective(y,self.params,kind=kind)
            self.assertAlmostEqual(loss,other,places=13)
            np.testing.assert_allclose(g,b,rtol=1e-11,atol=1e-13)
            if kind==4:
                # The current coefficient determining retention cannot
                # change the readout until a later write uses that memory.
                self.assertEqual(g[7],0.)
                self.assertGreater(abs(direct.objective(y,self.params)[1][7]),1e-8)
                continue
            h = 1.e-5
            def scalar(t):
                return direct.objective(y,t,kind)[0]
            numerical = [(scalar(self.params+step)-scalar(self.params-step))/(2*h)
                         for step in np.eye(8)*h]
            np.testing.assert_allclose(g,numerical,rtol=3.e-6,atol=2.e-9)

    def test_adam_and_signed_ties(self):
        for kind in range(5):
            steps = kind if kind else 4
            a,x = direct.fit(self.y[:61],kind,steps)
            b,y = production.fit(self.y[:61],kind,steps)
            self.assertEqual(a.dtype,np.int16)
            np.testing.assert_array_equal(a,b)
            np.testing.assert_allclose(x,y,atol=1.e-13,rtol=0.)
            if kind in (2,3):
                np.testing.assert_array_equal(a[[2,4,5,6,7]],0)
        rows = np.tile(np.arange(-3,5,dtype=np.int16),(2,1))
        rows[1] += 1
        np.testing.assert_array_equal(direct.average(rows),rows[1])
        np.testing.assert_array_equal(direct.average(rows[[0,1,0]]),rows[0])

    def test_restarts_and_changed_suffixes(self):
        y = self.y.copy()
        y[111:] ^= 1
        for mode in ("standard","memoryless","no_momentum","no_surprise","scrambled"):
            q = direct.members(self.y,self.policies,mode)
            np.testing.assert_array_equal(q,direct.members(self.y,self.policies,mode,wake=111))
            np.testing.assert_array_equal(q,production.members(self.y,self.policies,mode))
            np.testing.assert_array_equal(q[:112],direct.members(y,self.policies,mode)[:112])
            self.assertEqual(q.dtype,np.int32)
        initial = (4096*baseline.initial()).astype(np.int16)
        np.testing.assert_array_equal(direct.members(self.y,np.zeros((1,8),np.int16)),
                                      baseline.members(self.y,initial[None]))

    def test_boundedness(self):
        for bad in ([],[0,2],np.zeros(1601),np.array([0,np.nan])):
            with self.assertRaises(ValueError):
                direct.fit(bad)
        for bad in (self.policies.astype(float),self.policies[:0],self.policies[:,1:],
                    np.full((1,8),-8193,dtype=np.int16),np.zeros((257,8),dtype=np.int16)):
            with self.assertRaises(ValueError):
                direct.members(self.y,bad)
            with self.assertRaises(ValueError):
                direct.average(bad)
        with self.assertRaises(ValueError):
            direct.members(self.y,self.policies,mode="unknown")
        with self.assertRaises(ValueError):
            direct.members(self.y,self.policies,wake=len(self.y))
        with self.assertRaises(ValueError):
            direct.objective(self.y,np.full(8,np.nan))
        with self.assertRaises(ValueError):
            direct.fit(self.y,steps=5)
        with self.assertRaises(ValueError):
            direct.fit(self.y,kind=-1)
