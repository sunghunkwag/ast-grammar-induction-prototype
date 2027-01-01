"""Synthetic panels for the private phrase formation opportunity test."""
import json
import unittest

import numpy as np

from phrases.score import GROUPS, LABELS, MENUS, PAIRS, _bound, stats, summarize


def panel():
    # The original charged cost is exactly 6,400 bits per query.
    c = np.tile([120., 460., 6400.-5504.-51200/65536], (16, 9, 2, 169, 1))
    h = np.array([f"{i:064x}" for i in range(169)], dtype="S64")
    return c, np.tile(h, (16, 9, 2, 1))


class PhraseScore(unittest.TestCase):
    def test_menus_and_order(self):
        self.assertEqual((len(LABELS), len(set(LABELS))), (169, 169))
        self.assertEqual(LABELS[41], "mask_0_solo")
        self.assertEqual(LABELS[168], "mask_63_delayed")
        self.assertEqual(MENUS["base"], list(range(27)))
        self.assertEqual(MENUS["full"], list(range(29)))
        self.assertEqual(MENUS["null"], [*range(27), 29, 30])
        self.assertEqual(set().union(*MENUS.values()), set(range(41)))
        for menu in ("base", "full", "null"):
            self.assertEqual(MENUS["restricted_"+menu], [6]+MENUS[menu][7::2])
        for i, name in enumerate(GROUPS):
            self.assertEqual(MENUS[name], [7+2*i, 8+2*i])
            self.assertEqual(MENUS["solo_"+name], [7+2*i])
            if name != "adapt":
                for prefix in ("", "solo_"):
                    self.assertIn((prefix+"adapt", prefix+name), PAIRS)

    def test_exhaustive_gate_column_membership(self):
        # Give each column a solo advantage on one visit. Mask and foreign
        # additions qualify. Base columns never grant an incremental saving.
        query = np.full((169, 169), 800.)
        np.fill_diagonal(query, 600.)
        ref, expanded = _bound(query)
        self.assertEqual(np.flatnonzero(ref == 600.).tolist(), list(range(27)))
        self.assertEqual(np.flatnonzero(ref > expanded).tolist(),
                         [27, 28, 33, 34, *range(41, 169)])
        self.assertTrue((expanded <= ref).all())

    def test_ties_and_restricted_support(self):
        c, h = (a[0, :3] for a in panel())
        c[:, 0, 27:29, 2] = 720.
        c[:, 0, 28, 0] = 10.
        c[:, 0, 41:, 2] = 500.  # Cheap, unavailable in every forward menu.
        c[1, 0, 1, 2] = 680.  # Native choice.
        c[2, 0, 8, 2] = 660.  # Native mixture.
        c[:, 1, 27] = [130., 490., 960.]
        c[:, 1, 28] = [40., 300., 650.]
        c[:, 1, 29, 2] = 600.
        c[:, 1, 41:, 2] = 500.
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
            self.assertEqual(out[f"restricted_full_bpb{size}"], c[0, 1, 27, j]/size)
            expected = (c[0, 1, 27, j]+c[1, 1, 1, j]+c[2, 1, 8, j])/(3*size)
            self.assertEqual(out[f"full_bpb{size}"], expected)

    def test_exact_threshold(self):
        c, h = panel()
        c[..., 7:, 2] += 5.
        c[:, :, 1, 88, 2] -= 133.
        at = summarize(c, h)
        self.assertEqual(at["decision"], "implement")
        self.assertEqual(at["pooled"]["paid_bits"], 144*6400)
        self.assertEqual(at["pooled"]["full_adapt_selected"], 0)
        self.assertEqual(at["pooled"]["opportunity_pct"], 2.)
        c[0, 0, 1, 88, 2] = np.nextafter(c[0, 0, 1, 88, 2], np.inf)
        below = summarize(c, h)
        self.assertEqual(below["pooled"]["opportunity_pct"], 2.)
        self.assertEqual(below["decision"], "omit")

    def test_disjoint_windows(self):
        c, h = panel()
        c[:, :, 1, 27] = [100., 400., 800.]
        c[:, :, 1, 25] = [125., 350., 950.]
        c[:, :, 1, 37] = [75., 450., 650.]
        c[:, :, 1, 39] = c[:, :, 1, 27]
        c[:, 0, 1, 39, 0] += 112.5
        c[:, :, 0, 28, 2] = 600.  # All mixtures are irrelevant here.
        w = summarize(c, h)["windows"]
        for name, target in (("private", [1., -1., 2.]), ("prefix", [-1., 1., -2.])):
            self.assertEqual([item["seed"]["mean"] for item in w[name]], target)
        first = w["shadow"][0]
        self.assertEqual(first["panel"]["means"], [.5]*8)
        self.assertEqual(first["homes"], [4.5]+[0.]*8)
        self.assertEqual(first["omit"], [0., .5625])

    def test_paired_intervals_and_duplicates(self):
        c, h = panel()
        c[:, 0, 1, 27, 2] -= 9*np.arange(1, 17)
        h[..., 40] = h[..., 39]
        h[..., 41] = h[..., 15]
        report = summarize(c, h)
        json.dumps(report, allow_nan=False)
        self.assertEqual(report["distinct_within"], 288*167)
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
