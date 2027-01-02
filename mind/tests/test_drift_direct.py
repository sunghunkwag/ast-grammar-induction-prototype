"""Independent posterior quadrature and raw-bit checks for uncertainty transfer."""
from hashlib import sha256
import unittest

import numpy as np
from scipy.integrate import quad_vec
from scipy.special import ndtr

from drift import direct
from judge import drift as production


class Direct(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(997621)
        self.y = self.rng.integers(0,2,203,dtype=np.uint8)

    def test_quadrature(self):
        # Integrate the likelihood times the first two moments of a Gaussian
        # conditional on its one-dimensional projection onto the feature row.
        m = self.rng.normal(0,.45,6)
        root = self.rng.normal(0,.3,(6,6))
        P = root@root.T+.17*np.eye(6)
        x = np.array([1.,1.,0.,-1.,1.,-1.])
        loc = x@m
        sd = np.sqrt(x@P@x)
        direction = P@x/sd
        conditional = P-np.outer(direction,direction)
        for h in (-1,1):
            def integrand(u):
                likelihood = ndtr(h*(loc+u*sd))
                mu = m+direction*u
                second = conditional+np.outer(mu,mu)
                return (likelihood*np.exp(-u*u/2)/np.sqrt(2*np.pi)
                        *np.r_[1.,mu,second.ravel()])

            integrals,err = quad_vec(integrand,-np.inf,np.inf,epsrel=1e-13)
            self.assertLess(err,1e-11)
            mass = integrals[0]
            expected = integrals[1:7]/mass
            cov = integrals[7:].reshape(6,6)/mass-np.outer(expected,expected)
            mean = m.copy()[None,None]
            variance = P.copy()[None,None]
            surprise = np.array([[.7]])
            r = direct._condition(mean,variance,surprise,x[None],np.array([h]),None)
            self.assertAlmostEqual(ndtr(h*r[0,0]),mass,places=13)
            np.testing.assert_allclose(mean[0,0],expected,rtol=0,atol=1e-13)
            np.testing.assert_allclose(variance[0,0],cov,rtol=0,atol=1e-13)
            self.assertAlmostEqual(surprise[0,0],(2.1+min(3,-np.log2(mass)-1))/4)

    def test_rare_error(self):
        m = np.full((1,1,6),-100.)
        P = np.eye(6)[None,None]
        s = np.zeros((1,1))
        direct._condition(m,P,s,np.ones((1,6)),np.ones(1),None)
        self.assertTrue(np.isfinite(m).all())
        self.assertGreater(np.linalg.eigvalsh(P).min(),0)
        self.assertEqual(s[0,0],.75)
        with self.assertRaises(ArithmeticError):
            direct._condition(m,-P,s,np.ones((1,6)),np.ones(1),None)

    def test_position_clocks(self):
        for length in (1,9,33,203):
            y = self.y[:length]
            ends,t,wi,x,h = direct._layout(y)
            np.testing.assert_array_equal(np.sort(16*t+wi),np.arange(16*length))
            np.testing.assert_array_equal(h,2.*y[t]-1)
            prior = None
            start = 0
            for j,end in enumerate(ends):
                rows = slice(start,end)
                w = wi[rows]+2
                np.testing.assert_array_equal(t[rows]//w,j)
                labels = w*20+t[rows]%w
                if prior is not None:
                    np.testing.assert_array_equal(labels,prior[:len(labels)])
                prior = labels
                start = end
            for i,col in enumerate(wi):
                w = col+2
                k = t[i]
                def read(j):
                    return 2.*y[j]-1 if j>=0 else 0.
                values = [1.,read(k-w),read(k-2*w),read(k-3*w),
                          read(k-1) if k%w>=1 else 0.,read(k-2) if k%w>=2 else 0.]
                self.assertEqual(x[i].tolist(),values)

    def test_grid_weights(self):
        np.testing.assert_array_equal(direct.GRID,production.GRID)
        loss = self.rng.uniform(0,1100,(2,60,27))
        loss[0,0] = 0.
        actual = direct.estimate(loss)
        self.assertEqual(actual.dtype,np.int16)
        np.testing.assert_array_equal(actual,production.estimate(loss))
        np.testing.assert_array_equal(actual[0,0],direct.GRID[13])
        costs = np.full((27,27),10000.)
        np.fill_diagonal(costs,0.)
        np.testing.assert_array_equal(direct.estimate(costs),direct.GRID)

    def test_codes_and_causality(self):
        modes = direct._MODES
        stream = self.rng.integers(direct.GRID[0],direct.GRID[-1]+1,
                                   (len(self.y),len(modes),3),dtype=np.int16)
        for params in (stream[0],stream):
            actual = direct.members(self.y,params,modes)
            expected = production.members(self.y,params,modes)
            self.assertEqual(actual.shape,(len(self.y),len(modes),16))
            self.assertEqual(actual.dtype,np.int32)
            self.assertEqual(sha256(actual.astype("<u2").tobytes()).digest(),
                             sha256(expected.astype("<u2").tobytes()).digest())
            y = self.y.copy()
            y[127:] ^= 1
            altered = direct.members(y,params,modes)
            np.testing.assert_array_equal(altered[:128],actual[:128])
            self.assertTrue((altered[128:]!=actual[128:]).any())
        fixed = np.broadcast_to(stream[:1],stream.shape).copy()
        fixed[1:,:,0] = stream[1:,:,0]
        np.testing.assert_array_equal(direct.members(self.y,fixed,modes),
                                      direct.members(self.y,fixed[0],modes))

    def test_malformed(self):
        for y in ([],[1,2],[np.nan],np.ones(1601),[[0,1]]):
            with self.assertRaises(ValueError):
                direct.members(y,direct.GRID)
        for params in (direct.GRID[:0],direct.GRID[:,:2],direct.GRID.astype(float),
                       direct.GRID+1,direct.GRID[None]):
            with self.assertRaises(ValueError):
                direct.members(self.y,params)
        for modes in ("bogus",["static"]):
            with self.assertRaises(ValueError):
                direct.members(self.y,direct.GRID,modes)
        for prices in (np.zeros(28),np.full(27,np.inf),np.full(27,-1.)):
            with self.assertRaises(ValueError):
                direct.estimate(prices)
