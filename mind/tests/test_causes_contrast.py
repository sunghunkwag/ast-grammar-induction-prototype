"""Synthetic checks of objective transfer, aliases and the paired panel unit."""
import unittest

import numpy as np

from causes import contrast


def synthetic():
    history = np.full((9, 8, 3, 2), 4.)
    history[..., 2, 1] -= 0.125
    costs = np.tile([100., 400., 800.], (9, 8, 2, 4, 1))
    costs[:, :, 0, 2] += [5., 8., 20.]
    costs[:, :, 1, 2] -= [2., 5., 12.5]
    extra = dict(history=history, costs=costs,
                 hashes=np.full((9, 8, 2, 4), b"a"*64, dtype="S64"),
                 masks=np.tile(np.arange(4, dtype=np.uint16), (9, 8, 1)),
                 vectors=np.array([2]*72+[3]*18, dtype=np.int64))
    arrays = dict(costs=np.tile([100., 400., 800.], (16, 9, 2, 64, 1)),
                  hashes=np.full((16, 9, 2, 64), b"b"*64, dtype="S64"),
                  rules=np.zeros((16, 9, 2, 3, 12), dtype=np.uint8))
    return dict(history=dict(adjacent=[0., 0., 0.])), arrays, extra, dict(cpu_s=2., elapsed_s=1., bytes=750)


class ObjectiveTests(unittest.TestCase):
    def test_exact_half_and_support_isolation(self):
        _, _, x, _ = synthetic()
        result = contrast.diagnostic(x["history"], x["costs"])
        self.assertTrue(result["passed"])
        self.assertEqual(result["train"], 0.125)
        self.assertEqual(result["gain"], 0.0625)
        self.assertEqual(result["late"], 0.075)
        self.assertEqual(result["omit"], [0.0625]*9)
        x["costs"][:, :, 0, 2] *= 2
        self.assertEqual(result, contrast.diagnostic(x["history"], x["costs"]))
        x["costs"][0, 0, 1, 2, 2] = np.nextafter(787.5, np.inf)
        self.assertFalse(contrast.diagnostic(x["history"], x["costs"])["passed"])

    def test_independent_failures(self):
        for criterion in ("train", "late", "local", "omit"):
            with self.subTest(criterion=criterion):
                _, _, x, _ = synthetic()
                c = x["costs"][:, :, 1]
                if criterion == "train":
                    x["history"][..., 2, 1] = 4.
                elif criterion == "late":
                    c[:, :, 2, 1] = 387.5
                elif criterion == "local":
                    c[:, :, 3] = c[:, :, 2]
                else:
                    c[:, :, 2] = c[:, :, 0]
                    c[4, :, 2, 2] -= 112.5
                d = contrast.diagnostic(x["history"], x["costs"])
                self.assertEqual(min(d["omit"]) if criterion == "omit" else d[criterion], 0.)
                self.assertFalse(d["passed"])

    def test_eight_panels_and_rule_mapping(self):
        panel = np.zeros((9, 8))
        panel[:, 2] = 8.
        np.testing.assert_allclose(contrast.panel(panel), [1., 1.-2.3646242515927844, 1.+2.3646242515927844])
        _, a, x, _ = synthetic()
        a["rules"][:, 2, :, 2, 11] = 1
        a["costs"][:, 2, :, 57, 2] = 820.
        masks, costs, _ = contrast._controls(a, x)
        self.assertEqual(masks[2, 7].tolist(), [0, 1, 2, 3, 0, 2340, 2048])
        self.assertEqual(costs[2, 7, 1, :, 2].tolist(), [800., 800., 787.5, 800., 800., 800., 820.])
        a["hashes"][15, 2, 1, 57] = b"c"*64
        with self.assertRaises(ValueError):
            contrast._controls(a, x)

    def test_report_costs_paths_and_signed_windows(self):
        doc, a, x, meta = synthetic()
        x["hashes"][:, :, 0, 2] = b"c"*64
        x["hashes"][1, 4, 1, 2] = b"d"*64
        report = contrast.render(doc, a, x, meta)
        self.assertIn("met the registered diagnostic", report)
        self.assertIn("| Query | Mixture | 3.920000 | 3.950000 | 3.937500 | 3.960000 | 3.925000 |", report)
        self.assertIn("| Mixture vs Stage | -0.100000", report)
        self.assertIn("| 72 | 1 |", report)
        self.assertIn("| Training | 73,728 | 11,796,480 | 47,185,920 | 294,912 | 144 | 4,718,592 | 147,456 |", report)
        self.assertIn("| Evaluation | 28,800 | 4,608,000 | 18,432,000 | 73,728 | 54 | 2,764,800 | 86,400 |", report)
        self.assertIn("576 paths, 29,491,200 mixture terms", report)
        self.assertEqual(len(contrast.PAIRS), len(set(contrast.PAIRS)))


if __name__ == "__main__":
    unittest.main()
