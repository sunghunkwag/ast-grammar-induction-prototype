"""Synthetic checks for the external interaction screen and its fit bounds."""
import itertools
import math
import unittest

import numpy as np

from interaction.fit import features, fit, loss_grad, lower_bound


class DesignTests(unittest.TestCase):
    def test_all_directed_columns_in_row_order(self):
        p = np.arange(1, 49, dtype=float).reshape(3, 16) / 64
        x = np.arange(192, dtype=float).reshape(3, 16, 4) / 512
        x[:, :, 1::2] *= -1
        expected = []
        for votes, voices in zip(p, x):
            e = [2 * vote - 1 for vote in votes]
            h = [sum(v * v for v in voice) for voice in voices]
            expected.append([1, *e, *h, *(a * b for a, b in zip(e, h)),
                             *(a * b for i, a in enumerate(e)
                               for j, b in enumerate(h) if i != j)])
        expected = np.array(expected)
        self.assertEqual(expected.shape, (3, 289))
        np.testing.assert_array_equal(features(p, x, "additive"), expected[:, :49])
        np.testing.assert_array_equal(features(p, x, "pair"), expected)

    def test_lag_begins_at_64_and_resets_for_each_recipient(self):
        t = np.arange(130)
        p = np.full((len(t), 16), .5)
        p[:, 0] = .125 + t / 512
        x = np.zeros((len(t), 16, 4))
        x[:, 1, 2] = (t + 1) / 256
        current = features(p, x, "pair")
        delayed = features(p, x, "delayed")
        self.assertEqual(delayed.shape, (130, 289))
        np.testing.assert_array_equal(delayed[:, :49], current[:, :49])
        expected = np.zeros((130, 240))
        expected[64:, 0] = (2 * p[64:, 0] - 1) * x[:-64, 1, 2]**2
        np.testing.assert_array_equal(delayed[:, 49:], expected)
        separate = features(p[64:], x[64:], "delayed")
        np.testing.assert_array_equal(separate[:64, 49:], np.zeros((64, 240)))
        self.assertEqual(separate[64, 49], (2 * p[128, 0] - 1) * x[64, 1, 2]**2)


class FitTests(unittest.TestCase):
    def test_penalized_gradient_and_bit_units(self):
        design = np.array([[1., -.5, .25], [1., .125, -.5], [1., .5, .75], [1., -1., 0.]])
        offset = np.array([1.1, -.7, 0., .4])
        y = np.array([1., 0., 0., 1.])
        w = np.array([.1, -.6, .3])
        for penalty in (0., 1.):
            def objective(v):
                logits = design @ v + offset
                bits = sum(math.log2(1 + math.exp((1 - 2 * b) * z))
                           for b, z in zip(y, logits))
                return bits + .5 * penalty * (v @ v)

            value, grad = loss_grad(w, design, offset, y, penalty)
            self.assertAlmostEqual(value, objective(w), places=11)
            eps = 1e-5
            numerical = [(objective(w + eps * d) - objective(w - eps * d)) / (2 * eps)
                         for d in np.eye(len(w))]
            np.testing.assert_allclose(grad, numerical, rtol=1e-7, atol=1e-9)

    def test_supporting_plane_minimized_over_the_box(self):
        w = np.array([-1., 2., 3.])
        grad = np.array([1.5, -2., .25])
        corners = itertools.product((-4., 4.), repeat=3)
        margin = min(grad @ (np.array(corner) - w) for corner in corners)
        self.assertAlmostEqual(lower_bound(24., grad, w), 24. + margin)
        self.assertEqual(lower_bound(1., grad, w), 0.)

    def test_fit_brackets_interior_and_boundary_optima(self):
        # One group has success rate 3/4. The all-positive group saturates at 4.
        design = np.repeat(np.eye(2), [4, 5], axis=0)
        offset = np.repeat([.25, -.5], [4, 5])
        y = np.array([0., 1., 1., 1., 1., 1., 1., 1., 1.])
        optimum = 2 - 3 * math.log2(.75) + 5 * math.log2(1 + math.exp(-3.5))
        result = fit(design, offset, y, initial=np.array([-.5, 1.]))
        self.assertLessEqual(result["lower"], optimum + 1e-10)
        self.assertGreaterEqual(result["value"], optimum - 1e-10)
        self.assertLess(result["value"] - result["lower"], 1e-5)
        np.testing.assert_allclose(result["w"], [math.log(3) - .25, 4.], atol=1e-5)

    def test_only_cross_neuron_product_explains_balanced_labels(self):
        # Every additive column is orthogonal to the centered labels.
        # The directed product e_0 h_1 has a maximum coefficient of 4. After
        # centering h_1 via e_0, all four signed margins equal 4 * .75 * .5625 / 2.
        sign = np.array([-1., 1., -1., 1.])
        p = np.full((4, 16), .5)
        p[:, 0] += .375 * sign
        x = np.zeros((4, 16, 4))
        x[:, 0, 0] = .5 * sign
        x[2:, 1, 1] = .75
        y = np.array([1., 0., 0., 1.])
        for kind in ("additive", "delayed", "pair"):
            result = fit(features(p, x, kind), np.zeros(4), y)
            expected = 4.
            if kind == "pair":
                expected = 4 * math.log2(1 + math.exp(-4 * .75 * .5625 / 2))
                self.assertAlmostEqual(result["w"][49], 4., places=6)
            self.assertLessEqual(result["lower"], expected + 1e-9)
            self.assertAlmostEqual(result["value"], expected, places=7)


if __name__ == "__main__":
    unittest.main()
