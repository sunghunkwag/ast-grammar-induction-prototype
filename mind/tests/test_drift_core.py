"""Synthetic checks for the causal opportunity calculation of uncertainty dynamics."""
from itertools import product
from math import exp,pi,sqrt
import unittest

import numpy as np
from scipy.integrate import quad
from scipy.special import ndtr

from judge import drift


def stream(n):
    return np.random.default_rng(519).integers(0,2,n)


class Filter(unittest.TestCase):
    def test_projected_moments_against_quadrature(self):
        """Condition a correlated normal on the observation by direct integration."""
        config = drift._setup(drift.GRID[13:14],"standard",1)
        m,P,s = config[-1]
        x = np.array([1.,1.,0.,-1.,1.,-1.])
        rng = np.random.default_rng(77)
        A = rng.normal(size=(6,6))*.3
        cov = A@A.T+np.eye(6)*.25
        mean = rng.normal(size=6)
        slope = cov@x
        sigma = sqrt(x@slope)
        for bit in (0,1):
            h = 2*bit-1
            def moment(k):
                def integrand(t):
                    return t**k*exp(-.5*t*t)*ndtr(h*(x@mean+sigma*t))/sqrt(2*pi)
                return quad(integrand,-np.inf,np.inf,epsabs=1.e-13,epsrel=1.e-13)[0]
            p = moment(0)
            mu = moment(1)/p
            var = moment(2)/p-mu*mu
            m[0,0],P[0,0],s[0,0] = mean,cov,0.
            q = drift._advance([bit],[np.arange(16)],[np.tile(x,(16,1))],*config)
            self.assertEqual(q[0,0,0],np.clip(np.floor(65536*(p if bit else 1-p)+.5),512,65024))
            np.testing.assert_allclose(m[0,0],mean+slope*mu/sigma,atol=1.e-12,rtol=0)
            expected = cov+(var-1)*np.outer(slope,slope)/sigma**2+np.outer(x,x)/(512*(x@x))
            np.testing.assert_allclose(P[0,0],expected,atol=1.e-12,rtol=0)
            self.assertAlmostEqual(s[0,0],np.clip(-np.log2(p)-1,-1,3)/4,places=13)

    def test_causal_stencil(self):
        y = stream(103)
        ids,x = drift._design(y)
        self.assertEqual(len(set(ids.flat)),152)
        for t in range(len(y)):
            for k,w in enumerate(range(2,18)):
                self.assertEqual(ids[t,k],sum(range(2,w))+t%w)
                previous = [2*y[t-d]-1 if t>=d else 0 for d in (w,2*w,3*w)]
                local = [2*y[t-d]-1 if t%w>=d else 0 for d in (1,2)]
                self.assertEqual(x[t,k].tolist(),[1,*previous,*local])

    def test_variance_and_controls(self):
        modes = drift.MODES
        laws = np.tile(drift.GRID[-1],(len(modes),1))
        y = stream(1600)
        config = drift._setup(laws,modes,len(y))
        codes = drift._advance(y,*drift._design(y),*config)
        m,P,s = config[-1]
        self.assertEqual(codes.shape,(len(y),len(modes),16))
        self.assertEqual(codes.dtype,np.int32)
        self.assertGreaterEqual(codes.min(),512)
        self.assertLessEqual(codes.max(),65024)
        self.assertEqual(len({q.tobytes() for q in codes.transpose(1,0,2)}),len(modes))
        self.assertTrue(np.all(np.isfinite(np.linalg.cholesky(P))))
        np.testing.assert_array_equal(P,P.swapaxes(-2,-1))
        self.assertLessEqual(P.trace(axis1=-2,axis2=-1).max(),824.)
        self.assertTrue(((s>=-1)&(s<=3)).all())
        for a in m,P,s:
            np.testing.assert_array_equal(a[:,0],a[:,modes.index("point")])
        for mode in ("fixed","error","diagonal","scalar"):
            block = P[:,modes.index(mode)]
            np.testing.assert_array_equal(block,block*np.eye(6))
        np.testing.assert_array_equal(P[:,modes.index("fixed")],np.tile(4*np.eye(6),(152,1,1)))

    def test_restart_causality_and_batch_isolation(self):
        y = stream(197)
        modes = drift.MODES
        laws = np.tile(drift.GRID[-1],(len(modes),1))
        q = drift.members(y,laws,modes,wake=127)
        later = y.copy()
        later[127:] ^= 1
        other = drift.members(later,laws,modes)
        np.testing.assert_array_equal(q[:128],other[:128])
        self.assertTrue(np.any(q[128:]!=other[128:]))
        for i,name in enumerate(modes):
            np.testing.assert_array_equal(q[:,i],drift.members(y,laws[i:i+1],name)[:,0])
        np.testing.assert_array_equal(q[:,modes.index("constant")],
                                      drift.members(y,drift.GRID[-2:-1])[:,0])
        np.testing.assert_array_equal(q[:,modes.index("reverse")],
                                      drift.members(y,drift.GRID[-3:-2])[:,0])

    def test_readout_isolation(self):
        y = stream(105)
        ids,x = drift._design(y)
        def simulate(disturb):
            config = drift._setup(drift.GRID[-1:],"standard",len(y))
            mean,cov,surprise = config[-1]
            if disturb:
                mean[1] = 3
                cov[1] *= .125
                surprise[1] = -1
            return drift._advance(y,ids,x,*config)[:,0]
        change = simulate(True)!=simulate(False)
        self.assertTrue(change.any())
        self.assertFalse(change[ids!=1].any())

    def test_online_initialization_and_time_alignment(self):
        y = stream(128)
        laws = np.tile(drift.GRID[13],(len(y),2,1))
        laws[1:,1,0] = drift.GRID[-1,0]
        q = drift.members(y,laws,wake=71)
        np.testing.assert_array_equal(q[:,0],q[:,1])
        np.testing.assert_array_equal(q[:,0],drift.members(y,laws[0,:1])[:,0])
        laws[71:,1] = drift.GRID[-1]
        revised = drift.members(y,laws,wake=88)
        # Q first changes after tick 71. The earliest revisit is two ticks later.
        np.testing.assert_array_equal(q[:73],revised[:73])
        self.assertTrue(np.any(q[73:,1]!=revised[73:,1]))

    def test_thermal_fit_and_integer_rounding(self):
        rows = np.array(list(product((-4,-1,2),(-14,-9,-4),(-3,0,3))))
        np.testing.assert_array_equal(drift.GRID,256*rows)
        np.testing.assert_array_equal(drift.estimate(np.zeros(27)),drift.GRID[13])
        loss = np.full(27,8000)
        loss[0],loss[26] = 0,4
        expected = 256*(2*rows[0]+rows[26])/3
        np.testing.assert_array_equal(drift.estimate(loss),np.floor(expected+.5))
        observed = drift.estimate(np.tile(loss,(3,2,1)))
        self.assertEqual(observed.shape,(3,2,3))
        self.assertEqual(observed.dtype,np.int16)
        np.testing.assert_array_equal(observed[2,1],drift.estimate(loss))
        row = drift.GRID[13]
        np.testing.assert_array_equal(drift.average([row,row+1]),row+1)

    def test_stable_tails_and_invalid_states(self):
        loc,x = drift._design(np.array([1]))
        config = drift._setup(drift.GRID[13:14],"standard",1)
        mean,cov,_ = config[-1]
        mean[0,0,0] = -100
        q = drift._advance([1],loc,x,*config)
        self.assertEqual(q[0,0,0],512)
        self.assertTrue(np.isfinite(mean).all())
        self.assertGreater(mean[0,0,0],-100)
        cov[0,0,0,0] = -.01
        with self.assertRaises(ArithmeticError):
            drift._advance([1],loc,x,*config)

    def test_input_rejections(self):
        a = drift.GRID
        for bad in (np.zeros(1601),[],[1,2],[.1],[np.nan],np.ones((3,1))):
            with self.assertRaises(ValueError):
                drift.members(bad,a)
        for bad in (a.astype(float),a+1,a-1,a[0],a[:0],a[:,:2],a[None]):
            with self.assertRaises(ValueError):
                drift.members([0,1],bad)
        for bad in (dict(mode="unknown"),dict(mode=["static"]),dict(wake=0),dict(wake=2)):
            with self.assertRaises(ValueError):
                drift.members([0,1],a,**bad)
        for cost in (np.zeros(26),np.zeros((0,27)),np.full(27,-2),np.full(27,np.inf)):
            with self.assertRaises(ValueError):
                drift.estimate(cost)
