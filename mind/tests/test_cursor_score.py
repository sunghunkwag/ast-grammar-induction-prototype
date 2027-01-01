"""Synthetic decision and accounting checks for the cursor screen."""

import json
import unittest

import numpy as np

from cursor.score import GROUPS, LABELS, MENUS, PAIRS, stats, summarize


def panel():
    # One query costs exactly 6,400 bits including the fixed program and steps.
    costs = np.tile([120., 460., 6400.-5504.-51200/65536], (16, 9, 2, 63, 1))
    digests = np.array([f"{i:064x}" for i in range(63)], dtype="S64")
    return costs, np.tile(digests, (16, 9, 2, 1))


class CursorScore(unittest.TestCase):
    def test_order_and_controls(self):
        self.assertEqual((len(LABELS), len(set(LABELS))), (63, 63))
        self.assertEqual(GROUPS, ("exact", "clean", "private", "fixed",
                                  "adapt", "shuffle", "local", "restart"))
        self.assertEqual(list(MENUS["base"]), list(range(28)))
        self.assertEqual(list(MENUS["full"]), [*range(28), *range(35, 42)])
        self.assertEqual(list(MENUS["null"]), [*range(28), *range(42, 49)])
        for i, rule in enumerate(GROUPS, start=1):
            self.assertEqual(list(MENUS[rule]), list(range(7*i, 7*i+7)))
            self.assertEqual(list(MENUS["solo_"+rule]), [7*i])
            if rule != "adapt":
                self.assertIn(("adapt", rule), PAIRS)
                self.assertIn(("solo_adapt", "solo_"+rule), PAIRS)

    def test_query_cannot_choose_forward_paths(self):
        c, h = (a[0, :2] for a in panel())
        c[:, 0, 36:38, 2] = 710.  # Support tie. Choose the first mixture.
        c[:, 0, 37, 0] = 10.
        c[:, 1, 36] = [130., 490., 960.]
        c[:, 1, 37] = [40., 300., 650.]
        c[:, 1, 35, 2] = 810.
        c[:, 1, 28:35, 2] = 510.  # Fixed cannot expand the reference.
        c[:, 1, 42:49, 2] = 600.
        c[:, 1, 49:, 2] = 500.
        # On the second visit a different column has the same wire trajectory.
        h[1, 1, 36] = h[1, 1, 0]
        c[1, 1, 36] = c[1, 1, 0]
        out = stats(c, h)
        self.assertEqual(out["oracle_bits"], 2*650)
        self.assertEqual(out["full_adapt_selected"], 2)
        self.assertEqual(out["full_changed_base"], 1)
        self.assertEqual(out["null_shuffle_selected"], 0)
        self.assertGreater(out["oracle_full_vs_base_pct"], 0)
        self.assertLess(out["oracle_full_vs_null_pct"], 0)
        self.assertLess(out["forward_full_vs_base_pct"], 0)
        for i, size in enumerate((25, 100, 200)):
            self.assertEqual(out[f"full_bpb{size}"], c[:, 1, 36, i].mean()/size)
        self.assertEqual(out["solo_adapt_bpb200"], 810./200)

    def test_exact_decision_even_when_display_rounds_up(self):
        c, h = panel()
        c[:, :, 1, 41, 2] -= 128.
        equality = summarize(c, h)
        self.assertEqual(equality["decision"], "implement")
        self.assertEqual(equality["pooled"]["paid_bits"], 144*6400)
        self.assertEqual(equality["pooled"]["full_adapt_selected"], 0)
        self.assertEqual(equality["pooled"]["opportunity_pct"], 2.)
        c[0, 0, 1, 41, 2] = np.nextafter(c[0, 0, 1, 41, 2], np.inf)
        below = summarize(c, h)
        self.assertEqual(below["pooled"]["opportunity_pct"], 2.)
        self.assertEqual(below["decision"], "omit")

    def test_omissions_pairing_and_duplicates(self):
        c, h = panel()
        c[:, 0, 1, 35, 2] -= 9*np.arange(1, 17)
        h[:, :, :, 62] = h[:, :, :, 61]
        report = summarize(c, h)
        json.dumps(report, allow_nan=False)
        self.assertEqual(report["distinct_within"], 288*62)
        self.assertEqual(report["duplicate_within"], 288)
        self.assertEqual(report["pooled"]["improved"], 16)
        self.assertEqual(report["homes"][0]["improved"], 16)
        self.assertEqual(report["homes"][1]["improved"], 0)
        key = "opportunity_pct"
        self.assertEqual(report["paired_95"][key]["pairs"], [i/64 for i in range(1, 17)])
        self.assertEqual(report["grouped_95"][key]["means"], [i/64 for i in range(5, 13)])
        self.assertEqual(report["omit_ranges"][key], [0., (9*8.5)/(8*64)])

    def test_reject_incomplete_or_impossible_costs(self):
        c, h = panel()
        for x, hashes in ((c[:-1], h), (c, h[:, :, :, :-1]),
                          (c.astype(np.float32), h), (c, h.astype("S32"))):
            with self.assertRaises(ValueError):
                summarize(x, hashes)
        for bad in (np.inf, np.nan, 0., 3201., 460.):
            c[0, 0, 0, 0, 0] = bad
            with self.assertRaises(ValueError):
                summarize(c, h)


if __name__ == "__main__":
    unittest.main()
