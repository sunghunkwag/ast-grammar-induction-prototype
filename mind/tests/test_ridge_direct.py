"""Synthetic checks of private prefix fits and posterior probabilities."""
from math import log2
import unittest

import numpy as np

from ridge import direct


def feature(y,t,w,mode):
    """Literal position calculation using only the available prefix."""
    j = t%w
    lag = (j+1)%w if mode==5 else j
    a = y[t-j-w+lag] if t>=w and mode!=8 else 0
    b = y[t-j-2*w+lag] if t>=2*w and mode not in (8,11) else 0
    c = y[t-1] if j>=1 and mode!=7 else 0
    d = y[t-2] if j>=2 and mode!=7 else 0
    if mode==9:
        return np.array([1,a,b,0,c,d,0,0,0,0],float)
    return np.array([1,a,b,a*b,c,d,c*d,a*c,b*c,a*d],float)


def literal(y,t,w,k,mode):
    """Solve by inversion after regenerating the earlier rows for a single tick."""
    s = (2*y[:t]-1).tolist()
    a,b,c,d = (8,)*4 if k==0 else tuple(1 if (k-1)&mask else 64 for mask in (1,2,4,8))
    initial = np.diag([8.,a,b,b,c,c,c,d,d,d])
    position = list(range(t%w,t,w))
    x = feature(s,t,w,mode)
    if mode==6:
        # For the diagonal control keep a full matrix, then discard covariance.
        inv = np.linalg.inv(initial)
        beta = np.zeros(10)
        for i in position:
            row = feature(s,i,w,mode)
            gain = inv@row/(1+row@inv@row)
            beta += gain*(s[i]-row@beta)
            inv = np.diag(np.diag(inv-np.outer(gain,row@inv)))
    else:
        X = np.array([feature(s,i,w,mode) for i in position]).reshape(-1,10)
        inv = np.linalg.inv(initial+X.T@X)
        beta = inv@X.T@np.asarray(s)[position]
    m = x@beta if mode==12 else x@beta/(1+x@inv@x)
    return m,max(512,min(65024,int(np.floor(32768*(1+m)+.50001))))


class DirectTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(2028)
        cls.y = rng.integers(2,size=91)
        cls.laws = rng.integers(17,size=(3,152),dtype=np.uint8)
        cls.q,cls.m = direct.normal(cls.y)
        cls.cache = direct.prepare(cls.y,cls.q)
        cls.v = direct.controls(cls.y,cls.laws[:2],cls.laws[2],cls.cache)

    def test_all_actions_directly(self):
        self.assertEqual(self.q.dtype,np.int32)
        self.assertEqual(self.m.dtype,np.float64)
        self.assertEqual(self.q.shape,(len(self.y),16,17))
        self.assertTrue((self.q[0]==32768).all())
        for t in (1,3,5,24,90):
            for w in (2,6,17):
                for k in range(17):
                    m,code = literal(self.y,t,w,k,4)
                    self.assertAlmostEqual(self.m[t,w-2,k],m,places=11)
                    self.assertEqual(self.q[t,w-2,k],code)

    def test_controls_and_tail(self):
        self.assertEqual(self.v.shape,(len(self.y),13,16))
        self.assertEqual(self.v.dtype,np.int32)
        for w in range(2,18):
            for t in (0,w-1,w,2*w+1,53,90):
                slot = sum(range(2,w))+t%w
                for mode in (0,2,4,5,6,7,8,9,10,11,12):
                    k = 0 if mode==0 else int(self.laws[{2:2,10:1}.get(mode,0),slot])
                    _,code = literal(self.y,t,w,k,mode)
                    self.assertEqual(self.v[t,mode,w-2],code,(t,w,k,mode))
        for j in range(13):
            if j!=4:
                self.assertTrue((self.v[:,j]!=self.v[:,4]).any())

    def test_online_and_uniform(self):
        for i,w in enumerate(range(2,18)):
            for j in range(w):
                fees = [0]+[1<<20]*16
                numerators = [1]*17
                for t in range(j,len(self.y),w):
                    candidates = self.q[t,i].tolist()
                    chosen = fees.index(min(fees))
                    self.assertEqual(self.v[t,1,i],candidates[chosen])
                    total = sum(numerators)
                    predicted = sum(m*q for m,q in zip(numerators,candidates,strict=True))
                    self.assertLessEqual(abs(total*int(self.v[t,3,i])-predicted),total)
                    for k,q in enumerate(candidates):
                        paid = q if self.y[t] else 65536-q
                        fees[k] += int(-log2(paid/65536)*(1<<20)+.5)
                        numerators[k] *= paid

    def test_posterior_and_law_order(self):
        r = direct.replay(self.y,self.laws,bank=self.q)
        np.testing.assert_array_equal(r["members"],self.v[:,[4,10,2]])
        self.assertEqual(direct.posterior(self.y,**r),3*len(self.y))
        altered = r["codes"].copy()
        altered[0,1] += 2
        with self.assertRaises(ArithmeticError):
            direct.posterior(self.y,r["members"],altered)

    def test_causality_and_reset(self):
        y = self.y.copy()
        y[43:] ^= 1
        q,m = direct.normal(y)
        np.testing.assert_array_equal(q[:44],self.q[:44])
        np.testing.assert_array_equal(m[:44],self.m[:44])
        with self.assertRaises(ValueError):
            direct.controls(y,self.laws[:2],self.laws[2],self.cache)
        with self.assertRaises(ValueError):
            direct.prepare(y,self.q)
        np.testing.assert_array_equal(direct.normal([1])[0],np.full((1,16,17),32768))

    def test_history_price_warmup_and_boundary(self):
        rng = np.random.default_rng(19)
        y = rng.integers(2,size=1024)
        q = rng.integers(512,65025,size=(1024,16,17),dtype=np.int32)
        totals = direct.counts(y,q)
        for w in range(2,18):
            for j in range(w):
                for k in (0,6,16):
                    price = 0
                    for t in range(j,len(y),w):
                        if t>=256:
                            p = int(q[t,w-2,k])
                            paid = p if y[t] else 65536-p
                            price += int(.5-log2(paid/65536)*(1<<20))
                    self.assertEqual(totals[sum(range(2,w))+j,k],price)
        self.assertEqual(direct.counts(y[:256],q[:256]).sum(),0)
        q[:256] = 65024
        np.testing.assert_array_equal(direct.counts(y,q),totals)

    def test_invalid_inputs(self):
        for y in ([],[0,2],[-1,1],np.zeros(1601)):
            with self.assertRaises(ValueError):
                direct.normal(y)
        with self.assertRaises(ValueError):
            direct.replay(self.y,np.full((1,152),17),self.q)
        with self.assertRaises(ValueError):
            direct.replay(self.y,self.laws,self.q[:-1])
        with self.assertRaises(ValueError):
            direct.counts(np.zeros(1025))
        with self.assertRaises(ValueError):
            direct.posterior(self.y,self.v,self.q)
