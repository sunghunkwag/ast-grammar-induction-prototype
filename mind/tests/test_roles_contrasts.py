"""Synthetic paired effects for equal-size removals of predictive lags."""
import json
import unittest

import numpy as np

from roles.contrasts import analyze, render


def panel():
    base = np.tile([100., 400., 800.], (16, 9, 1))
    prices = np.broadcast_to(base[:, :, None, None, :], (16, 9, 3, 8, 3)).copy()
    prices[:, :, :, 0] += [10., 30., 60.]
    return prices, base


class ContrastTest(unittest.TestCase):
    def test_penalties_and_components(self):
        prices, base = panel()
        prices[:, :, :, 1:, :] += [5., 10., 20.]
        prices[:, :, 1, 0, 2] -= 70.
        prices[:, :, 2, 0, 2] -= 10.
        r = analyze(prices, base)
        self.assertTrue(r["specific"])
        self.assertFalse(r["criteria"][1]["largest"])
        self.assertEqual(r["excess"][1], [-.05]+[.1]*7)
        self.assertEqual([r["contrasts"][0][i]["mean"] for i in range(3)], [.2]*3)
        self.assertEqual([stage[2]["mean"] for stage in r["components"]], [.2, -.35, .3])
        self.assertEqual(r["contrasts"][2][2]["mean"], .15)
        text = render(json.loads(json.dumps(r, allow_nan=False)))
        self.assertIn("-0.350000", text)
        self.assertIn("| 16 |", text)

    def test_strict_and_two_stage(self):
        prices, base = panel()
        prices[:, :, 2, 0, 2] = 820.
        self.assertFalse(analyze(prices, base)["specific"])
        prices[0, 0, 2, 0, 2] = np.nextafter(820., np.inf)
        self.assertTrue(analyze(prices, base)["specific"])
        prices[:, :, 0, 1, 2] = 860.
        r = analyze(prices, base)
        self.assertFalse(r["specific"])
        self.assertFalse(r["criteria"][0]["largest"])
        self.assertTrue(r["criteria"][0]["threshold"])

    def test_panels_and_omissions(self):
        prices, base = panel()
        prices[:, :, 0, 0, 2] = 800.
        prices[::8, :, 0, 0, 2] = 1200.
        prices[:, :, 2, 0, 2] = 800.
        prices[:, 2, 2, 0, 2] = 1250.
        result = analyze(prices, base)
        self.assertFalse(result["specific"])
        self.assertFalse(result["criteria"][0]["lower"])
        self.assertFalse(result["criteria"][2]["omission"])
        row = result["contrasts"][0][2]
        self.assertEqual(row["seeds"], ([2.]+[0.]*7)*2)
        self.assertEqual(row["panel"]["means"], [2.]+[0.]*7)
        last = result["contrasts"][-1][-1]
        self.assertEqual(last["homes"], [0., 0., 2.25]+[0.]*6)
        self.assertEqual(last["omit"], [0., 2.25/8])

    def test_cancellation_and_equal_weighting(self):
        prices, base = panel()
        prices[:, :, :, 1, 2] += 14.
        a = analyze(prices, base)
        b = analyze(prices, base + [1., 2., 3.])
        self.assertEqual(a["contrasts"], b["contrasts"])
        self.assertNotEqual(a["excess"], b["excess"])
        self.assertEqual(a["contrasts"][2][2]["mean"], .29)

    def test_invalid_panels(self):
        prices, base = panel()
        for x, b in ((prices[..., :-1], base), (prices, base[:, :-1])):
            with self.assertRaises(ValueError):
                analyze(x, b)
        for value in (np.inf, -1., 100., np.nan, 9701.):
            prices[0, 0, 0, 2, 1] = value
            with self.assertRaises(ValueError):
                analyze(prices, base)


if __name__ == "__main__":
    unittest.main()
