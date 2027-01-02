"""Synthetic independent checks for learned-map replay and differentiation."""
from math import exp,floor,log1p
import unittest

import numpy as np

from featurefit import direct


def _inputs(history,w,mode):
    """Read only prior observations. Future bits are absent even in memory."""
    t = len(history)
    j = t%w
    x = [1.]
    for lag,offset in ((1,0),(2,0),(3,0),(4,0),(1,-1),(1,1),(1,-2),(1,2)):
        column = (j+offset+(mode=="displaced"))%w
        address = t-j-lag*w+column
        x.append(history[address] if address>=0 and mode!="no_past" else 0.)
    for lag in (1,2,3):
        x.append(history[t-lag] if j>=lag and mode!="no_prefix" else 0.)
    if mode=="permuted":
        x[1:] = x[:0:-1]
    return np.array(x)


def _literal(y,M,mode="standard",frozen=None):
    """Scalar reference. Freezing a second readout tests the detached gradient."""
    cost = np.empty((len(y),16))
    codes = np.empty((len(y),16),dtype=np.int32)
    for w in range(2,18):
        history = []
        z = np.zeros((w,13))
        for t,bit in enumerate(y.tolist()):
            x = _inputs(history,w,mode)
            hidden = x if mode=="raw" else M@x
            if mode not in ("raw","linear"):
                hidden = np.tanh(hidden)
            f = np.r_[1.,hidden]
            j = t%w
            score = z[j]@f
            p = 1/(1+exp(-score))
            cost[t,w-2] = log1p(exp((1-2*bit)*score))
            codes[t,w-2] = min(65024,max(512,floor(65536*p+.5+.00001)))
            if frozen is not None:
                f = np.r_[1.,np.tanh(frozen@x)]
                p = 1/(1+exp(-z[j]@f))
            if mode!="no_update":
                z[j] += (bit-p)*f/8
            history.append(2*bit-1.)
    return cost,codes


class DirectChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(9476)
        cls.y = rng.integers(2,size=91)
        cls.maps = rng.integers(-7400,7401,size=(3,12,12),dtype=np.int16)
        cls.M = rng.normal(0,.26,(12,12))
        cls.direction = rng.normal(size=(12,12))
        cls.direction /= np.linalg.norm(cls.direction)

    def test_independent_prefix_readout_and_interventions(self):
        rows = {}
        for mode in ("standard","raw","displaced","no_prefix","no_past",
                     "linear","no_update","permuted"):
            q = direct.members(self.y,self.maps,mode=mode)
            self.assertEqual(q.shape,(len(self.y),3,16))
            self.assertEqual(q.dtype,np.int32)
            for k in (0,2):
                _,expected = _literal(self.y,self.maps[k]/4096.,mode)
                np.testing.assert_array_equal(q[:,k],expected)
            rows[mode] = q
        for name,v in rows.items():
            if name!="standard":
                self.assertTrue(np.any(v!=rows["standard"]))
        np.testing.assert_array_equal(rows["raw"][:,0],rows["raw"][:,2])
        self.assertTrue(np.all(rows["no_update"]==32768))

    def test_warmup_adjoint_and_detached_finite_difference(self):
        # One scored bit forces all update-path derivatives through warmup.
        for warmup in (0,90):
            gradients = []
            for detached in (False,True):
                measured,g = direct.objective(self.y,self.M,warmup,detached)
                def loss(m):
                    values,_ = _literal(self.y,m,frozen=self.M if detached else None)
                    return values[warmup:].mean()
                self.assertAlmostEqual(measured,loss(self.M),places=13)
                epsilon = 1e-5
                up = loss(self.M+epsilon*self.direction)
                down = loss(self.M-epsilon*self.direction)
                self.assertAlmostEqual((up-down)/(2*epsilon),np.sum(g*self.direction),places=8)
                gradients.append(g)
            self.assertGreater(np.linalg.norm(gradients[0]-gradients[1]),1e-5)

    def test_fit_loss_and_quantization(self):
        M = np.random.default_rng(1729).integers(0,2,size=(12,12))*.5-.25
        np.testing.assert_array_equal(direct.initial(),M)
        first,g = direct.objective(self.y,M,24)
        first_update = M-.04*g/(np.abs(g)+1e-8)
        q,row = direct.fit(self.y,steps=1,warmup=24)
        self.assertEqual(q.dtype,np.int16)
        np.testing.assert_array_equal(q,np.floor(first_update*4096+.5))
        np.testing.assert_allclose(row,[first,direct.objective(self.y,first_update,24)[0]],
                                   rtol=0,atol=1e-13)
        full,loss = direct.fit(self.y,warmup=24)
        detached,other = direct.fit(self.y,detached=True,warmup=24)
        self.assertEqual(loss.shape,(9,))
        self.assertEqual(other[0],loss[0])
        self.assertTrue((full!=detached).any())
        self.assertTrue((loss[1:]!=other[1:]).all())

    def test_rounding_of_negative_ties(self):
        maps = np.stack([np.full((12,12),-8192,dtype=np.int16),
                         np.full((12,12),8191,dtype=np.int16)])
        self.assertTrue((direct.average(maps)==0).all())
        maps[1] -= 2
        self.assertTrue((direct.average(maps)==-1).all())
        np.testing.assert_array_equal(direct.average(self.maps),
            np.floor(self.maps.astype(float).mean(axis=0)+.5))

    def test_restart_strict_prefix_and_batch_boundaries(self):
        y = np.resize(self.y,1600)
        before = direct.members(y,self.maps,wake=648)
        y[648:] ^= 1
        after = direct.members(y,self.maps)
        np.testing.assert_array_equal(before[:649],after[:649])
        self.assertTrue(np.any(before[649:]!=after[649:]))
        np.testing.assert_array_equal(direct.members(y[:111],self.maps),before[:111])
        group = direct.members(self.y,np.concatenate([self.maps]*6))
        np.testing.assert_array_equal(group[:,:3],group[:,15:])
        np.testing.assert_array_equal(group[:,:3],before[:len(self.y)])

    def test_boundaries_and_nonfinite_inputs(self):
        for y in (np.zeros(1601),[1,2],[],[np.nan]):
            with self.assertRaises(ValueError):
                direct.members(y,self.maps)
        for a in (self.maps[:,:10],self.maps.astype(float),np.full_like(self.maps,8193)):
            with self.assertRaises(ValueError):
                direct.average(a)
        with self.assertRaises(ValueError):
            direct.objective(self.y,np.full((12,12),np.inf),warmup=0)
        with self.assertRaises(ValueError):
            direct.fit(self.y,warmup=len(self.y))
        with self.assertRaises(ValueError):
            direct.members(self.y,self.maps,mode="unknown")
        with self.assertRaises(ValueError):
            direct.members(self.y,self.maps,wake=-1)
