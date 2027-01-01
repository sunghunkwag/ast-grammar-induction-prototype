"""Synthetic prices for the causal carry menus and retrospective controls."""
import json
import unittest

import numpy as np

from carry.score import GROUPS, LABELS, MENUS, PAIRS, _bound, stats, summarize


def panel():
    c = np.tile([120., 460., 6400.-5504.-51200/65536], (16, 9, 2, 45, 1))
    h = np.array([f"{i:064x}" for i in range(45)], dtype="S64")
    return c, np.tile(h, (16, 9, 2, 1))


class CarryScore(unittest.TestCase):
    def test_menus(self):
        self.assertEqual((len(LABELS), len(set(LABELS))), (45, 45))
        self.assertEqual(LABELS[11:14], ("xor", "sub", "add"))
        self.assertEqual(LABELS[14:30], tuple(f"memory{i}" for i in range(16)))
        self.assertEqual(LABELS[41:], ("control", "grid", "widths", "xor_fixed"))
        self.assertEqual(MENUS["base"], list(range(34)))
        self.assertEqual(MENUS["full"], list(range(35)))
        self.assertEqual(MENUS["null"], [*range(34), 35])
        self.assertEqual(set().union(*MENUS.values()), set(range(41)))
        for menu in ("base", "full", "null"):
            self.assertEqual(MENUS["restricted_"+menu], MENUS[menu][6:])
        for i, name in enumerate(GROUPS):
            self.assertEqual(MENUS[name], [7+i])
            if name != "adapt":
                self.assertIn(("adapt", name), PAIRS)

    def test_gate_columns(self):
        c = np.full((45, 45), 810.)
        np.fill_diagonal(c, 500.)
        ref, expanded = _bound(c)
        self.assertEqual(np.flatnonzero(ref == 500.).tolist(), [*range(34), 41])
        self.assertEqual(np.flatnonzero(ref > expanded).tolist(), [34, 37, 42, 43])
        self.assertTrue((expanded <= ref).all())

    def test_control_available_only_in_hindsight(self):
        c, h = panel()
        c[:, :, :, 41:43, 2] -= 256.
        c[:, :, 1, 43, 2] -= 288.
        d = summarize(c, h)
        self.assertEqual(d["decision"], "omit")
        p = d["pooled"]
        self.assertEqual(p["opportunity_pct"], .5)
        self.assertEqual(p["base_bpb200"], c[0, 0, 1, 0, 2]/200)
        self.assertEqual(p["ref_bits"], 144*c[0, 0, 1, 41, 2])
        self.assertEqual(p["oracle_bits"], 144*c[0, 0, 1, 43, 2])

    def test_grid_restriction_can_disappear_against_fallback(self):
        c, h = panel()
        c[:, :, 1, 41:43, 2] -= [10., 202.]
        c[:, :, 1, 7, 2] -= 220.
        d = summarize(c, h)
        self.assertEqual(d["decision"], "omit")
        for key, value in (("opportunity_pct", 0.), ("restriction_pct", 3.)):
            self.assertEqual(d["pooled"][key], value)
            self.assertEqual(d["paired_95"][key]["pairs"], [value]*16)
            self.assertEqual(d["grouped_95"][key]["means"], [value]*8)
        self.assertEqual(d["pooled"]["restriction_bits"], 192.*144)
        self.assertEqual(d["pooled"]["restriction_bpb200"], .96)

    def test_ties_and_support_isolation(self):
        c, h = (a[0, :3] for a in panel())
        c[:, 0, 34, 2] = 720.
        c[:, 0, 41:, 2] = 500.
        c[1, 0, 1, 2] = 680.
        c[2, 0, 7, 2] = 720.  # Tie at 200, cheaper Adapt at 25.
        c[2, 0, 34, 0] = 50.
        c[:, 1, 34] = [130., 490., 960.]
        c[:, 1, 35, 2] = 600.
        c[:, 1, 42, 2] = 500.
        out = stats(c, h)
        self.assertEqual(out["oracle_bits"], 1500.)
        self.assertEqual(out["full_adapt_selected"], 1)
        self.assertEqual(out["restricted_full_adapt_selected"], 2)
        self.assertEqual(out["full_changed_base"], 1)
        self.assertEqual(out["null_shuffle_selected"], 0)
        self.assertLess(out["forward_full_vs_base_pct"], 0)
        for j, size in enumerate((25, 100, 200)):
            expected = (c[0, 1, 34, j]+c[1, 1, 1, j]+c[2, 1, 7, j])/(3*size)
            self.assertEqual(out[f"full_bpb{size}"], expected)

    def test_exact_threshold(self):
        c, h = panel()
        c[..., 7:, 2] += 5.
        c[:, :, 1, 37, 2] -= 133.
        at = summarize(c, h)
        self.assertEqual(at["decision"], "implement")
        self.assertEqual(at["pooled"]["paid_bits"], 144*6400)
        self.assertEqual(at["pooled"]["full_adapt_selected"], 0)
        self.assertEqual(at["pooled"]["opportunity_pct"], 2.)
        c[0, 0, 1, 37, 2] = np.nextafter(c[0, 0, 1, 37, 2], np.inf)
        below = summarize(c, h)
        self.assertEqual(below["pooled"]["opportunity_pct"], 2.)
        self.assertEqual(below["decision"], "omit")

    def test_disjoint_windows(self):
        c, h = panel()
        c[:, :, 1, 34] = [100., 400., 800.]
        c[:, :, 1, 33] = [125., 350., 950.]
        c[:, :, 1, 31] = [75., 450., 650.]
        c[:, :, 1, 12] = c[:, :, 1, 34]
        c[:, 0, 1, 12, 0] += 112.5
        c[:, :, 1, 39] = [200., 700., 1000.]
        w = summarize(c, h)["windows"]
        self.assertEqual(set(w), {"private", "small", "sub", "displaced"})
        for name, target in (("private", [1., -1., 2.]), ("small", [-1., 1., -2.]),
                             ("displaced", [4., 200./75, -1.])):
            np.testing.assert_allclose([item["seed"]["mean"] for item in w[name]], target)
        first = w["sub"][0]
        self.assertEqual(first["panel"]["means"], [.5]*8)
        self.assertEqual(first["homes"], [4.5]+[0.]*8)
        self.assertEqual(first["omit"], [0., .5625])

    def test_duplicates_and_uncertainty(self):
        c, h = panel()
        c[:, 0, 1, 34, 2] -= 9*np.arange(1, 17)
        h[..., 14] = h[..., 11]
        h[..., 44] = h[..., 41]
        d = summarize(c, h)
        json.dumps(d, allow_nan=False)
        self.assertEqual(d["distinct_within"], 288*43)
        self.assertEqual(d["duplicate_within"], 288*2)
        self.assertEqual(d["duplicate_causal"], 288)
        self.assertEqual(d["duplicate_query"], 144)
        self.assertEqual(d["pooled"]["improved"], 16)
        self.assertEqual(d["homes"][0]["improved"], 16)
        self.assertEqual(d["homes"][1]["improved"], 0)
        key = "opportunity_pct"
        self.assertEqual(d["paired_95"][key]["pairs"], [i/64 for i in range(1, 17)])
        self.assertEqual(d["grouped_95"][key]["means"], [i/64 for i in range(5, 13)])
        self.assertEqual(d["omit_ranges"][key], [0., (9*8.5)/(8*64)])

    def test_reject_invalid_inputs(self):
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
