"""Independent synthetic prices for the interleaved history gate."""
import json
import unittest

import numpy as np

from interleave.score import GROUPS, LABELS, MENUS, PAIRS, _bound, stats, summarize


def panel():
    # Exactly 6400 charged bits per visit before adding any alternatives.
    c = np.tile([120., 460., 6400.-5504.-51200/65536], (16, 9, 2, 87, 1))
    h = np.array([f"{i:064x}" for i in range(87)], dtype="S64")
    return c, np.tile(h, (16, 9, 2, 1))


class SwitchScore(unittest.TestCase):
    def test_menus_and_grid(self):
        self.assertEqual((len(LABELS), len(set(LABELS))), (87, 87))
        self.assertEqual(LABELS[35], "switch_0_to_0_solo")
        self.assertEqual(LABELS[38], "switch_0_to_1_256_delayed")
        self.assertEqual(LABELS[45], "switch_1_256_to_0_solo")
        self.assertEqual(LABELS[84:], ("switch_1_to_1_delayed", "bit_solo", "bit_delayed"))
        self.assertEqual(MENUS["base"], list(range(21)))
        self.assertEqual(MENUS["full"], list(range(23)))
        self.assertEqual(MENUS["null"], [*range(21), 23, 24])
        self.assertEqual(set().union(*MENUS.values()), set(range(35)))
        for menu in ("base", "full", "null"):
            self.assertEqual(MENUS["restricted_"+menu], [6]+MENUS[menu][7::2])
        for prefix in ("", "solo_"):
            self.assertIn((prefix+"split", prefix+"phase"), PAIRS)
            self.assertIn((prefix+"split", prefix+"shared"), PAIRS)
            for i, name in enumerate(GROUPS):
                self.assertEqual(MENUS[name], [7+2*i, 8+2*i])
                self.assertEqual(MENUS["solo_"+name], [7+2*i])
                if name != "adapt":
                    self.assertIn((prefix+"adapt", prefix+name), PAIRS)

    def test_exhaustive_gate_membership(self):
        query = np.full((87, 87), 810.)
        np.fill_diagonal(query, 500.)
        ref, expanded = _bound(query)
        self.assertEqual(np.flatnonzero(ref == 500.).tolist(), list(range(21)))
        self.assertEqual(np.flatnonzero(ref > expanded).tolist(),
                         [21, 22, 27, 28, *range(35, 85)])
        self.assertTrue((expanded <= ref).all())

    def test_bound_alone_never_qualifies(self):
        c, h = panel()
        c[:, :8, 1, 28, 2] -= 72.
        c[:, :8, 1, 85, 2] -= 180.
        c[:, :, 1, 86, 2] += 1000.
        d = summarize(c, h)
        self.assertEqual(d["decision"], "omit")
        for key, value in (("opportunity_pct", 1.), ("bit_pct", 2.5)):
            self.assertEqual(d["pooled"][key], value)
            self.assertEqual(d["paired_95"][key]["pairs"], [value]*16)
            self.assertEqual(d["grouped_95"][key]["means"], [value]*8)
            self.assertEqual(d["homes"][-1][key], 0.)
        self.assertEqual(d["pooled"]["bit_improved"], 16*8)

    def test_ties_and_support(self):
        c, h = (a[0, :3] for a in panel())
        c[:, 0, 21:23, 2] = 720.
        c[:, 0, 22, 0] = 10.
        c[:, 0, 35:, 2] = 500.  # Unavailable switch and bit choices.
        c[1, 0, 1, 2] = 680.
        c[2, 0, 8, 2] = 660.
        c[:, 1, 21] = [130., 490., 960.]
        c[:, 1, 22] = [40., 300., 650.]
        c[:, 1, 23, 2] = 600.
        c[:, 1, 35:, 2] = 500.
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
            self.assertEqual(out[f"restricted_full_bpb{size}"], c[0, 1, 21, j]/size)
            expected = (c[0, 1, 21, j]+c[1, 1, 1, j]+c[2, 1, 8, j])/(3*size)
            self.assertEqual(out[f"full_bpb{size}"], expected)

    def test_exact_threshold(self):
        c, h = panel()
        c[..., 7:, 2] += 5.
        c[:, :, 1, 84, 2] -= 133.
        c[:, :, 1, 86, 2] -= 150.
        at = summarize(c, h)
        self.assertEqual(at["decision"], "implement")
        self.assertEqual(at["pooled"]["paid_bits"], 144*6400)
        self.assertEqual(at["pooled"]["full_adapt_selected"], 0)
        self.assertEqual(at["pooled"]["opportunity_pct"], 2.)
        c[0, 0, 1, 84, 2] = np.nextafter(c[0, 0, 1, 84, 2], np.inf)
        below = summarize(c, h)
        self.assertEqual(below["pooled"]["opportunity_pct"], 2.)
        self.assertEqual(below["decision"], "omit")

    def test_disjoint_windows(self):
        c, h = panel()
        c[:, :, 1, 21] = [100., 400., 800.]
        c[:, :, 1, 19] = [125., 350., 950.]
        c[:, :, 1, 11] = [75., 450., 650.]
        c[:, :, 1, 13] = c[:, :, 1, 21]
        c[:, 0, 1, 13, 0] += 112.5
        c[:, :, 1, 31] = [200., 700., 1000.]
        c[:, :, 1, 9] = [150., 450., 850.]
        c[:, :, 0, 22, 2] = 600.
        w = summarize(c, h)["windows"]
        self.assertEqual(set(w), {"private", "split", "shared", "phase", "scramble"})
        for name, target in (("private", [1., -1., 2.]), ("shared", [-1., 1., -2.]),
                             ("scramble", [4., 200./75, -1.]), ("phase", [2., 0., 0.])):
            np.testing.assert_allclose([item["seed"]["mean"] for item in w[name]], target)
        first = w["split"][0]
        self.assertEqual(first["panel"]["means"], [.5]*8)
        self.assertEqual(first["homes"], [4.5]+[0.]*8)
        self.assertEqual(first["omit"], [0., .5625])

    def test_duplicates_and_uncertainty(self):
        c, h = panel()
        c[:, 0, 1, 21, 2] -= 9*np.arange(1, 17)
        c[:, 0, 1, 85, 2] -= 12*np.arange(1, 17)
        h[..., 34] = h[..., 33]
        h[..., 35] = h[..., 15]
        d = summarize(c, h)
        json.dumps(d, allow_nan=False)
        self.assertEqual(d["distinct_within"], 288*85)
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
