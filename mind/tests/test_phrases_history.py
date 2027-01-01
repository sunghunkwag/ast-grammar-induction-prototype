"""Synthetic checks on historical profile groups and symmetric cost attribution."""
import json
import unittest

import numpy as np

from phrases.history import analyze, effects, render, weights, work


class HistoryTest(unittest.TestCase):
    def test_profiles_exact_exclusion_and_no_later_rows(self):
        training = np.ones((9, 8, 64))
        training[0] += np.arange(64)
        # Same total, different vectors. The second split is only one ULP.
        training[1, 0, 0], training[1, 1, 0] = .5, 1.5
        training[8, 2, 1] = np.nextafter(1., 2.)
        p, profiles = weights(training)
        np.testing.assert_array_equal(profiles[0], [2, 3, 3, 3])
        np.testing.assert_allclose(p[0, 0, 0], 1/64)
        np.testing.assert_allclose(p[1, 0, 0, :, 0], .5)
        np.testing.assert_allclose(p[1, 0, 0, :, 1:], .5/63)
        training[0] *= 10.
        training[8, 2:, :] += np.arange(64)
        q, _ = weights(training)
        np.testing.assert_array_equal(q[:, 0, 0], p[:, 0, 0])
        self.assertFalse(np.array_equal(q[:, 0, 1], p[:, 0, 1]))

    def test_scaling_and_mass(self):
        training = np.ones((9, 8, 64))
        training[:, :, 0] += 8
        p, _ = weights(training)
        for g in range(4):
            for h in range(4):
                plain, grouped = p[:, 5, g, h]
                self.assertAlmostEqual(plain[0]/plain[1], 2**(-h-1))
                self.assertAlmostEqual(grouped[0]/grouped[1:].sum(), 2**(-h-1))

    def test_interaction_and_dominance(self):
        g, h = np.indices((4, 4))
        repeat = lambda x: np.tile(x, (9, 1, 1))
        r = effects(repeat(g+2*h+g*h))
        np.testing.assert_allclose(r["mean"], [[1.5, 2.5, 4.], [2.5, 3.5, 6.],
                                              [3.5, 4.5, 8.], [7.5, 10.5, 18.]])
        self.assertTrue(r["dominant"])
        self.assertFalse(effects(repeat(g+h))["dominant"])
        self.assertFalse(effects(repeat(-3*g+2*h))["dominant"])
        isolated = repeat(g)
        isolated[4] += 10*h
        self.assertFalse(effects(isolated)["dominant"])

    def test_diagonal_and_sign_validation(self):
        priors, profiles = weights(np.ones((9, 8, 64)))
        costs = np.ones((2, 9, 4, 4, 3))*[25, 100, 200]
        costs *= np.arange(1, 5)[None, None, None, :, None]
        tags = np.array([f"{i:064x}" for i in range(288)]).reshape(2, 9, 4, 4)
        record = dict(costs=costs.tolist(), hashes=tags.tolist())
        a = dict(grown=costs[0, :, 0].copy(), grown_hashes=np.stack(
            [tags[0, :, j, j] for j in range(4)], axis=1).astype("S64"))
        primary = dict(history=dict(adjacent=[-1., -1., -1.]))
        args = (a, primary, priors, profiles, record)
        result = analyze(*args)
        self.assertTrue(result["mask"]["dominant"])
        doc = dict(results=result, cpu_s=1., elapsed_s=1., work=work())
        self.assertIn("effective number", render(json.loads(json.dumps(doc, allow_nan=False))))
        primary["history"]["adjacent"][0] = 1.
        with self.assertRaisesRegex(ValueError, "sign"):
            analyze(*args)
        primary["history"]["adjacent"][0] = -1.
        record["costs"][0][3][0][0][0] += 1.
        with self.assertRaisesRegex(ValueError, "diagonal"):
            analyze(*args)
        record["costs"][0][3][0][0][0] -= 1.
        record["hashes"][0][3][0][0] = "f"*64
        with self.assertRaisesRegex(ValueError, "diagonal"):
            analyze(*args)


if __name__ == "__main__":
    unittest.main()
