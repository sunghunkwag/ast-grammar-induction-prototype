"""Synthetic gate, eligibility, selection and paired-window interventions."""
import unittest

import numpy as np

from metastep import score as previous
from drift import score,verify


def panel():
    x = np.tile([120.,460.,6400-5504-51200/65536],(16,9,2,284,1))
    h = np.tile(np.array([f"{i:064x}" for i in range(284)],dtype="S64"),(16,9,2,1))
    return x,h


class DriftScore(unittest.TestCase):
    def test_membership(self):
        self.assertEqual(len(set(score.LABELS)),284)
        self.assertEqual(score.LABELS[:268],previous.LABELS[:268])
        self.assertEqual(score.WINDOWS,("step","local_step","replay_feature","ridge",*score.LABELS[268:273],*score.LABELS[274:]))
        self.assertEqual(len(set(score.PAIRS)),len(score.PAIRS))
        self.assertEqual(set().union(*score.MENUS.values()),set(range(284)))
        self.assertEqual(score.MENUS["previous"],list(range(268)))
        self.assertEqual(score.MENUS["full"],list(range(274)))
        self.assertEqual(score.MENUS["null"],[*range(273),274])
        self.assertEqual(score.MENUS["restricted_full"],list(range(6,274)))
        x = np.full((284,284),300.)
        np.fill_diagonal(x,0.)
        base,expanded = score._bound(x)
        self.assertEqual(np.flatnonzero(base==0).tolist(),list(range(273)))
        self.assertEqual(np.flatnonzero(expanded<base).tolist(),[273])

    def test_exact_gate(self):
        x,h = panel()
        x[:,:,1,273,2] -= 128
        self.assertEqual(score.summarize(x,h)["decision"],"implement")
        x[0,0,1,273,2] = np.nextafter(x[0,0,1,273,2],np.inf)
        self.assertEqual(score.summarize(x,h)["decision"],"omit")

    def test_ablations_and_order_fits_stay_out_of_full(self):
        x,h = panel()
        x[...,274:,2] -= 180
        x[:,:,1,273,2] -= 120
        p = score.summarize(x,h)["pooled"]
        self.assertEqual(p["gain_bits"],120*144)
        self.assertEqual(p["full_changed_base"],0)
        self.assertEqual(p["full_drift_selected"],0)
        self.assertEqual(p["forward_full_vs_base_pct"],0)

    def test_support_lock_windows_and_panel_pairing(self):
        x,h = panel()
        x[:,0,0,273,2] -= 1
        x[:,0,1,273] -= np.array([9,9,6])
        x[:8,0,1,273,2] += 2
        x[8:,0,1,273,2] -= 2
        d = score.summarize(x,h)
        p = d["pooled"]
        self.assertEqual((p["full_drift_selected"],p["full_changed_base"]),(16,16))
        self.assertAlmostEqual(p["full_bpb25"],119/25)
        self.assertAlmostEqual(p["forward_full_vs_base_pct"],100*6/(9*6400))
        self.assertEqual(d["omit_ranges"]["opportunity_pct"][0],0)
        for key in score.WINDOWS:
            w = d["windows"][key]
            np.testing.assert_allclose([r["seed"]["mean"] for r in w],np.array([9/25,0,-3/100])/9)
            np.testing.assert_allclose(w[-1]["panel"]["means"],[-3/900]*8)

    def test_duplicate_paths_and_support_ties(self):
        x,h = panel()
        x[...,274,2] -= 1
        h[...,274] = h[...,0]
        d = score.summarize(x,h)
        p = d["pooled"]
        self.assertEqual(p["null_scramble_drift_selected"],144)
        self.assertEqual(p["null_changed_base"],0)
        self.assertEqual(p["full_drift_selected"],0)
        self.assertEqual(d["duplicate_query"],144)
        self.assertEqual(d["duplicate_causal"],288)
        self.assertEqual(d["duplicate_within"],288)

    def test_weather_sensitivity_cannot_replace_gate(self):
        x,h = panel()
        x[:,:,1,273,2] -= 128
        x[:,3,1,273,2] += 10
        x[:,3,0,273,2] -= 1
        d = score.summarize(x,h)
        self.assertEqual(d["decision"],"omit")
        self.assertEqual(d["without_weather"]["opportunity_pct"],2.)
        self.assertEqual(d["without_weather"]["full_drift_selected"],0)
        self.assertEqual(d["pooled"]["full_drift_selected"],16)

    def test_independent_fallback(self):
        x,h = panel()
        x[::2,:,1,273,2] -= 202.
        x[::2,:,0,273,2] -= 1.
        x[1::2,:,0,274,2] -= 2.
        d = score.summarize(x,h)
        verify.bounds(d,x,h)
        d["decision"] = "implement"
        with self.assertRaises(ValueError):
            verify.bounds(d,x,h)

    def test_invalid_panel(self):
        x,h = panel()
        with self.assertRaises(ValueError):
            score.summarize(x[:15],h)
        x[4,0,0,9,:] = [120.,9721.,9900.]
        with self.assertRaises(ValueError):
            score.summarize(x,h)
        x[4,0,0,9,:] = [120.,np.nan,895.]
        with self.assertRaises(ValueError):
            score.summarize(x,h)
