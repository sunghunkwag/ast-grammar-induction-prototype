"""Cross the independent delayed training and private count implementations."""
import unittest

import numpy as np

from horizon import screen,direct,verify
from judge import horizon as net


class JointTest(unittest.TestCase):
    def test_refit(self):
        rng = np.random.default_rng(414)
        t = rng.integers(-200,200,(9,8,4,16,16))
        t = t@t.swapaxes(-1,-2)
        primary,other = screen.fits(t,3)
        p,q = verify.refit(t,3)
        np.testing.assert_array_equal(primary,p)
        np.testing.assert_array_equal(other,q)
        t[3] = 0
        b,c = screen.fits(t,3)
        np.testing.assert_array_equal(primary[:-1],b[:-1])
        np.testing.assert_array_equal(other[:-1],c[:-1])
        np.testing.assert_array_equal(b[-1],net.axis())

    def test_queue_and_counts(self):
        y = np.random.default_rng(713).integers(0,2,1024,dtype=np.uint8)
        t = net.train(y,wake=648)
        np.testing.assert_array_equal(t,direct.train(y))
        p = net.fit(t)
        np.testing.assert_array_equal(p,direct.fit(t))
        np.testing.assert_array_equal(net.random_map(),direct.random_map())
        np.testing.assert_array_equal(net.addresses(y,p),direct.addresses(y,p))
        for mode in ("horizon","read","write"):
            a = net.members(y,p,mode)
            b = direct.members(y,p,mode,wake=648)
            np.testing.assert_array_equal(a,b)
        q = screen.issue(y,net.members(y,p),True)
        verify.wake(y,p[0],q[:,0])
        np.testing.assert_array_equal(screen.retained(y,p),screen.retained(y,p,direct,True))

    def test_replay(self):
        y = np.random.default_rng(794).integers(0,2,384,dtype=np.uint8)
        a = net.controls(y)
        b = direct.controls(y)
        np.testing.assert_array_equal(a,b)
        np.testing.assert_array_equal(a[:128,0],a[:128,1])
        self.assertTrue(np.any(a[128:,0]!=a[128:,1]))
        for n in (127,128,129,258):
            z = y.copy()
            z[n:] ^= 1
            np.testing.assert_array_equal(a[:n+1],direct.controls(z)[:n+1])

    def test_history_inventory(self):
        rows = [np.full((9 if j<2 else 1,7),i*10+j) for i,j in screen.RETAIN]
        r = screen.retention(rows)
        for w in range(9):
            a = [10*i+j for i in range(9) if i!=w for j in range(2)]
            np.testing.assert_array_equal(r[w,0,0],a)
            np.testing.assert_array_equal(r[w,-1,1,:2],[10*w,10*w+1])
            np.testing.assert_array_equal(r[w,-1,2,:2],[10*w+6,10*w+7])
            self.assertFalse(r[w,:,1:,2:].any())

    def test_controls_can_change(self):
        rng = np.random.default_rng(1234)
        y = rng.integers(0,2,1600,dtype=np.uint8)
        p = net.fit(net.train(rng.integers(0,2,1024,dtype=np.uint8)))
        bank = np.concatenate([net.members(y,p),net.members(y,p[:1],"read"),
                               net.members(y,p[:1],"write"),net.controls(y)],axis=1)
        q = screen.mixed(y,bank)
        for part in [q[:200],q[800:]]:
            self.assertTrue(np.any(part[:,1:]!=part[:,:1],axis=0).all())
