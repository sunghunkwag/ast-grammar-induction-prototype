"""Synthetic panels for the predictive role opportunity test."""
import json
import unittest

import numpy as np

from roles.score import GROUPS, LABELS, MENUS, PAIRS, _bound, stats, summarize


def panel():
    # The original charged cost is exactly 6,400 bits per query.
    c = np.tile([120., 460., 6400.-5504.-51200/65536], (16, 9, 2, 51, 1))
    h = np.array([f"{i:064x}" for i in range(51)], dtype="S64")
    return c, np.tile(h, (16, 9, 2, 1))


class RoleScore(unittest.TestCase):
    def test_menus_and_order(self):
        self.assertEqual((len(LABELS), len(set(LABELS))), (51, 51))
        self.assertEqual(LABELS[45:], ("fixed_solo", "fixed_delayed", "cell_solo",
                                       "cell_delayed", "block_solo", "block_delayed"))
        self.assertEqual(MENUS["base"], list(range(35)))
        self.assertEqual(MENUS["full"], list(range(37)))
        self.assertEqual(MENUS["null"], [*range(35), 37, 38])
        self.assertEqual(set().union(*MENUS.values()), set(range(45)))
        self.assertIn(("absolute", "anchored"), PAIRS)
        self.assertIn(("solo_absolute", "solo_anchored"), PAIRS)
        for menu in ("base", "full", "null"):
            self.assertEqual(MENUS["restricted_"+menu], [6]+MENUS[menu][7::2])
        for i, name in enumerate(GROUPS):
            self.assertEqual(MENUS[name], [7+2*i, 8+2*i])
            self.assertEqual(MENUS["solo_"+name], [7+2*i])
            if name != "adapt":
                for prefix in ("", "solo_"):
                    self.assertIn((prefix+"adapt", prefix+name), PAIRS)

    def test_exhaustive_gate_column_membership(self):
        # Give each column a solo advantage on one visit. Only the two
        # cell optima can grant incremental savings in the decision.
        query = np.full((51, 51), 800.)
        np.fill_diagonal(query, 600.)
        ref, expanded = _bound(query)
        self.assertEqual(np.flatnonzero(ref == 600.).tolist(), list(range(35)))
        self.assertEqual(np.flatnonzero(ref > expanded).tolist(), [47, 48])
        self.assertTrue((expanded <= ref).all())

    def test_diagnostics_do_not_grant_eligibility(self):
        c, h = panel()
        c[:, :, 1, 45:51, 2] = 900.
        c[:, :8, 1, 45, 2] = c[:, :8, 1, 0, 2] - 18.
        c[:, :8, 1, 48, 2] = c[:, :8, 1, 0, 2] - 72.
        c[:, :8, 1, 50, 2] = c[:, :8, 1, 0, 2] - 180.
        d = summarize(c, h)
        self.assertEqual(d["decision"], "omit")
        for key, value in (("fixed_pct", .25), ("opportunity_pct", 1.), ("block_pct", 2.5)):
            self.assertEqual(d["pooled"][key], value)
            self.assertEqual(d["paired_95"][key]["pairs"], [value]*16)
            self.assertEqual(d["grouped_95"][key]["means"], [value]*8)
            self.assertEqual(d["homes"][-1][key], 0.)

    def test_ties_and_restricted_support(self):
        c, h = (a[0, :3] for a in panel())
        c[:, 0, 35:37, 2] = 720.
        c[:, 0, 36, 0] = 10.
        c[:, 0, 45:, 2] = 500.  # Cheap, unavailable in every forward menu.
        c[1, 0, 1, 2] = 680.  # Native choice.
        c[2, 0, 8, 2] = 660.  # Native mixture.
        c[:, 1, 35] = [130., 490., 960.]
        c[:, 1, 36] = [40., 300., 650.]
        c[:, 1, 37, 2] = 600.
        c[:, 1, 45:, 2] = 500.
        out = stats(c, h)
        self.assertEqual(out["oracle_bits"], 1500.)
        self.assertEqual(out["full_adapt_selected"], 1)
        self.assertEqual(out["restricted_full_adapt_selected"], 3)
        self.assertEqual(out["full_changed_base"], 1)
        self.assertEqual(out["null_shuffle_selected"], 0)
        self.assertGreater(out["opportunity_pct"], out["oracle_full_vs_base_pct"])
        self.assertGreater(out["oracle_full_vs_base_pct"], 0)
        self.assertLess(out["oracle_full_vs_null_pct"], 0)
        self.assertLess(out["forward_full_vs_base_pct"], 0)
        for j, size in enumerate((25, 100, 200)):
            self.assertEqual(out[f"restricted_full_bpb{size}"], c[0, 1, 35, j]/size)
            expected = (c[0, 1, 35, j]+c[1, 1, 1, j]+c[2, 1, 8, j])/(3*size)
            self.assertEqual(out[f"full_bpb{size}"], expected)

    def test_exact_threshold(self):
        c, h = panel()
        c[..., 7:, 2] += 5.
        c[:, :, 1, 47, 2] -= 133.
        at = summarize(c, h)
        self.assertEqual(at["decision"], "implement")
        self.assertEqual(at["pooled"]["paid_bits"], 144*6400)
        self.assertEqual(at["pooled"]["full_adapt_selected"], 0)
        self.assertEqual(at["pooled"]["opportunity_pct"], 2.)
        c[0, 0, 1, 47, 2] = np.nextafter(c[0, 0, 1, 47, 2], np.inf)
        below = summarize(c, h)
        self.assertEqual(below["pooled"]["opportunity_pct"], 2.)
        self.assertEqual(below["decision"], "omit")

    def test_disjoint_windows(self):
        c, h = panel()
        c[:, :, 1, 35] = [100., 400., 800.]
        c[:, :, 1, 29] = [125., 350., 950.]
        c[:, :, 1, 31] = [75., 450., 650.]
        c[:, :, 1, 33] = c[:, :, 1, 35]
        c[:, 0, 1, 33, 0] += 112.5
        c[:, :, 1, 41] = [200., 700., 1000.]
        c[:, :, 0, 36, 2] = 600.  # Mixtures do not affect standalone windows.
        w = summarize(c, h)["windows"]
        for name, target in (("private", [1., -1., 2.]), ("absolute", [-1., 1., -2.]),
                             ("excluded", [4., 200./75, -1.])):
            np.testing.assert_allclose([item["seed"]["mean"] for item in w[name]], target)
        first = w["anchored"][0]
        self.assertEqual(first["panel"]["means"], [.5]*8)
        self.assertEqual(first["homes"], [4.5]+[0.]*8)
        self.assertEqual(first["omit"], [0., .5625])

    def test_paired_intervals_and_duplicates(self):
        c, h = panel()
        c[:, 0, 1, 47, 2] -= 9*np.arange(1, 17)
        c[:, 0, 1, 49, 2] -= 12*np.arange(1, 17)
        h[..., 40] = h[..., 39]
        h[..., 45] = h[..., 15]
        report = summarize(c, h)
        json.dumps(report, allow_nan=False)
        self.assertEqual(report["distinct_within"], 288*49)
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
