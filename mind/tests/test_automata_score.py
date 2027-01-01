"""Synthetic regression checks for selection and the fixed search for priors."""
import json
import unittest

import numpy as np

from automata.score import GROUPS, LABELS, MENUS, PAIRS, stats, summarize


def panel():
    # Original charge is exactly 6,400 bits per query.
    c = np.tile([120., 460., 6400.-5504.-51200/65536], (16, 9, 2, 37, 1))
    h = np.array([f"{i:064x}" for i in range(37)], dtype="S64")
    return c, np.tile(h, (16, 9, 2, 1))


class AutomataScore(unittest.TestCase):
    def test_registered_menus(self):
        self.assertEqual((len(LABELS), len(set(LABELS))), (37, 37))
        self.assertEqual(GROUPS, ("beta", "change", "uniform", "private", "adapt",
                                  "shuffle", "local", "frozen", "reduced"))
        self.assertEqual(MENUS["base"], list(range(19)))
        self.assertEqual(MENUS["full"], list(range(22)))
        self.assertEqual(MENUS["null"], [*range(19), 22, 23, 24])
        self.assertEqual(set().union(*MENUS.values()), set(range(34)))
        for i, name in enumerate(GROUPS):
            self.assertEqual(list(MENUS[name]), list(range(7+3*i, 10+3*i)))
            if name != "adapt":
                self.assertIn(("adapt", name), PAIRS)
        for menu in ("base", "full", "null"):
            self.assertEqual(MENUS["restricted_"+menu], MENUS[menu][6:])

    def test_support_ties_and_native_exclusion(self):
        c, h = (a[0, :2] for a in panel())
        c[:, 0, 19:21, 2] = 720.
        c[:, 0, 20, 0] = 20.
        c[:, 0, 34:, 2] = 500.  # Ineligible despite cheaper support loss.
        c[1, 0, 1, 2] = 680.  # Native wins only in unrestricted menu.
        c[:, 1, 19] = [130., 490., 960.]
        c[:, 1, 20] = [40., 300., 650.]
        c[:, 1, 22, 2] = 600.
        c[:, 1, 34:, 2] = 500.
        out = stats(c, h)
        self.assertEqual(out["oracle_bits"], 1000.)
        self.assertEqual(out["full_adapt_selected"], 1)
        self.assertEqual(out["restricted_full_adapt_selected"], 2)
        self.assertEqual(out["full_changed_base"], 1)
        self.assertEqual(out["null_shuffle_selected"], 0)
        self.assertGreater(out["opportunity_pct"], out["oracle_full_vs_base_pct"])
        self.assertGreater(out["oracle_full_vs_base_pct"], 0)
        self.assertLess(out["oracle_full_vs_null_pct"], 0)
        self.assertLess(out["forward_full_vs_base_pct"], 0)
        for j, size in enumerate((25, 100, 200)):
            self.assertEqual(out[f"restricted_full_bpb{size}"], c[0, 1, 19, j]/size)
            self.assertEqual(out[f"full_bpb{size}"], (c[0, 1, 19, j]+c[1, 1, 1, j])/(2*size))

    def test_search_fallbacks_and_ablations(self):
        c, h = (a[0, :3] for a in panel())
        c[:, 1, 22:34, 2] = 480.  # All the ablations are excluded from the gate.
        c[:, 1, 18, 2] = 800.
        c[0, 1, 21, 2] = 660.  # The foreign prior beats the diagnostic fit.
        c[1, 1, 35, 2] = 700.  # The diagnostic fit beats the foreign prior.
        out = stats(c, h)
        self.assertEqual(out["improved"], 2)
        self.assertEqual(out["ref_bits"], 2400.)
        self.assertEqual(out["oracle_bits"], 660.+700.+800.)
        self.assertEqual(out["gain_bits"], 240.)

    def test_exact_ulp_threshold(self):
        c, h = panel()
        c[..., 7:, 2] += 5.
        c[:, :, 1, 36, 2] -= 133.
        equality = summarize(c, h)
        self.assertEqual(equality["decision"], "implement")
        self.assertEqual(equality["pooled"]["paid_bits"], 144*6400)
        self.assertEqual(equality["pooled"]["full_adapt_selected"], 0)
        self.assertEqual(equality["pooled"]["opportunity_pct"], 2.)
        c[0, 0, 1, 36, 2] = np.nextafter(c[0, 0, 1, 36, 2], np.inf)
        below = summarize(c, h)
        self.assertEqual(below["pooled"]["opportunity_pct"], 2.)
        self.assertEqual(below["decision"], "omit")

    def test_uncertainty_and_repeated_forecasts(self):
        c, h = panel()
        c[:, 0, 1, 19, 2] -= 9*np.arange(1, 17)
        h[..., 33] = h[..., 32]
        h[..., 36] = h[..., 35]
        report = summarize(c, h)
        json.dumps(report, allow_nan=False)
        self.assertEqual(report["distinct_within"], 288*35)
        self.assertEqual(report["duplicate_within"], 288*2)
        self.assertEqual(report["duplicate_causal"], 288)
        self.assertEqual(report["duplicate_query"], 144)
        self.assertEqual(report["pooled"]["improved"], 16)
        self.assertEqual(report["homes"][0]["improved"], 16)
        self.assertEqual(report["homes"][1]["improved"], 0)
        key = "opportunity_pct"
        self.assertEqual(report["paired_95"][key]["pairs"], [i/64 for i in range(1, 17)])
        self.assertEqual(report["grouped_95"][key]["means"], [i/64 for i in range(5, 13)])
        self.assertEqual(report["omit_ranges"][key], [0., (9*8.5)/(8*64)])

    def test_invalid_inputs(self):
        c, h = panel()
        for x, hashes in ((c[:-1], h), (c, h[..., :-1]), (c.astype(np.float32), h),
                          (c, h.astype("S32"))):
            with self.assertRaises(ValueError):
                summarize(x, hashes)
        for bad in (np.inf, np.nan, 0., 3201., 460.):
            c[0, 0, 0, 0, 0] = bad
            with self.assertRaises(ValueError):
                summarize(c, h)


if __name__ == "__main__":
    unittest.main()
