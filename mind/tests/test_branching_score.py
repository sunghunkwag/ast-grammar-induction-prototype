"""Synthetic boundaries and leakage checks for conditional context search."""

import json
import unittest

import numpy as np

from branching.score import LABELS, MENUS, PAIRS, stats, summarize


def panel():
    costs = np.tile([120., 460., 6400.-5504.-51200/65536], (16, 9, 2, 22, 1))
    hashes = np.array([f"{i:064x}" for i in range(22)], dtype="S64")
    return costs, np.tile(hashes, (16, 9, 2, 1))


class BranchingScore(unittest.TestCase):
    def test_forward_layout(self):
        self.assertEqual((len(LABELS), len(set(LABELS))), (22, 22))
        self.assertEqual(LABELS[-5:], ("adapt", "shuffle", "local", "best_set", "best_tree"))
        self.assertEqual(set().union(*MENUS.values()), set(range(20)))
        for prefix, size in (("", 15), ("restricted_", 12)):
            self.assertEqual(list(MENUS[prefix+"base"]), list(range(size)))
            self.assertEqual(list(MENUS[prefix+"full"]), [*range(size), 17])
            self.assertEqual(list(MENUS[prefix+"null"]), [*range(size), 18])
        for method in LABELS[12:17]+LABELS[18:20]:
            self.assertIn(("adapt", method), PAIRS)

    def test_support_ties_and_restricted_choices(self):
        c, h = (a[0, :2] for a in panel())
        c[:, 0, 12:15, 2] = 700.  # First support fit wins the tie.
        c[:, 0, 17:19, 2] = 710.
        c[:, 0, 20:, 2] = 600.  # Hindsight cannot enter any forward menu.
        c[:, 1, 12] = [140., 510., 910.]
        c[:, 1, 17] = [90., 490., 760.]
        c[:, 1, 18, 2] = 690.
        c[:, 1, 20:, 2] = [710., 500.]
        result = stats(c, h)
        self.assertEqual(result["full_adapt_selected"], 0)
        self.assertEqual(result["restricted_full_adapt_selected"], 2)
        self.assertEqual(result["restricted_null_shuffle_selected"], 2)
        self.assertEqual(result["full_changed_base"], 0)
        self.assertEqual(result["restricted_full_changed_restricted_base"], 2)
        for j, size in enumerate((25, 100, 200)):
            self.assertEqual(result[f"full_bpb{size}"], c[0, 1, 12, j]/size)
            self.assertEqual(result[f"restricted_full_bpb{size}"], c[0, 1, 17, j]/size)
        self.assertEqual(result["forward_full_vs_base_pct"], 0.)
        self.assertGreater(result["oracle_full_vs_base_pct"], 0.)
        self.assertLess(result["forward_restricted_full_vs_restricted_null_pct"], 0.)
        self.assertEqual(result["ref_bits"], 2*710)
        self.assertEqual(result["oracle_bits"], 2*500)

    def test_exact_charged_decision_with_fallback(self):
        c, h = panel()
        c[..., 7:, 2] += 40.
        c[:, :, 1, 21, 2] -= 168.
        # A native choice saves 40 bits over the optimal fixed set.
        equality = summarize(c, h)
        self.assertEqual(equality["decision"], "implement")
        p = equality["pooled"]
        self.assertEqual(p["opportunity_pct"], 2.)
        self.assertEqual(p["isolated_pct"], 168/64)
        self.assertEqual(p["paid_bits"], 144*6400)
        self.assertEqual(p["full_adapt_selected"], 0)
        c[0, 0, 1, 21, 2] = np.nextafter(c[0, 0, 1, 21, 2], np.inf)
        below = summarize(c, h)
        self.assertEqual(below["pooled"]["opportunity_pct"], 2.)
        self.assertEqual(below["decision"], "omit")
        c[..., 21, 2] = c[..., 20, 2]-25.
        self.assertEqual(stats(c[0], h[0])["gain_bits"], 0.)

    def test_optima_check_all_fixed_and_conditional_endpoints(self):
        c, h = panel()
        c[..., 20:, 0] += 10.  # Prefix costs need not be minimal.
        self.assertEqual(summarize(c, h)["decision"], "omit")
        for phase in range(2):
            for i in (7, 8, 9, 10, 11, 12, 15):
                c[3, 1, phase, i, 2] -= 1.
                with self.assertRaisesRegex(ValueError, "optimal set"):
                    summarize(c, h)
                c[3, 1, phase, i, 2] += 1.
            for i in (13, 14, 16, 17, 18, 19, 20):
                c[3, 1, phase, i, 2] -= 1.
                with self.assertRaisesRegex(ValueError, "optimal tree"):
                    summarize(c, h)
                c[3, 1, phase, i, 2] += 1.

    def test_uncertainty_and_trajectory_counts(self):
        c, h = panel()
        c[:, 0, 1, 21, 2] -= 9*np.arange(1, 17)
        h[..., 19] = h[..., 18]
        h[..., 20] = h[..., 12]
        doc = summarize(c, h)
        json.dumps(doc, allow_nan=False)
        self.assertEqual(doc["distinct_within"], 288*20)
        self.assertEqual(doc["duplicate_within"], 288*2)
        self.assertEqual(doc["duplicate_causal"], 288)
        self.assertEqual(doc["duplicate_query"], 144)
        self.assertEqual(doc["pooled"]["improved"], 16)
        self.assertEqual(doc["homes"][0]["improved"], 16)
        self.assertEqual(doc["homes"][1]["improved"], 0)
        for k in ("opportunity_pct", "isolated_pct"):
            self.assertEqual(doc["paired_95"][k]["pairs"], [i/64 for i in range(1, 17)])
            self.assertEqual(doc["grouped_95"][k]["means"], [i/64 for i in range(5, 13)])
            self.assertEqual(doc["omit_ranges"][k], [0., (9*8.5)/(8*64)])

    def test_invalid_prices_and_layout(self):
        c, h = panel()
        for x, a in ((c[:-1], h), (c, h[..., :-1]), (c.astype(np.float32), h),
                     (c, h.astype("S32"))):
            with self.assertRaises(ValueError):
                summarize(x, a)
        for bad in (np.inf, np.nan, 0., 3201., 460.):
            c[0, 0, 0, 0, 0] = bad
            with self.assertRaises(ValueError):
                summarize(c, h)


if __name__ == "__main__":
    unittest.main()
