"""Synthetic visits isolate the graph menus, support choices and exact decision."""
import json
import unittest
from fractions import Fraction

import numpy as np

from carry.score import LABELS as CARRY
from edges.score import LABELS, MENUS, PAIRS, _bound, stats, summarize


def panel():
    # A total charge of exactly 6,400 bits per visit makes the gate 128 bits.
    costs = np.tile([120., 460., 6400.-5504.-51200/65536], (16, 9, 2, 49, 1))
    tags = np.array([f"{i:064x}" for i in range(49)], dtype="S64")
    return costs, np.tile(tags, (16, 9, 2, 1))


class GraphScore(unittest.TestCase):
    def test_column_order_and_menus(self):
        self.assertEqual((len(LABELS), len(set(LABELS))), (49, 49))
        self.assertEqual(LABELS[:35], CARRY[:35])
        self.assertEqual(LABELS[35:], ("marginal", "winner", "runner", "nearest", "half",
                                       "matching", "positive", "online", "graph", "shuffle_graph",
                                       "local_graph", "random_graph", "fixed", "optimal"))
        self.assertEqual(MENUS["native"], list(range(7)))
        self.assertEqual(MENUS["previous"], list(range(35)))
        self.assertEqual(MENUS["base"], list(range(43)))
        self.assertEqual(MENUS["full"], list(range(44)))
        self.assertEqual(MENUS["null"], [*range(43), 44])
        self.assertEqual(set().union(*MENUS.values()), set(range(47)))
        self.assertEqual(len(set(PAIRS)), len(PAIRS))
        for menu in ("base", "full", "null"):
            self.assertEqual(MENUS["restricted_"+menu], MENUS[menu][6:])
            for other in ("previous", "native"):
                self.assertIn((menu, other), PAIRS)
        for i, name in enumerate(LABELS[:47]):
            self.assertEqual(MENUS[name], [i])
            if name != "graph":
                self.assertIn(("graph", name), PAIRS)

    def test_gate_columns(self):
        # One unbeatable option per row shows the full set membership.
        c = np.full((49, 49), 800.)
        np.fill_diagonal(c, 500.)
        ref, expanded = _bound(c)
        self.assertEqual(np.flatnonzero(ref == 500.).tolist(), [*range(43), 47])
        self.assertEqual(np.flatnonzero(ref > expanded).tolist(), [43, 48])
        self.assertTrue((expanded <= ref).all())

    def test_fixed_control_stays_out_of_support(self):
        c, h = panel()
        c[..., 47, 2] -= 256.
        c[:, :, 1, 48, 2] -= 288.
        c[:, :, 1, 44:47, 2] = 500.
        d = summarize(c, h)
        p = d["pooled"]
        self.assertEqual(d["decision"], "omit")
        self.assertEqual(p["opportunity_pct"], .5)
        self.assertEqual(p["base_bpb200"], c[0, 0, 1, 0, 2]/200)
        self.assertEqual(p["ref_bits"], 144*c[0, 0, 1, 47, 2])
        self.assertEqual(p["oracle_bits"], 144*c[0, 0, 1, 48, 2])
        self.assertEqual(p["restriction_bits"], 144*32.)

    def test_signed_grid_gap_and_fallback(self):
        c, h = (a[0, :2] for a in panel())
        # Fixed includes a predecessor unavailable to the action table.
        c[:, 1, 47:, 2] = [[500., 800.], [700., 600.]]
        c[1, 1, 42, 2] = 550.
        p = stats(c, h)
        self.assertEqual(p["restriction_bits"], -200.)
        self.assertEqual(p["restriction_bpb200"], -.5)
        self.assertEqual((p["gain_bits"], p["improved"]), (0., 0))

    def test_support_fixes_one_index_for_all_prefixes(self):
        c, h = (a[0, :3] for a in panel())
        c[:, 0, 43, 2] = 720.
        c[:, 0, 45:, 2] = 500.
        c[1, 0, 1, 2] = 680.
        c[2, 0, 42, 2] = 720.  # Earlier column wins an endpoint tie.
        c[2, 0, 43, 0] = 50.
        c[:, 1, 43] = [130., 490., 960.]
        c[:, 1, 44, 2] = 600.
        c[:, 1, 48, 2] = 500.
        p = stats(c, h)
        self.assertEqual(p["oracle_bits"], 1500.)
        self.assertEqual(p["full_graph_selected"], 1)
        self.assertEqual(p["restricted_full_graph_selected"], 2)
        self.assertEqual(p["null_shuffle_graph_selected"], 0)
        self.assertEqual(p["full_changed_base"], 1)
        self.assertLess(p["forward_full_vs_base_pct"], 0)
        for j, size in enumerate((25, 100, 200)):
            expected = (c[0, 1, 43, j]+c[1, 1, 1, j]+c[2, 1, 42, j])/(3*size)
            self.assertEqual(p[f"full_bpb{size}"], expected)

    def test_duplicate_forecast_and_shuffled_choice(self):
        c, h = (a[0, :2] for a in panel())
        c[:, 0, 43:45, 2] -= 1.
        h[0, 1, 43] = h[0, 1, 0]
        h[1, 1, 44] = h[1, 1, 0]
        p = stats(c, h)
        self.assertEqual(p["full_graph_selected"], 2)
        self.assertEqual(p["null_shuffle_graph_selected"], 2)
        self.assertEqual(p["full_changed_base"], 1)
        self.assertEqual(p["null_changed_base"], 1)
        self.assertEqual(p["full_changed_null"], 2)

    def test_exact_threshold(self):
        c, h = panel()
        c[:, :, 1, 43, 2] -= 128.
        d = summarize(c, h)
        self.assertEqual(d["decision"], "implement")
        self.assertEqual(d["pooled"]["paid_bits"], 144*6400)
        self.assertEqual(d["pooled"]["full_graph_selected"], 0)
        self.assertEqual(d["pooled"]["opportunity_pct"], 2.)
        c[0, 0, 1, 43, 2] = np.nextafter(c[0, 0, 1, 43, 2], np.inf)
        below = summarize(c, h)
        self.assertEqual(below["pooled"]["opportunity_pct"], 2.)
        self.assertEqual(below["decision"], "omit")

    def test_different_pool_cost_and_independent_fractional_decision(self):
        c, h = panel()
        rng = np.random.default_rng(6)
        c[..., 2] = rng.uniform(600., 1300., c.shape[:-1])
        c[:, :, 1, 43, 2] -= 90.
        gain = paid = Fraction()
        for q in c[:, :, 1, :, 2].reshape(144, 49):
            prices = list(map(Fraction, q.tolist()))
            ref = min(*prices[:43], prices[47])
            gain += ref - min(ref, prices[43], prices[48])
            paid += prices[0] + 5504 + Fraction(51200, 65536)
        d = summarize(c, h)
        self.assertEqual(d["decision"], "implement" if 50*gain >= paid else "omit")
        self.assertAlmostEqual(d["pooled"]["opportunity_pct"], float(100*gain/paid))

    def test_disjoint_windows(self):
        c, h = panel()
        c[:, :, 1, 43] = [100., 400., 800.]
        c[:, :, 1, 42] = [125., 350., 950.]
        c[:, :, 1, 41] = [75., 450., 650.]
        c[:, :, 1, 38] = c[:, :, 1, 43]
        c[:, 0, 1, 38, 0] += 112.5
        c[:, :, 1, 45] = [200., 700., 1000.]
        c[:, :, 1, 46] = [75., 300., 600.]
        w = summarize(c, h)["windows"]
        self.assertEqual(set(w), {"online", "positive", "nearest", "local_graph", "random_graph"})
        for name, target in (("online", [1., -1., 2.]), ("positive", [-1., 1., -2.]),
                             ("local_graph", [4., 200./75, -1.]), ("random_graph", [-1.]*3)):
            np.testing.assert_allclose([item["seed"]["mean"] for item in w[name]], target)
        first = w["nearest"][0]
        self.assertEqual(first["panel"]["means"], [.5]*8)
        self.assertEqual(first["homes"], [4.5]+[0.]*8)
        self.assertEqual(first["omit"], [0., .5625])

    def test_duplicates_and_uncertainty(self):
        c, h = panel()
        c[:, 0, 1, 48, 2] -= 9*np.arange(1, 17)
        h[..., 35] = h[..., 11]
        h[..., 47] = h[..., 35]
        d = summarize(c, h)
        json.dumps(d, allow_nan=False)
        self.assertEqual(d["distinct_within"], 288*47)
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

    def test_reject_incomplete_or_invalid_panel(self):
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
