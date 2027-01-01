"""Synthetic panels isolate the registered paths and forward decisions."""
import unittest

import numpy as np

from causes import score
from span import score as old


def panel():
    p = np.tile([120.,460.,6400-5504-51200/65536],(16,9,2,64,1))
    h = np.tile(np.array([f"{i:064x}" for i in range(64)],dtype="S64"),(16,9,2,1))
    return p,h


class Scoring(unittest.TestCase):
    def test_membership(self):
        self.assertEqual(len(set(score.LABELS)),64)
        self.assertEqual(score.LABELS[:51],old.LABELS[:51])
        self.assertEqual(len(score.PAIRS),len(set(score.PAIRS)))
        self.assertEqual(set().union(*score.MENUS.values()),set(range(61)))
        self.assertEqual(score.MENUS["full"],list(range(56)))
        self.assertEqual(score.MENUS["null"],[*range(55),56])
        x = np.full((64,64),300.)
        np.fill_diagonal(x,0.)
        a,b = score._bound(x)
        self.assertEqual(np.flatnonzero(a==0).tolist(),[*range(55),61])
        self.assertEqual(np.flatnonzero(a>b).tolist(),[55,62,63])

    def test_strict_boundary(self):
        x,h = panel()
        x[:,:,1,63,2] -= 128
        self.assertEqual(score.summarize(x,h)["decision"],"implement")
        x[1,0,1,63,2] = np.nextafter(x[1,0,1,63,2],np.inf)
        self.assertEqual(score.summarize(x,h)["decision"],"omit")

    def test_hindsight_and_control_leave_support_unchanged(self):
        x,h = panel()
        x[...,61:,2] -= 120
        x[...,57:61,2] -= 180
        x[:,:,1,55,2] -= 200
        p = score.summarize(x,h)["pooled"]
        self.assertEqual(p["gain_bits"],80*144)
        self.assertEqual(p["full_changed_base"],0)
        self.assertEqual(p["full_growth_selected"],0)
        self.assertEqual(p["forward_full_vs_base_pct"],0)

    def test_foreign_selection_windows_and_two_omissions(self):
        x,h = panel()
        x[:,[0,7],0,55,2] -= 5
        x[:,[0,7],1,55] -= np.array([9,9,6])
        d = score.summarize(x,h)
        p = d["pooled"]
        self.assertEqual((p["full_growth_selected"],p["full_changed_base"]),(32,32))
        self.assertEqual(d["other_seven"]["opportunity_pct"],0)
        self.assertEqual(d["other_seven"]["forward_full_vs_base_pct"],0)
        np.testing.assert_allclose([s["seed"]["mean"] for s in d["windows"]["one"]],np.array([9/25,0,-3/100])*2/9)
        self.assertEqual(len(d["grouped_95"]["opportunity_pct"]["means"]),8)

    def test_corrupt_panel(self):
        x,h = panel()
        with self.assertRaises(ValueError):
            score.summarize(x[:15],h)
        x[4,0,0,9,1] = np.nan
        with self.assertRaises(ValueError):
            score.summarize(x,h)
