"""Synthetic intervention, gradient, and state-copy checks for feature transfer."""
import math
import unittest

import numpy as np

from judge import featurefit as bank


def scalar(y,w,M,mode,states=False):
    """Literal single-width reader with no vectorized history indexing."""
    z = np.zeros((w,13))
    previous,word = [],[]
    trace,wire = [],[]
    for bit in y:
        j = len(word)
        offset = j+int(mode=="displaced")
        center = [previous[-i][offset%w] if len(previous)>=i else 0 for i in range(1,5)]
        around = [previous[-1][(offset+i)%w] if previous else 0 for i in (-1,1,-2,2)]
        left = [word[-k] if j>=k else 0 for k in (1,2,3)]
        x = np.array([1]+center+around+left,dtype=float)
        if mode=="no_prefix":
            x[-3:] = 0
        elif mode=="no_past":
            x[1:9] = 0
        elif mode=="permuted":
            x = np.r_[1,x[:0:-1]]
        hidden = x if mode=="raw" else M@x
        if mode not in ("raw","linear"):
            hidden = np.tanh(hidden)
        feature = np.r_[1,hidden]
        trace.append((z[j].copy(),x))
        p = 1/(1+math.exp(-z[j]@feature))
        wire.append(max(512,min(65024,math.floor(65536*p+.5+.00001))))
        if mode!="no_update":
            z[j] += feature*((int(bit)-p)/8)
        word.append(2*int(bit)-1)
        if len(word)==w:
            previous.append(word)
            word = []
    return trace if states else np.array(wire)


