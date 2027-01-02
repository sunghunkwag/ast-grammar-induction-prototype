"""Synthetic weighting, missing-window and positional tests for the reach diagnostic."""
import unittest

import numpy as np

from gaps import reach_report as report


def panel():
    rows = np.empty((9,8,2,2,3,6),dtype=float)
    rows[:,:,:,0] = [10,6,4,3,20,9]
    rows[:,:,:,1] = [10,5,4,4,20,8]
    return rows


def receipt(rows):
    return dict(rows=rows.tolist(),widths=[list(range(5,13))]*9,unique_widths=72,
                elapsed_s=2.25,cpu_s=2.2)


class ReachReport(unittest.TestCase):
    def test_repeated_queries_and_report(self):
        x = panel()
        d = report.summarize(x)
        self.assertTrue(report.positional(d))
        np.testing.assert_allclose(d["Full"]["contrasts"][0,2],[.2,.1,.1])
        np.testing.assert_allclose(d["26–200"]["omit"][4,2],[.2,.1,.1])
        text = report.render(receipt(x))
        self.assertTrue(text.endswith("\n"))
        self.assertIn("**met the positional structure criterion**",text)
        self.assertIn("| Full | Union | 9 | +20.00000 |",text)
        self.assertIn("| Full | Union | Latest | 60.00000 | 40.00000 | 30.00000 | +20.00000 "
                      "| 45.00000 | 1,440 | 864 | 576.0000 | 432.0000 | 2,880.0000 | 1,296.0000 | 45.00000 |",text)
        self.assertIn("| 26–200 | Weather | +20.00000 | +10.00000 | +10.00000 |",text)

    def test_denominators_and_equal_home_weights(self):
        x = panel()
        x[0,:,1] = 0
        x[0,0,1] = [90,72,9,9,100,100]
        x[1,0,1] = [90,72,9,9,100,100]
        d = report.summarize(x)
        late = d["26–200"]
        self.assertEqual(late["valid"][0,0],1)
        # The full-query rate divides the sum of counts by the sum of exposures.
        self.assertAlmostEqual(d["Full"]["rates"][0,0,2,0],(.78+7*.6)/8)
        self.assertAlmostEqual(late["rates"][1,0,2,0],(.8+7*.6)/8)
        self.assertAlmostEqual(late["omit"][1,2,0],(.7+7*.2)/8)
        self.assertAlmostEqual(late["omit"][1,2,2],(0+7*.1)/8)
        self.assertAlmostEqual(report.mean(late["rates"])[0,2,4],(1+(1+7*.45)/8+7*.45)/9)

    def test_one_home_cannot_supply_all_advantage_or_excess(self):
        x = panel()
        x[1:,:,1,1,:,1] = 6
        d = report.summarize(x)
        self.assertGreater(report.mean(d["26–200"]["contrasts"])[2,2],0)
        self.assertFalse(report.positional(d))
        x[1:,:,1,0,:,1] = 4
        x[1:,:,1,1,:,1] = 3
        d = report.summarize(x)
        self.assertGreater(d["26–200"]["omit"][0,2,2],0)
        self.assertFalse(report.positional(d))

    def test_early_is_descriptive_and_displacement_uses_excess(self):
        x = panel()
        x[:,:,0,0,:,1] = 5
        self.assertTrue(report.positional(report.summarize(x)))
        x[:,:,1,1,:,2] = 1
        d = report.summarize(x)
        self.assertLess(d["26–200"]["contrasts"][0,2,2],0)
        self.assertFalse(report.positional(d))
        x = panel()
        x[:,:,0,0,:,1] = 1
        self.assertFalse(report.positional(report.summarize(x)))

    def test_missing_home_panel_and_loss(self):
        x = panel()
        x[1:,:,1] = 0
        x[0,0,1,...,4:] = 0
        d = report.summarize(x)
        self.assertEqual(d["26–200"]["valid"][0].tolist(),[8,7])
        self.assertFalse(report.positional(d))
        self.assertTrue(np.isnan(d["26–200"]["omit"][0]).all())
        text = report.render(receipt(x))
        self.assertIn("| 26–200 | Union | 1 | +20.00000 | — |",text)
        self.assertIn("| Speech |  | 26–200 | 80 | 0 | 1 |",text)
        self.assertIn("| ECG |  | 26–200 | 0 | 8 | 8 |",text)
        x[:,:,1] = 0
        text = report.render(receipt(x))
        self.assertIn("**missed the positional structure criterion**",text)
        self.assertNotIn("nan",text)
        self.assertIn("| 26–200 | Union | 0 | — |",text)

    def test_interval_and_invalid_receipts(self):
        self.assertEqual(report.interval(np.array([0.,.1,np.nan])), "[-58.53102, +68.53102]")
        x = panel()
        x[0,0,0,0,0,0] += 1
        with self.assertRaisesRegex(ValueError,"denominators"):
            report.summarize(x)
        doc = receipt(panel())
        doc["unique_widths"] = 9
        with self.assertRaisesRegex(ValueError,"width inventory"):
            report.render(doc)
