"""Synthetic integration checks for historical isolation and adaptation timing."""
import unittest
from unittest.mock import patch

import numpy as np

from metastep import direct,screen
from judge import metastep as net


class Screen(unittest.TestCase):
    def test_solutions(self):
        rng = np.random.default_rng(592)
        y = rng.integers(2,size=291)
        for kind in range(5):
            a,v = net.fit(y,kind)
            b,u = direct.fit(y,kind)
            np.testing.assert_array_equal(a,b)
            np.testing.assert_allclose(v,u,atol=1.e-11,rtol=0)
        maps = rng.integers(-3000,3001,(5,8),dtype=np.int16)
        for mode in ("standard",*screen.MODES):
            q = net.members(y,maps,mode=mode,wake=157)
            p = direct.members(y,maps,mode=mode)
            np.testing.assert_array_equal(p,q)

    def test_exclusion_and_aggregation(self):
        x = np.random.default_rng(34).integers(-2048,2049,(9,8,5,8),dtype=np.int16)
        a = screen.all_fits(x,1)
        self.assertEqual(a.shape,(169,8))
        for i in (*range(8),*screen.ROUND):
            cols = [j for j in range(8) if screen.SUBSETS[i]>>j&1]
            want = np.delete(x,1,axis=0)[:,cols,0].mean(axis=(0,1))
            np.testing.assert_array_equal(a[i],np.floor(want+.5))
        x[1] = 0
        b = screen.all_fits(x,1)
        np.testing.assert_array_equal(np.delete(a,135,axis=0),np.delete(b,135,axis=0))
        self.assertFalse(np.any(b[135]))
        np.testing.assert_array_equal(b[-1],direct.average(np.delete(x,1,axis=0)[:,:,1].reshape(-1,8)))

    def test_live_prefix_only(self):
        rng = np.random.default_rng(85)
        y = rng.integers(2,size=549)
        y2 = y.copy()
        y2[512:] ^= 1
        def start(bits):
            return net.members(bits,np.zeros((1,8),dtype=np.int16))
        with patch.object(net,"fit",wraps=net.fit) as fitter:
            a,t = screen.replay(y,start(y),1)
            self.assertEqual([len(c.args[0]) for c in fitter.call_args_list],[256,512])
            self.assertEqual([c.kwargs["steps"] for c in fitter.call_args_list],[1,1])
        b,u = screen.replay(y2,start(y2),1)
        np.testing.assert_array_equal(a[:513],b[:513])
        np.testing.assert_array_equal(t,u)
        self.assertTrue((a[513:]!=b[513:]).any())

    def test_intervention_and_prefix_inventory(self):
        rng = np.random.default_rng(880)
        y = rng.integers(2,size=89)
        laws = rng.integers(-2000,2001,(169,8),dtype=np.int16)
        q = screen.fragment(y,laws,True)
        s = screen.fragment(y,laws,False)
        np.testing.assert_array_equal(q["extra"],s["extra"])
        self.assertEqual(q["extra"].shape,(8,len(y),13))
        np.testing.assert_array_equal(q["member_tags"][:8],s["member_tags"])
        self.assertTrue((q["extra"][:,:,12]==q["extra"][:1,:,12]).all())
        np.testing.assert_array_equal(q["tags"][:8],screen.tags(q["extra"][:,:,3].T))
        np.testing.assert_array_equal(q["tags"][-1],screen.tags(q["extra"][0,:,0:1])[0])
        np.testing.assert_array_equal(q["extra"][:,:,[1,2]],q["extra"][:,:,[2,12]])

    def test_budget_and_wire(self):
        self.assertEqual(screen.work()["external_prices"],16*9*2*1600*261)
        self.assertEqual(screen.work()["transfer_bytes_per_fit"],16)
        self.assertEqual(screen.OFFSETS,(17225,17425))
        with self.assertRaises(ValueError):
            screen.mixed(np.zeros(5),np.zeros((5,1,16),dtype=np.int32))
