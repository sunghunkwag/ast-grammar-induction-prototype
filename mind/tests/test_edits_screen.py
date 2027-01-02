"""Synthetic causal and intervention checks on the full opportunity engine."""
import unittest
from unittest.mock import patch

import numpy as np

from edits import direct,screen,verify


def fixtures():
    rng = np.random.default_rng(1114)
    y = rng.integers(2,size=1600)
    s = rng.integers(-1000000,1000000,size=(9,8,3,8,4,2),dtype=np.int64)
    s[...,1] = rng.integers(1,150,size=s[...,1].shape)
    return y,s


class Edits(unittest.TestCase):
    def test_policy(self):
        _,s = fixtures()
        for w in range(9):
            u,v = screen.fits(s,w)
            a,b = verify.refit(s,w)
            np.testing.assert_array_equal(u,a)
            np.testing.assert_array_equal(v,b)
            self.assertEqual(u.shape,(136,3,8,4))
            s2 = s.copy()
            s2[w] = 0
            x,z = screen.fits(s2,w)
            np.testing.assert_array_equal(x[:-1],u[:-1])
            np.testing.assert_array_equal(z,v)
            self.assertFalse(x[-1].any())

    def test_all_paths(self):
        y,s = fixtures()
        laws,flat = screen.fits(s,3)
        a = screen.fragment(y,laws,flat,False,direct)
        with patch.object(screen.capacity,"measure",return_value=np.zeros(5)):
            b = screen.fragment(y,laws,flat,True)
        for k,value in a.items():
            np.testing.assert_array_equal(value,b[k])
        self.assertEqual(b["extra"].shape,(8,1600,13))
        self.assertEqual(b["trials"].shape,(8,13,3,2,9))
        np.testing.assert_array_equal(b["trace"][:8],screen.home.price(y,a["extra"][:,:,7].T))
        np.testing.assert_array_equal(b["trace"][-1],screen.home.price(y,a["extra"][0,:,[0]].T)[0])
        np.testing.assert_array_equal(b["extra"][:,:256,7],b["extra"][:,:256,5])
        np.testing.assert_array_equal(b["trials"][:,5],0)
        np.testing.assert_array_equal(b["trials"][:,9,1:],0)
        np.testing.assert_array_equal(b["trials"][:,10,:,1],0)

    def test_delayed_survival_and_payments(self):
        g = np.zeros((13,16,73,8),dtype=np.int64)
        g[1,:,0,0] = 777
        g[2,:,0,0] = -111
        g[11,:,1,0] = 123
        g[12,:,1,0] = 17
        rule = np.zeros((1,3,8,4),dtype=np.int64)
        a,b = screen.engine.schedule(g,rule,return_actions=True)
        t = screen.trials(g,a,b,"edit")[0]
        np.testing.assert_array_equal(t[0,0],16*np.array([1,1,1,1,0,0,777,-111,128]))
        np.testing.assert_array_equal(t[1,0],16*np.array([10,10,1,1,1,0,123,17,64]))
        a[2] = 0
        with self.assertRaises(ValueError):
            screen.trials(g,a,b,"edit")

    def test_fold_membership(self):
        data = [np.full((9 if j<2 else 1,7),10*i+j) for i,j in screen.RETAIN]
        t = screen.retention(data)
        for w in range(9):
            np.testing.assert_array_equal(t[w,3,0],[10*i+j for i in range(9) if i!=w for j in (0,1)])
            np.testing.assert_array_equal(t[w,0,1,:2],[10*w,10*w+1])
            np.testing.assert_array_equal(t[w,4,2,:2],[10*w+6,10*w+7])

    def test_historical_prices(self):
        y,s = fixtures()
        x = screen.training(y[:1024])
        v = screen.training(y[:1024],direct)
        for k in x:
            np.testing.assert_array_equal(x[k],v[k])
        self.assertEqual(x["training"][...,1].sum(),7*73*8*16)
        laws = screen.fits(s,1)[0][screen.KEEP]
        np.testing.assert_array_equal(screen.retained(y[:211],laws),
                                      screen.retained(y[:211],laws,direct,True))
