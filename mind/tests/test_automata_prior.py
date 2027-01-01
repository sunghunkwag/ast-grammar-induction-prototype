"""Synthetic checks of EM, telescoping, and the arbitrary-prior upper estimate."""
from math import fsum, log, log2
import unittest

import numpy as np

from automata.prior import diagnostic,fit


class ProgramPrior(unittest.TestCase):
    def test_scalar_responsibilities(self):
        rng = np.random.default_rng(7)
        for width in (5,513):
            raw = rng.uniform(.01,1.,size=(7,width))
            before = raw.copy()
            w = [1/width]*width
            for _ in range(16):
                resp = []
                for key in raw:
                    terms = [a*b for a,b in zip(key,w,strict=True)]
                    scale = fsum(terms)
                    resp.append([t/scale for t in terms])
                w = [.999*fsum(col)/7+.001/width for col in zip(*resp,strict=True)]
            actual = fit(np.log(raw))
            np.testing.assert_allclose(actual,w,rtol=2e-13)
            self.assertAlmostEqual(actual.sum(),1.)
            self.assertTrue(np.all(actual>=.001/width-1e-16))
            np.testing.assert_array_equal(raw,before)

    def test_empty_and_offset(self):
        for width in (5,513):
            uniform = np.full(width,1/width)
            np.testing.assert_array_equal(fit(np.empty((0,width))),uniform)
            rows = np.linspace(-1.,-5.,width)[None,:]
            np.testing.assert_array_equal(fit(rows,steps=0),uniform)
            np.testing.assert_allclose(fit(rows,mix=1.),uniform)
            np.testing.assert_allclose(fit(rows-1800),fit(rows),rtol=1e-10)
            loss,slack,rounding = diagnostic(np.empty((0,width)),uniform,3,[0,1,1],[.5]*3)
            self.assertEqual((loss,slack),(3.,0.))
            self.assertAlmostEqual(rounding,3*log2(1+1/16384))

    def test_keys_and_tangent(self):
        # Three separate keys, one transition per key, equal first bits.
        rows = np.array([[.125,.5,.875],[.25,.5,.75],[.25,.5,.75]])
        w = np.array([.5,.3,.2])
        mix = rows@w
        y = np.array([0,0,0,1,1,1])
        p = np.r_[np.full(3,.5),mix]
        result = diagnostic(np.log(rows),w,3,y,p)
        self.assertEqual(result.dtype,np.float64)
        loss,slack,allowance = result
        self.assertAlmostEqual(loss,3-fsum(map(log2,mix)))
        self.assertAlmostEqual(slack,(fsum(rows[:,2]/mix)-3)/log(2))
        self.assertAlmostEqual(allowance,6*log2(1+1/16384))
        # Program 2 maximizes every row and therefore the joint objective.
        best = 3-fsum(map(log2,rows[:,2]))
        self.assertLessEqual(loss-best,slack)
        with self.assertRaises(ValueError):
            diagnostic(np.log(rows),w,3,y,p[::-1]+.01)

    def test_telescope_after_underflow(self):
        # A long recurring key with both change and repeat outcomes.
        y = np.arange(1600)//2%2
        changed = y[1:]!=y[:-1]
        rates = np.array([.125,.875,.25,.75,.5])
        likelihood = np.where(changed[:,None],rates,1-rates)
        row = np.log(likelihood).sum(axis=0,keepdims=True)
        self.assertTrue(np.all(np.exp(row)==0.))
        w = fit(row,steps=128,mix=.00001)
        posterior = w.copy()
        p = [.5]
        for i,increment in enumerate(likelihood):
            change = float(posterior@rates)
            p.append(1-change if y[i] else change)
            posterior *= increment
            posterior /= posterior.sum()
        loss,slack,allowance = diagnostic(row,w,1,y,p)
        self.assertAlmostEqual(loss,-fsum(log2(v if bit else 1-v)
                                         for bit,v in zip(y,p,strict=True)),places=7)
        self.assertGreaterEqual(slack,0.)
        self.assertAlmostEqual(allowance,1600*log2(1+1/16384))

    def test_bad_inputs(self):
        for bad in (np.ones(2),np.empty((3,0)),[[np.nan]],[[np.inf]]):
            with self.assertRaises(ValueError):
                fit(bad)
        for count,mix in ((-1,.01),(5,-.01),(4,np.nan)):
            with self.assertRaises(ValueError):
                fit([[0]],steps=count,mix=mix)
        with self.assertRaises(ValueError):
            diagnostic([[-log(2)]],[.9],1,[0,1],[.5,.5])
        with self.assertRaises(ValueError):
            diagnostic([[-log(2)]],[1.],0,[0,1],[.5,.5])


if __name__=="__main__":
    unittest.main()
