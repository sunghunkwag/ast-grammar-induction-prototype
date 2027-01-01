"""Synthetic gate, eligibility, selection and paired-window interventions."""
import unittest

import numpy as np

from duration import score as previous
from regimes import score


def panel():
    x = np.tile([120.,460.,6400-5504-51200/65536],(16,9,2,104,1))
    h = np.tile(np.array([f"{i:064x}" for i in range(104)],dtype="S64"),(16,9,2,1))
    return x,h


class RegimeScore(unittest.TestCase):
    def test_membership(self):
        self.assertEqual(len(set(score.LABELS)),104)
        self.assertEqual(score.LABELS[:90],previous.LABELS[:90])
        self.assertEqual(score.WINDOWS,("memoryless_age",*score.LABELS[90:96],*score.LABELS[97:103]))
        self.assertEqual(len(set(score.PAIRS)),len(score.PAIRS))
        self.assertEqual(set().union(*score.MENUS.values()),set(range(103)))
        self.assertEqual(score.MENUS["previous"],list(range(90)))
        self.assertEqual(score.MENUS["full"],list(range(97)))
        self.assertEqual(score.MENUS["null"],[*range(96),97])
        self.assertEqual(score.MENUS["restricted_full"],list(range(6,97)))
        x = np.full((104,104),300.)
        np.fill_diagonal(x,0.)
        base,expanded = score._bound(x)
        self.assertEqual(np.flatnonzero(base==0).tolist(),list(range(96)))
        self.assertEqual(np.flatnonzero(expanded<base).tolist(),[96,103])

    def test_exact_gate(self):
        x,h = panel()
        x[:,:,1,103,2] -= 128
        self.assertEqual(score.summarize(x,h)["decision"],"implement")
        x[0,0,1,103,2] = np.nextafter(x[0,0,1,103,2],np.inf)
        self.assertEqual(score.summarize(x,h)["decision"],"omit")

    def test_hindsight_and_ablations_stay_out_of_full(self):
        x,h = panel()
        x[...,103,2] -= 120
        x[...,98:103,2] -= 180
        x[:,:,1,96,2] -= 100
        p = score.summarize(x,h)["pooled"]
        self.assertEqual(p["gain_bits"],120*144)
        self.assertEqual(p["full_changed_base"],0)
        self.assertEqual(p["full_regime_selected"],0)
        self.assertEqual(p["forward_full_vs_base_pct"],0)

    def test_support_lock_windows_and_panel_pairing(self):
        x,h = panel()
        x[:,0,0,96,2] -= 1
        x[:,0,1,96] -= np.array([9,9,6])
        x[:8,0,1,96,2] += 2
        x[8:,0,1,96,2] -= 2
        d = score.summarize(x,h)
        p = d["pooled"]
        self.assertEqual((p["full_regime_selected"],p["full_changed_base"]),(16,16))
        self.assertAlmostEqual(p["full_bpb25"],119/25)
        self.assertAlmostEqual(p["forward_full_vs_base_pct"],100*6/(9*6400))
        self.assertEqual(d["omit_ranges"]["opportunity_pct"][0],0)
        for key in score.WINDOWS:
            w = d["windows"][key]
            np.testing.assert_allclose([r["seed"]["mean"] for r in w],np.array([9/25,0,-3/100])/9)
            np.testing.assert_allclose(w[-1]["panel"]["means"],[-3/900]*8)

    def test_duplicate_paths_and_support_ties(self):
        x,h = panel()
        x[...,97,2] -= 1
        h[...,97] = h[...,0]
        d = score.summarize(x,h)
        p = d["pooled"]
        self.assertEqual(p["null_shuffle_reads_selected"],144)
        self.assertEqual(p["null_changed_base"],0)
        self.assertEqual(p["full_regime_selected"],0)
        self.assertEqual(d["duplicate_query"],144)
        self.assertEqual(d["duplicate_causal"],288)
        self.assertEqual(d["duplicate_within"],288)

    def test_weather_sensitivity_cannot_replace_gate(self):
        x,h = panel()
        x[:,:,1,103,2] -= 128
        x[:,3,1,103,2] += 10
        x[:,3,0,96,2] -= 1
        d = score.summarize(x,h)
        self.assertEqual(d["decision"],"omit")
        self.assertEqual(d["without_weather"]["opportunity_pct"],2.)
        self.assertEqual(d["without_weather"]["full_regime_selected"],0)
        self.assertEqual(d["pooled"]["full_regime_selected"],16)

    def test_invalid_panel(self):
        x,h = panel()
        with self.assertRaises(ValueError):
            score.summarize(x[:15],h)
        x[4,0,0,9,1] = np.nan
        with self.assertRaises(ValueError):
            score.summarize(x,h)