class FeatureBank(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(1097)
        cls.y = rng.integers(2,size=770)
        cls.maps = rng.integers(-4200,4201,size=(3,12,12),dtype=np.int16)

    def test_differentiate_through_warmup(self):
        y = self.y[:81]
        M = bank.initial()
        L,g = bank.objective(y,M,warmup=73)
        detached,constant = bank.objective(y,M,warmup=73,detached=True)
        self.assertEqual(L,detached)
        self.assertGreater(np.linalg.norm(g-constant),.001)
        rng = np.random.default_rng(45)
        for index in range(6):
            v = rng.standard_normal((12,12))
            v /= np.linalg.norm(v)
            eps = 2.e-6
            up = bank.objective(y,M+eps*v,73)[0]
            down = bank.objective(y,M-eps*v,73)[0]
            self.assertAlmostEqual((up-down)/(2*eps),np.sum(v*g),places=8)
        # One-bit loss has no dependence on M before any private updates.
        start,grad = bank.objective(y[:1],M,warmup=0)
        self.assertAlmostEqual(start,math.log(2))
        self.assertFalse(grad.any())

    def test_detached_holds_the_actual_readouts_fixed(self):
        M = bank.initial()
        y = self.y[:59]
        trajectories = [scalar(y,w,M,"standard",states=True) for w in range(2,18)]
        z,x = map(np.stack,zip(*(r for traj in trajectories for r in traj[43:]),strict=True))
        label = np.tile(y[43:],16)
        def frozen(A):
            logit = z[:,0]+(np.tanh(x@A.T)*z[:,1:]).sum(axis=1)
            return np.mean(np.logaddexp(0.,(1-2*label)*logit))
        loss,g = bank.objective(y,M,warmup=43,detached=True)
        self.assertAlmostEqual(loss,frozen(M),places=13)
        for j,k in ((0,0),(3,2),(7,9),(11,11)):
            E = np.zeros_like(M)
            E[j,k] = 1.e-6
            self.assertAlmostEqual(g[j,k],(frozen(M+E)-frozen(M-E))/2.e-6,places=8)

    def test_adam_and_final_iterate(self):
        M = bank.initial()
        expected = np.random.default_rng(1729).integers(0,2,size=(12,12))
        np.testing.assert_array_equal(M,(2*expected-1)/4)
        y = self.y[:310]
        full,losses = bank.fit(y)
        self.assertEqual(full.dtype,np.int16)
        self.assertEqual(losses.shape,(9,))
        self.assertTrue(np.isfinite(losses).all())
        m = np.zeros_like(M)
        v = np.zeros_like(M)
        for i in range(1,9):
            loss,g = bank.objective(y,M)
            self.assertAlmostEqual(loss,losses[i-1],places=13)
            m += .1*(g-m)
            v += .001*(g*g-v)
            M -= .04*(m/(1-.9**i))/(np.sqrt(v/(1-.999**i))+1.e-8)
            M = np.maximum(-2,np.minimum(2,M))
            if i==1:
                first = bank.fit(y,steps=1)[0]
                np.testing.assert_array_equal(first,np.floor(4096*M+.5))
        self.assertAlmostEqual(losses[-1],bank.objective(y,M)[0],places=13)
        np.testing.assert_array_equal(full,np.floor(4096*M+.5))
        detached,_ = bank.fit(y,detached=True)
        self.assertTrue(np.any(full!=detached))
        self.assertTrue(np.any(full!=first))

    def test_average_integers_and_ties(self):
        vals = np.array([-3,-2,-1,0,1,2,3,4])
        A = np.resize(vals,(12,12)).astype(np.int16)
        maps = np.stack([A,np.zeros_like(A)])
        np.testing.assert_array_equal(bank.average(maps),np.floor(A/2+.5))
        # A signed 16-bit accumulator would overflow in both directions.
        maps = np.full((64,12,12),8192,dtype=np.int16)
        maps[:,::2] *= -1
        np.testing.assert_array_equal(bank.average(maps),maps[0])

    def test_all_interventions_and_noop(self):
        y = self.y[:81]
        baseline = bank.members(y,self.maps)
        self.assertEqual(baseline.shape,(81,3,16))
        self.assertEqual(baseline.dtype,np.int32)
        self.assertTrue((baseline[0]==32768).all())
        for mode in ("standard","raw","no_prefix","no_past","displaced",
                     "linear","no_update","permuted"):
            q = bank.members(y,self.maps,mode)
            for i,w in enumerate((2,7,17)):
                ref = scalar(y,w,self.maps[i]/4096.,mode)
                np.testing.assert_array_equal(q[:,i,w-2],ref)
            if mode!="standard":
                self.assertTrue(np.any(q!=baseline),mode)
            if mode=="no_update":
                self.assertTrue((q==32768).all())
            if mode=="raw":
                np.testing.assert_array_equal(q[:,0],q[:,1])

    def test_restart_suffix_and_map_isolation(self):
        y = self.y
        changed = y.copy()
        changed[648:] ^= 1
        for mode in ("standard","displaced","linear"):
            q = bank.members(y,self.maps,mode,wake=648)
            np.testing.assert_array_equal(q,bank.members(y,self.maps,mode))
            np.testing.assert_array_equal(q[:,1:2],bank.members(y,self.maps[1:2],mode))
            v = bank.members(changed,self.maps,mode)
            np.testing.assert_array_equal(v[:649],q[:649])
            self.assertTrue(np.any(q[649:]!=v[649:]))
            self.assertTrue((q>=512).all() and (q<=65024).all())

    def test_reject_bad_stream_and_state(self):
        for y in ([],[1,4],np.zeros(1601)):
            with self.assertRaises(ValueError):
                bank.members(y,self.maps)
        for invalid in (self.maps[0],self.maps[:0],self.maps.astype(float),
                        np.full((1,12,12),-32768,dtype=np.int16)):
            with self.assertRaises(ValueError):
                bank.average(invalid)
            with self.assertRaises(ValueError):
                bank.members(self.y,invalid)
        with self.assertRaises(ValueError):
            bank.fit(self.y,warmup=len(self.y))
        with self.assertRaises(ValueError):
            bank.objective(self.y,np.full((12,12),np.nan))
        with self.assertRaises(ValueError):
            bank.members(self.y,self.maps,mode="invalid")
        with self.assertRaises(ValueError):
            bank.members(self.y,self.maps,wake=0)
