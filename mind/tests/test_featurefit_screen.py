"""Synthetic integration checks for historical isolation and adaptation timing."""
import unittest
from unittest.mock import patch

import numpy as np

from featurefit import direct,screen
from judge import featurefit as net


class Screen(unittest.TestCase):
    def test_solutions(self):
        rng = np.random.default_rng(592)
        y = rng.integers(2,size=291)
        for detached in (False,True):
            a,v = net.fit(y,detached)
            b,u = direct.fit(y,detached)
            np.testing.assert_array_equal(a,b)
            np.testing.assert_allclose(v,u,atol=1.e-11,rtol=0)
        maps = rng.integers(-3000,3001,(5,12,12),dtype=np.int16)
        for mode in ("standard","raw",*screen.MODES):
            q = net.members(y,maps,mode=mode,wake=157)
            p = direct.members(y,maps,mode=mode)
            np.testing.assert_array_equal(p,q)

    def test_exclusion_and_aggregation(self):
        x = np.random.default_rng(34).integers(-2048,2049,(9,8,2,12,12),dtype=np.int16)
        a = screen.all_fits(x,1)
        self.assertEqual(a.shape,(145,12,12))
        for i in (*range(8),*screen.ROUND):
            cols = [j for j in range(8) if screen.SUBSETS[i]>>j&1]
            want = np.delete(x,1,axis=0)[:,cols,0].mean(axis=(0,1))
            np.testing.assert_array_equal(a[i],np.floor(want+.5))
        x[1] = 0
        b = screen.all_fits(x,1)
        np.testing.assert_array_equal(np.delete(a,135,axis=0),np.delete(b,135,axis=0))
        self.assertFalse(np.any(b[135]))
        np.testing.assert_array_equal(b[-1],direct.average(np.delete(x,1,axis=0)[:,:,1].reshape(-1,12,12)))

    def test_live_prefix_only(self):
        rng = np.random.default_rng(85)
        y = rng.integers(2,size=549)
        y2 = y.copy()
        y2[512:] ^= 1
        def start(bits):
            return net.members(bits,(4096*net.initial()).astype(np.int16)[None])
        with patch.object(net,"fit",wraps=net.fit) as fitter:
            a,t = screen.replay(y,start(y),1)
            self.assertEqual([len(c.args[0]) for c in fitter.call_args_list],[256,512])
            self.assertEqual([c.kwargs["warmup"] for c in fitter.call_args_list],[64,128])
        b,u = screen.replay(y2,start(y2),1)
        np.testing.assert_array_equal(a[:513],b[:513])
        np.testing.assert_array_equal(t,u)
        self.assertTrue((a[513:]!=b[513:]).any())

    def test_intervention_and_prefix_inventory(self):
        rng = np.random.default_rng(880)
        y = rng.integers(2,size=89)
        laws = rng.integers(-2000,2001,(145,12,12),dtype=np.int16)
        q = screen.fragment(y,laws,True)
        s = screen.fragment(y,laws,False)
        np.testing.assert_array_equal(q["extra"],s["extra"])
        self.assertEqual(q["extra"].shape,(8,len(y),13))
        np.testing.assert_array_equal(q["member_tags"][:8],s["member_tags"])
        self.assertTrue((q["extra"][:,:,10]==32768).all())
        np.testing.assert_array_equal(q["tags"][:8],screen.tags(q["extra"][:,:,4].T))
        np.testing.assert_array_equal(q["tags"][-1],screen.tags(q["extra"][0,:,2:3])[0])
        np.testing.assert_array_equal(q["extra"][:,:,[1,3]],q["extra"][:,:,[3,12]])

    def test_budget_and_wire(self):
        self.assertEqual(screen.work()["external_prices"],16*9*2*1600*248)
        self.assertEqual(screen.work()["transfer_bytes_per_fit"],288)
        self.assertEqual(screen.OFFSETS,(16825,17025))
        with self.assertRaises(ValueError):
            screen.mixed(np.zeros(5),np.zeros((5,1,16),dtype=np.int32))
