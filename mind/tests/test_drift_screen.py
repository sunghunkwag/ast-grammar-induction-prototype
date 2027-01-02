"""Prospective checks using synthetic streams only."""
import unittest

import numpy as np

from drift import direct, screen, verify
from judge import drift


class Study(unittest.TestCase):
    def setUp(self):
        self.y = np.random.default_rng(182).integers(2,size=1600)
        self.t = drift.GRID[np.random.default_rng(41).integers(27,size=(9,8))]

    def test_all_subsets_and_leave_one_out(self):
        fitted = screen.all_fits(self.t,3)
        self.assertEqual(len(fitted),136)
        np.testing.assert_array_equal(fitted,verify.refits({"training":self.t},3))
        self.t[3] = drift.GRID[0]
        other = screen.all_fits(self.t,3)
        np.testing.assert_array_equal(fitted[:-1],other[:-1])
        np.testing.assert_array_equal(other[-1],drift.GRID[0])
        self.assertFalse(np.array_equal(fitted[-1],other[-1]))

    def test_historical_costs(self):
        row = screen.train(self.y[:1024])
        self.assertEqual(row["grid_loss"].shape,(27,))
        np.testing.assert_array_equal(row["training"],direct.estimate(row["grid_loss"]))
        self.assertEqual(row["learning"][0],row["grid_loss"][13])
        self.assertTrue((row["historical_correct"]<=1024).all())
        self.assertTrue((row["historical_correct"]>0).all())

    def test_disclosure_boundary(self):
        # First replay update. Tick 256 is scored before its label can affect any path.
        y = self.y[:312].copy()
        original,_ = screen.scratch(y)
        y[256:] ^= 1
        changed,_ = screen.scratch(y)
        np.testing.assert_array_equal(original[:257],changed[:257])
        self.assertTrue(np.any(original[257:]!=changed[257:],axis=0).all())
        np.testing.assert_array_equal(original[:256,0],original[:256,3])
        np.testing.assert_array_equal(original[0],32768)

    def test_support_and_query_use_the_same_paths(self):
        laws = screen.all_fits(self.t,2)
        a = screen.fragment(self.y,laws,False)
        b = screen.fragment(self.y,laws,True)
        self.assertEqual(a["extra"].shape,(8,1600,16))
        np.testing.assert_array_equal(a["extra"],b["extra"])
        np.testing.assert_array_equal(b["trace"][:8],screen.home.price(self.y,a["extra"][:,:,5].T))
        self.assertEqual(b["final_controls"].shape,(3,3))
        self.assertEqual(b["member_tags"].shape,(9,16))
        self.assertTrue((b["extra"][:,:2]==32768).all())

    def test_work(self):
        d = screen.work()
        self.assertEqual(d["historical_width_ticks"],72*28*1024*16)
        self.assertEqual(d["external_prices"],127641600)
        self.assertEqual(d["retention_width_ticks"],20643840)
        self.assertEqual(d["transfer_bytes_per_fit"],6)
        self.assertEqual(d["private_state_scalars"],6536)
        self.assertEqual(d["replay_width_ticks"],18*(512+768+1024+1280+1536+1600)*16)
        self.assertEqual(len(set(screen.LABELS)),284)
        self.assertEqual(screen.OFFSETS,(17625,17825))
        self.assertEqual(screen.MODES,drift.MODES[1:])
