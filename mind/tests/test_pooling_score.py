"""Synthetic paired panels for the unrestricted pooling table decision."""
import json
import unittest

import numpy as np

from pooling.score import GROUPS, LABELS, MENUS, PAIRS, stats, summarize


def panel():
    # Exactly 6,400 charged bits per original query.
    c = np.tile([120., 460., 6400.-5504.-51200/65536], (16, 9, 2, 183, 1))
    h = np.array([f"{i:064x}" for i in range(183)], dtype="S64")
    return c, np.tile(h, (16, 9, 2, 1))


class PoolingScore(unittest.TestCase):
    def test_layout(self):
        self.assertEqual((len(LABELS), len(set(LABELS))), (183, 183))
        self.assertEqual(GROUPS, ("separate", "quarter", "half", "threequarter", "merged",
                                  "bayes", "private", "adapt", "shuffle", "local"))
        self.assertEqual(MENUS["base"], list(range(119)))
        self.assertEqual(MENUS["full"], list(range(135)))
        self.assertEqual(MENUS["null"], [*range(119), *range(135, 151)])
        self.assertEqual(set().union(*MENUS.values()), set(range(167)))
        for i, rule in enumerate(GROUPS):
            start = 7 + 16*i
            self.assertEqual(list(MENUS[rule]), list(range(start, start+16)))
            self.assertEqual(list(MENUS["solo_"+rule]), list(range(start, start+8)))
            if rule != "adapt":
                self.assertIn(("adapt", rule), PAIRS)
                self.assertIn(("solo_adapt", "solo_"+rule), PAIRS)
        for k in ("base", "full", "null"):
            self.assertEqual(MENUS["restricted_"+k],
                             [i for i in MENUS[k] if i==6 or (i>=7 and (i-7)%16<8)])

    def test_support_only_and_restricted_menu(self):
        c, h = (a[0, :2] for a in panel())
        c[:, 0, 119, 2] = 800.
        c[:, 0, 127:129, 2] = 700.  # Choose 127 on the full support tie.
        c[:, 0, 128, 0] = 10.
        c[:, 0, 167:, 2] = 500.
        c[:, 1, 119, 2] = 810.
        c[:, 1, 127] = [130., 490., 960.]
        c[:, 1, 128] = [40., 300., 650.]
        c[:, 1, 135, 2] = 600.
        c[:, 1, 167:, 2] = 500.
        h[1, 1, 127] = h[1, 1, 0]
        c[1, 1, 127] = c[1, 1, 0]
        out = stats(c, h)
        self.assertEqual(out["oracle_bits"], 2*500)
        self.assertEqual(out["full_adapt_selected"], 2)
        self.assertEqual(out["restricted_full_adapt_selected"], 2)
        self.assertEqual(out["full_changed_base"], 1)
        self.assertEqual(out["null_shuffle_selected"], 0)
        self.assertGreater(out["opportunity_pct"], out["oracle_full_vs_base_pct"])
        self.assertGreater(out["oracle_full_vs_base_pct"], 0)
        self.assertLess(out["oracle_full_vs_null_pct"], 0)
        self.assertLess(out["forward_full_vs_base_pct"], 0)
        for i, size in enumerate((25, 100, 200)):
            self.assertEqual(out[f"full_bpb{size}"], c[:, 1, 127, i].mean()/size)
        self.assertEqual(out["solo_adapt_bpb200"], 810./200)
        self.assertEqual(out["restricted_full_bpb200"], 810./200)

    def test_gate_with_fallback_and_ulp(self):
        c, h = panel()
        c[..., 7:, 2] += 5.
        self.assertEqual(stats(c[0], h[0])["gain_bits"], 0.)
        c[:, :, 1, 182, 2] -= 133.
        equality = summarize(c, h)
        self.assertEqual(equality["decision"], "implement")
        self.assertEqual(equality["pooled"]["paid_bits"], 144*6400)
        self.assertEqual(equality["pooled"]["full_adapt_selected"], 0)
        self.assertEqual(equality["pooled"]["opportunity_pct"], 2.)
        c[0, 0, 1, 182, 2] = np.nextafter(c[0, 0, 1, 182, 2], np.inf)
        below = summarize(c, h)
        self.assertEqual(below["pooled"]["opportunity_pct"], 2.)
        self.assertEqual(below["decision"], "omit")

    def test_bound_only_for_matching_fixed_tables_and_endpoint(self):
        c, h = panel()
        c[..., 87:119, 2] -= 50.  # Private and Bayesian can beat a fixed table.
        c[..., 167, 2] -= 30.
        c[..., 168:, 0] += 10.
        self.assertEqual(summarize(c, h)["pooled"]["gain_bits"], 0.)
        for phase in range(2):
            for i in (0, 1, 2, 3, 4, 7, 8, 9):
                k = 7+16*i+15
                v = c[2, 1, phase, k, 2]
                c[2, 1, phase, k, 2] = np.nextafter(v, -np.inf)
                with self.assertRaisesRegex(ValueError, "hindsight"):
                    summarize(c, h)
                c[2, 1, phase, k, 2] = v

    def test_paired_panels_omissions_duplicates(self):
        c, h = panel()
        c[:, 0, 1, 167, 2] -= 9*np.arange(1, 17)
        h[..., 166] = h[..., 165]
        h[..., 182] = h[..., 181]
        report = summarize(c, h)
        json.dumps(report, allow_nan=False)
        self.assertEqual(report["distinct_within"], 288*181)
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
