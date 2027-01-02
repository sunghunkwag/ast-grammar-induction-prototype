"""Synthetic agreement of the opportunity judge and independent alignment replay."""
import unittest

import numpy as np

from align import screen,direct,capacity,verify
from judge import align as primary


class AlignmentScreen(unittest.TestCase):
    def test_destination_exclusion(self):
        table = np.random.default_rng(510).integers(1,500,(9,8,16,20))
        a,b = screen.fits(table,4)
        c,d = verify.refit(table,4)
        np.testing.assert_array_equal(a,c)
        np.testing.assert_array_equal(b,d)
        self.assertTrue(np.all(b==b[:,:1]))
        table[4] = 1
        e,f = screen.fits(table,4)
        np.testing.assert_array_equal(a[:-1],e[:-1])
        np.testing.assert_array_equal(b[:-1],f[:-1])
        self.assertTrue((e[-1]==0).all())

    def test_fragment(self):
        rng = np.random.default_rng(330)
        y = rng.integers(0,2,1600,dtype=np.uint8)
        stats = rng.integers(1,1000,(9,8,16,20))
        laws,flat = screen.fits(stats,1)
        q = screen.fragment(y,laws,flat,True)
        self.assertEqual(q["extra"].shape,(8,1600,13))
        self.assertTrue((q["action_counts"].sum(axis=1)==1536).all())
        np.testing.assert_array_equal(q["tags"][:8],screen.tags(q["extra"][:,:,7].T))
        np.testing.assert_array_equal(q["tags"][-1],screen.tags(q["extra"][:,:,0].T)[0])
        verify.wake(y,laws[7],q["extra"][7,:,7])
        alt = screen.fragment(y,laws,flat,False,direct)
        np.testing.assert_array_equal(q["extra"],alt["extra"])
        self.assertAlmostEqual(q["bounds"][0],q["trace"][:-1,2].min()-1e-6,places=7)

    def test_block_bound_and_normalization(self):
        rng = np.random.default_rng(238)
        y = rng.integers(0,2,160,dtype=np.uint8)
        paths = rng.integers(8192,57345,(160,135))
        paths[:64]=32768
        a = capacity.measure(y,paths)
        np.testing.assert_array_equal(a,verify.envelopes(y,paths))
        self.assertTrue(a[2]<a[1]<a[0] and a[2]<a[3])
        same = np.broadcast_to(paths[:,:1],paths.shape)
        self.assertEqual(len(set(capacity.measure(y,same))),1)
        paths[7,1]=0
        with self.assertRaises(ValueError):
            capacity.measure(y,paths)

    def test_ceiling(self):
        q = np.full((16,9,312),6400-float(capacity.CHARGE))
        b = np.full((9,4),q[0,0,0]-128)
        self.assertFalse(capacity.analyze(b,q)["below"])
        b[0] = np.nextafter(b[0],np.inf)
        self.assertTrue(capacity.analyze(b,q)["below"])
        self.assertFalse(capacity.analyze(b,q)["all_omissions_below"])
        self.assertIn("16 bits",capacity.render(b,q))
        b[1,0] -= 1
        with self.assertRaises(ValueError):
            capacity.analyze(b,q)

    def test_retention_and_omissions(self):
        rng = np.random.default_rng(452)
        y = rng.integers(0,2,1024,dtype=np.uint8)
        t = screen.training(y)
        np.testing.assert_array_equal(t["training"],direct.train(y))
        laws = rng.integers(0,20,(7,16))
        q = screen.retained(y,laws)
        np.testing.assert_array_equal(q,screen.retained(y,laws,direct))
        self.assertTrue((q>=64*(1<<20)).all())
        rows = [np.tile(q,(9 if j<2 else 1,1)) for i,j in screen.RETAIN]
        ret = screen.retention(rows)
        for g,n in enumerate((16,2,2)):
            self.assertTrue((ret[:,:,g,:n]==q[:,None]).all())
            self.assertFalse(ret[:,:,g,n:].any())

    def test_prefix(self):
        y = np.random.default_rng(253).integers(0,2,160,dtype=np.uint8)
        rules = np.arange(16)[None]
        for read in (primary,direct):
            for mode in ("align","flat","single","short","shuffle","teacher"):
                a = read.predict(y,rules,mode)
                for cut in (64,77,125):
                    z = y.copy()
                    z[cut:] ^= 1
                    np.testing.assert_array_equal(a[:cut+1],read.predict(z,rules,mode)[:cut+1])
