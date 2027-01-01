"""Small synthetic fixtures for the cross-home dynamics screen."""
import unittest

import numpy as np

from predictive.maps import delta, designs, shifted, transition


class PredictiveMapsTests(unittest.TestCase):
    def test_shifted_windows_use_absolute_msb_first_offsets(self):
        data = bytes((29 * i + 187) % 256 for i in range(224))
        bits = "".join(f"{byte:08b}" for byte in data)
        end = len(bits) - 1600
        for start in (0, 1, 3, 7, 8, 35, end-1, end):
            expected = int(bits[start:start+1600], 2).to_bytes(200, "big")
            self.assertEqual(shifted(data, start), expected)
        for start in (-1, end+1):
            with self.assertRaises(ValueError):
                shifted(data, start)

    def test_two_bank_means_and_zero_predecessor(self):
        x = np.zeros((4, 16, 4))
        x[0, :8, 0] = np.arange(1, 9) / 16
        x[0, 15, 3] = -.5
        x[1] = x[0]
        x[1, 8:, 2] = .25
        x[2, :8, 1] = .125
        expected = np.zeros((4, 8))
        expected[0, [0, 7]] = (36/128, -1/16)
        expected[1, 6] = .25
        expected[2, [0, 1, 6, 7]] = (-36/128, .125, -.25, 1/16)
        expected[3, 1] = -.125
        np.testing.assert_array_equal(delta(x), expected)
        np.testing.assert_array_equal(delta(x[1:])[0], expected[0] + expected[1])
        with self.assertRaises(ValueError):
            delta(x[:, :8])

    def test_no_cross_home_pairs_or_intercept(self):
        d = np.zeros((4, 8))
        d[0, 2], d[-1, 5] = .5, -.75
        # Concatenation would create seven spurious transitions from 5 to 2.
        np.testing.assert_array_equal(transition([d] * 9, 4), np.zeros((8, 8)))
        with self.assertRaises(ValueError):
            transition([d] * 8, 0)
        with self.assertRaises(ValueError):
            transition([d] * 9, 9)

    def test_leave_one_out_ridge_orientation_rank_and_cap(self):
        # Three orthogonal input directions have independent ridge solutions
        # 8 * y x^T / (1 + 8 * ||x||^2). Only the largest needs clipping.
        d = np.zeros((9, 8))
        d[0, 0], d[1, 1] = .25, .875
        d[3, [2, 6]], d[4, 3] = (.25, .5), -.5
        d[6, 4], d[7, 5] = .5, .25
        expected = np.zeros((8, 8))
        expected[1, 0] = .95
        expected[3, [2, 6]] = (-2/7, -4/7)
        for held in range(9):
            homes = [d] * 9
            # This donor would change the leading directions if included.
            homes[held] = np.zeros((80, 8))
            homes[held][::2, 7] = .25
            homes[held][1::2, 4] = 1.
            a = transition(homes, held)
            np.testing.assert_allclose(a, expected, rtol=0, atol=1e-12)
            self.assertEqual(np.linalg.matrix_rank(a), 2)
            self.assertAlmostEqual(np.linalg.norm(a, ord=2), .95)

    def test_impulse_responses_lag_edges_and_seeded_shuffle(self):
        # A scaled quarter turn exposes reversed matrix orientation and
        # preserves a visible tail even at the last allowed lag.
        a = np.zeros((8, 8))
        a[0, 1], a[1, 0] = -.9375, .9375
        d = np.zeros((142, 8))
        d[0, 0], d[70, 1], d[73, 0] = .5, -.375, .25
        d[3, 7] = .75
        seed = 13
        perm = np.random.default_rng(seed).permutation(np.arange(1, 65))
        expected = {k: d.copy() for k in ("direct", "spatial", "state", "shuffle",
                                          "lag63", "lag64", "lag65")}
        for t in (0, 3, 70, 73):
            v = d[t]
            expected["spatial"][t] += a @ v
            for lag in (63, 64, 65):
                expected[f"lag{lag}"][t+lag] += a @ v
            for j, lag in enumerate(perm, 1):
                v = a @ v
                expected["state"][t+j] += v
                expected["shuffle"][t+lag] += v
        actual = designs(d, a, seed)
        self.assertEqual(set(actual), {"constant", *expected})
        np.testing.assert_array_equal(actual["constant"], np.ones((len(d), 1)))
        for name, response in expected.items():
            with self.subTest(name=name):
                self.assertEqual(actual[name].shape, (len(d), 9))
                np.testing.assert_array_equal(actual[name][:, 0], np.ones(len(d)))
                np.testing.assert_allclose(actual[name][:, 1:], response, rtol=0, atol=1e-13)
        self.assertGreater(abs(actual["state"][64, 1]), .001)
        np.testing.assert_array_equal(actual["state"][65, 1:], np.zeros(8))

    def test_suffix_invariance_and_seed_isolation(self):
        rng = np.random.default_rng(5)
        x = rng.uniform(-.25, .25, size=(130, 16, 4))
        a = transition([delta(x[:40])] * 9, 2)
        changed = x.copy()
        changed[80:] *= -1
        original = designs(delta(x), a, 4)
        alternate = designs(delta(changed), a, 4)
        reseeded = designs(delta(x), a, 5)
        short = designs(delta(x[:29]), a, 4)
        for name, design in original.items():
            np.testing.assert_allclose(alternate[name][:80], design[:80], atol=1e-14, rtol=0)
            np.testing.assert_allclose(short[name], design[:29], atol=1e-14, rtol=0)
            if name != "shuffle":
                np.testing.assert_array_equal(reseeded[name], design)
        self.assertFalse(np.array_equal(original["shuffle"], reseeded["shuffle"]))
        self.assertFalse(np.array_equal(original["state"][80:], alternate["state"][80:]))


if __name__ == "__main__":
    unittest.main()
