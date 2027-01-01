"""Synthetic regression tests for the schedule ceiling and forward comparisons."""

import json
import unittest

import numpy as np

from renewal.score import GROUPS, LABELS, MENUS, PAIRS, stats, summarize


def panel():
    # Each original query costs 6,400 bits after the prescribed charge.
    c = np.tile([120., 460., 6400.-5504.-51200/65536], (16, 9, 2, 40, 1))
    h = np.array([f"{i:064x}" for i in range(40)], dtype="S64")
    return c, np.tile(h, (16, 9, 2, 1))


class RenewalScore(unittest.TestCase):
    def test_menus_exclude_hindsight(self):
        self.assertEqual((len(LABELS), len(set(LABELS))), (40, 40))
        self.assertEqual(GROUPS, ("never", "every", "four", "sixteen", "constant",
                                  "private", "adapt", "fixed", "shuffle", "local"))
        self.assertEqual(list(MENUS["base"]), list(range(25)))
        self.assertEqual(list(MENUS["full"]), list(range(28)))
        self.assertEqual(list(MENUS["null"]), [*range(25), 31, 32, 33])
        self.assertEqual(set().union(*MENUS.values()), set(range(37)))
        for i, rule in enumerate(GROUPS):
            first = 7+3*i
            self.assertEqual(list(MENUS[rule]), list(range(first, first+3)))
            self.assertEqual(list(MENUS["solo_"+rule]), [first])
            if rule != "adapt":
                self.assertIn(("adapt", rule), PAIRS)
                self.assertIn(("solo_adapt", "solo_"+rule), PAIRS)

    def test_hindsight_and_query_cannot_choose_forward_path(self):
        c, h = (a[0, :2] for a in panel())
        c[:, 0, 26:28, 2] = 710.  # Whole-support tie favors column 26.
        c[:, 0, 27, 0] = 10.
        c[:, 0, 37:, 2] = 500.
        c[:, 1, 25, 2] = 810.
        c[:, 1, 26] = [130., 490., 960.]
        c[:, 1, 27] = [40., 300., 650.]
        c[:, 1, 31, 2] = 600.
        c[:, 1, 37:, 2] = 500.
        # Two columns have an identical forecast sequence on the second visit.
        h[1, 1, 26] = h[1, 1, 0]
        c[1, 1, 26] = c[1, 1, 0]
        out = stats(c, h)
        self.assertEqual(out["oracle_bits"], 2*500)
        self.assertEqual(out["full_adapt_selected"], 2)
        self.assertEqual(out["full_changed_base"], 1)
        self.assertEqual(out["null_shuffle_selected"], 0)
        self.assertGreater(out["opportunity_pct"], out["oracle_full_vs_base_pct"])
        self.assertGreater(out["oracle_full_vs_base_pct"], 0)
        self.assertLess(out["oracle_full_vs_null_pct"], 0)
        self.assertLess(out["forward_full_vs_base_pct"], 0)
        for i, size in enumerate((25, 100, 200)):
            self.assertEqual(out[f"full_bpb{size}"], c[:, 1, 26, i].mean()/size)
        self.assertEqual(out["solo_adapt_bpb200"], 810./200)

    def test_free_fallback_and_exact_threshold(self):
        c, h = panel()
        c[..., 7:, 2] += 5.
        self.assertEqual(stats(c[0], h[0])["gain_bits"], 0.)
        c[:, :, 1, 39, 2] -= 133.
        equality = summarize(c, h)
        self.assertEqual(equality["decision"], "implement")
        self.assertEqual(equality["pooled"]["paid_bits"], 144*6400)
        self.assertEqual(equality["pooled"]["full_adapt_selected"], 0)
        self.assertEqual(equality["pooled"]["opportunity_pct"], 2.)
        c[0, 0, 1, 39, 2] = np.nextafter(c[0, 0, 1, 39, 2], np.inf)
        below = summarize(c, h)
        self.assertEqual(below["pooled"]["opportunity_pct"], 2.)
        self.assertEqual(below["decision"], "omit")

    def test_optimum_checked_per_phase_and_mixture_at_endpoint_only(self):
        c, h = panel()
        c[..., 37, 2] -= 30.
        c[..., 38:, 0] += 10.
        c[..., 39, 2] += 5e-8
        self.assertEqual(summarize(c, h)["decision"], "omit")
        for phase in range(2):
            for index in range(8, 37, 3):
                c[2, 1, phase, index, 2] -= 2e-7
                with self.assertRaisesRegex(ValueError, "hindsight"):
                    summarize(c, h)
                c[2, 1, phase, index, 2] += 2e-7

    def test_paired_panels_omissions_and_duplicates(self):
        c, h = panel()
        c[:, 0, 1, 37, 2] -= 9*np.arange(1, 17)
        h[..., 36] = h[..., 35]
        h[..., 39] = h[..., 38]
        report = summarize(c, h)
        json.dumps(report, allow_nan=False)
        self.assertEqual(report["distinct_within"], 288*38)
        self.assertEqual(report["duplicate_within"], 288*2)
        self.assertEqual(report["duplicate_causal"], 288)
        self.assertEqual(report["pooled"]["improved"], 16)
        self.assertEqual(report["homes"][0]["improved"], 16)
        self.assertEqual(report["homes"][1]["improved"], 0)
        key = "opportunity_pct"
        self.assertEqual(report["paired_95"][key]["pairs"], [i/64 for i in range(1, 17)])
        self.assertEqual(report["grouped_95"][key]["means"], [i/64 for i in range(5, 13)])
        self.assertEqual(report["omit_ranges"][key], [0., (9*8.5)/(8*64)])

    def test_reject_incomplete_or_impossible_costs(self):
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
