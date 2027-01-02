"""Synthetic checks for whole paths, window changes and extra outcome mass."""
from fractions import Fraction
import math
import unittest

import numpy as np

from featurefit import envelope as env


def archive(y,q):
    prices = np.zeros((136,3))
    actual = np.where(y[:,None],q,65536-q)
    for i,t in enumerate([200,800,1600]):
        prices[:135,i] = -np.log2(actual[:t]/65536.).sum(axis=0)
    # Keep Local much cheaper than any foreign candidate to detect leakage
    # into the set of 135. The dedicated fallback tests set Base explicitly.
    prices[-1] = [3.,5.,8.]
    a = dict(trace=np.tile(prices,(9,1,1)),
             costs=np.tile([200.,800.,1600.],(16,9,2,255,1)))
    x = dict(envelope=np.tile(env.measure(y,q),(9,1,1)))
    return x,a


class FeatureEnvelope(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.y = np.arange(1600)%2
        q = np.full((1600,135),32768,dtype=np.int32)
        # Two unique paths. Map 134 is right throughout windows one and
        # three. All others are right in the second window.
        q[2:] = 16384
        q[200:800] = 49152
        q[:,-1] = 65536-q[:,0]
        cls.q = np.where(cls.y[:,None],q,65536-q)
        cls.x,cls.a = archive(cls.y,cls.q)

    def test_exact_extrema_and_windows(self):
        env.validate(self.x,self.a)
        v = self.x["envelope"][0]
        r = math.log2(4/3)
        np.testing.assert_allclose(v[:,env.WHOLE],[2+198*r,1200,800*r])
        np.testing.assert_allclose(v[:,env.WORST],[398,600*r,1600])
        np.testing.assert_allclose(v[:,env.WINDOW],[2+198*r,600*r,800*r])
        np.testing.assert_array_equal(v[:,env.HIGH],[398,1200,1600])
        np.testing.assert_array_equal(v[:,env.WINDOW],v[:,env.BIT])
        np.testing.assert_array_equal(v[:,env.NORMAL],[200,600,800])
        np.testing.assert_array_equal(v[:,env.SPREAD],[198,600,800])
        np.testing.assert_allclose(v[:,env.EXTRA],np.array([198,600,800])*math.log2(1.5))
        np.testing.assert_array_equal(v,env.measure(1-self.y,65536-self.q[:,::-1]))

    def test_switching_inside_windows(self):
        q = np.full_like(self.q,16384)
        q[:2] = 32768
        q[2::2,0] = 49152
        q[3::2,-1] = 49152
        x,a = archive(np.ones(1600),q)
        env.validate(x,a)
        v = x["envelope"][0]
        np.testing.assert_array_equal(v[:,env.WHOLE],v[:,env.WINDOW])
        self.assertTrue((v[:,env.BIT]<v[:,env.WINDOW]).all())
        np.testing.assert_allclose(v[:,env.BIT]+v[:,env.EXTRA],v[:,env.NORMAL])

    def test_uniform_and_asymmetric_normalization(self):
        q = np.full_like(self.q,32768)
        y = np.ones(1600,dtype=bool)
        v = env.measure(y,q)
        np.testing.assert_array_equal(v[:,env.NORMAL],[200,600,800])
        np.testing.assert_array_equal(v[:,[env.EXTRA,env.SPREAD]],np.zeros((3,2)))
        q[2:,-1] = 49152
        v = env.measure(y,q)
        self.assertAlmostEqual(v[:,env.NORMAL].sum(),2+1598*math.log2(5/3),9)
        self.assertAlmostEqual(v[:,env.EXTRA].sum(),1598*math.log2(5/4),9)
        self.assertAlmostEqual(v[:,env.BIT].sum(),2+1598*math.log2(4/3),9)

    def test_per_visit_fallback_and_omissions(self):
        a = dict(self.a,costs=self.a["costs"].copy())
        # Only the first visit to Weather can benefit. Column 246 is outside
        # Base. Support and the control beyond 246 must not change the result.
        a["costs"][:,:,1,245] = [1.,2.,3.]
        a["costs"][0,3,1,245] = [200.,800.,1600.]
        a["costs"][:,:,0,245:] = [1.,2.,3.]
        a["costs"][:,:,1,246:] = [1.,2.,3.]
        rows = env.savings(self.x,a)
        self.assertEqual(len(rows),10)
        self.assertEqual(rows[4],[0]*5)
        self.assertEqual(rows[0][3],0)
        self.assertEqual(rows[0][4],rows[0][2])
        self.assertEqual(rows[0][1],rows[0][2])
        self.assertEqual(rows[0][2]*9,rows[1][2]*8)
        price = sum(map(Fraction,self.x["envelope"][3,:,env.BIT].tolist()))
        self.assertEqual(rows[0][2],100*(1600-price)/(144*(1600+Fraction(env.CHARGE))))
        self.assertLess(rows[0][0],rows[0][1])
        text = env.render(self.x,a)
        self.assertIn("| Weather | 0.000000%",text)
        self.assertIn("1,944,000",text)

    def test_drift_rejected(self):
        for k in range(8):
            with self.subTest(k=k):
                v = self.x["envelope"].copy()
                v[1,0,k] += 0.5
                with self.assertRaises(ValueError):
                    env.validate(dict(envelope=v),self.a)
        for key in ("trace","costs"):
            with self.assertRaises(ValueError):
                env.validate(self.x,dict(self.a,**{key:self.a[key][:-1]}))

    def test_inputs(self):
        with self.assertRaises(ValueError):
            env.measure(self.y,self.q[:,:134])
        with self.assertRaises(ValueError):
            env.measure(self.y,self.q.astype(float))
        with self.assertRaises(ValueError):
            env.measure(self.y+1,self.q)
        for t,code in ((1,32769),(2,511),(1599,65025)):
            q = self.q.copy()
            q[t,-1] = code
            with self.assertRaises(ValueError):
                env.measure(self.y,q)
