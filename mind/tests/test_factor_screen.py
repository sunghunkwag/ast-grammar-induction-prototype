"""Cross independent implementations using synthetic observations only."""
import unittest
import numpy as np

from factor import direct,screen,verify
from judge import factor as net


def bits(t,seed=321):
    return np.random.default_rng(seed).integers(0,2,t,dtype=np.uint8)


class FactorChecks(unittest.TestCase):
    def test_refit_and_exclusion(self):
        rng = np.random.default_rng(234)
        t = np.zeros((9,8,7,8,29),np.int64)
        for w in range(2,9):
            k = 1+w*(w-1)//2
            t[:,:,w-2,:w,:k] = rng.integers(20,1500,(9,8,w,k))
        primary,other = screen.fits(t,3)
        self.assertEqual(primary.shape,(136,7,8))
        self.assertEqual(other.shape,(9,5,7,8))
        p,q = verify.refit(t,3)
        np.testing.assert_array_equal(primary,p)
        np.testing.assert_array_equal(other,q)
        t[3] = 0
        b,c = screen.fits(t,3)
        np.testing.assert_array_equal(primary[:-1],b[:-1])
        np.testing.assert_array_equal(other,c)
        self.assertFalse(b[-1].any())

    def test_train_and_history(self):
        y = bits(1024)
        t = net.train(y)
        self.assertEqual(t.shape,(7,8,29))
        np.testing.assert_array_equal(t,direct.train(y))
        # Nonstationary and strongly dependent synthetic source.
        y[24:] = np.resize(y[:24],1000)
        t = np.stack([t,net.train(y),net.train(bits(1024,4))])
        np.testing.assert_array_equal(t[1],direct.train(y))
        for mode in ("factor","ordered","reverse","forest"):
            p = net.fit(t,mode)
            np.testing.assert_array_equal(p,direct.fit(t,mode))
            for op in ("shuffle","strip"):
                np.testing.assert_array_equal(net.transform(p,op),direct.transform(p,op))
            a = net.members(y,p)
            np.testing.assert_array_equal(a,direct.members(y,p))
            q = screen.issue(y,a,True)
            verify.wake(y,p[1],q[:,1])
            np.testing.assert_array_equal(screen.retained(y,p),screen.retained(y,p,direct,True))

    def test_controls(self):
        y = bits(455,111)
        a = net.controls(y)
        b = direct.controls(y)
        np.testing.assert_array_equal(a,b)
        for w in range(2,9):
            np.testing.assert_array_equal(a[:32*w,0,w-2],a[:32*w,1,w-2])
        self.assertTrue(np.any(a[256:,0]!=a[256:,1]))
        # Flip current and future bits. Even a hidden parent must have no effect.
        for n in (0,37,63,64,65,191,255,256,397):
            z = y.copy()
            z[n:] ^= 1
            np.testing.assert_array_equal(a[:n+1],direct.controls(z)[:n+1])

    def test_posterior(self):
        y = bits(128)
        x = np.random.default_rng(630).integers(1,65536,(128,3,7),dtype=np.int32)
        q = screen.issue(y,x,True)
        q[11,2] += 3
        with self.assertRaises(ValueError):
            screen.posterior(y,x,q)

    def test_history_inventory(self):
        rows = [np.full((9 if j<2 else 1,7),i*10+j) for i,j in screen.RETAIN]
        r = screen.retention(rows)
        for w in range(9):
            a = [10*i+j for i in range(9) if i!=w for j in range(2)]
            np.testing.assert_array_equal(r[w,0,0],a)
            np.testing.assert_array_equal(r[w,-1,1,:2],[10*w,10*w+1])
            np.testing.assert_array_equal(r[w,-1,2,:2],[10*w+6,10*w+7])
            self.assertFalse(r[w,:,1:,2:].any())
