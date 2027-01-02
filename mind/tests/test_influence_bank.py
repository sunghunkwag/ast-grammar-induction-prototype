"""Synthetic checks for the home-only signed error matrix."""
from math import exp, log, sqrt
import unittest
from unittest.mock import patch

import numpy as np

from judge.influence import components, controls, features, fit, fixed, moments, paths, variants


class InfluenceBank(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(572)
        cls.y = rng.integers(2, size=287)
        cls.f = features(cls.y)
        cls.foreign = fit(*moments(features(rng.integers(2, size=403))), 403)
        cls.local = fit(*moments(features(rng.integers(2, size=403))), 403)

    def test_history_and_trace(self):
        f = self.f
        self.assertEqual(f["trace"].dtype, np.int64)
        self.assertTrue(np.all(np.linalg.norm(f["D"], axis=1) <= 1))
        trace = [0]*16
        single = [0]*16
        for t, bit in enumerate(self.y):
            def signed(k):
                return int(2*self.y[t-k]-1) if t >= k else 0
            lags = (1, 2, 3, 4, 8, 16, 32, 64)
            u = [signed(k) for k in lags] + [signed(k)*signed(k+1) for k in lags]
            self.assertEqual(f["u"][t].tolist(), u)
            self.assertEqual(f["trace"][t].tolist(), trace)
            for key, history in (("D", trace), ("short", single)):
                self.assertEqual(f[key][t].tolist(), [a*b / 4194304 for a in u for b in history])
            single = [(65536*int(bit) - int(f["base"][t]))*a for a in u]
            trace = [min(262144, max(-262144, round(31*x/32) + v))
                     for x, v in zip(trace, single, strict=True)]

    def test_gradient_and_curvature(self):
        f = self.f
        g, h = moments(f)
        y, design = f["y"], f["D"]
        offset = np.log(f["base"]) - np.log(65536-f["base"])

        def loss(w):
            z = offset + design @ w
            return np.logaddexp(0, (1-2*y)*z).sum()

        # Central differences on dense directions check mixed partials too.
        rng = np.random.default_rng(973)
        eps = 0.001
        origin = loss(np.zeros(256))
        for _ in range(8):
            v = rng.normal(size=256)
            high, low = loss(eps*v), loss(-eps*v)
            self.assertAlmostEqual((high-low)/(2*eps), -v @ g, delta=2e-6)
            self.assertAlmostEqual((high-2*origin+low)/eps**2, v @ h @ v, delta=2e-6)
        self.assertTrue(np.allclose(h, h.T))

    def test_normal_equations_encoding_and_radius(self):
        h = np.zeros((256, 256))
        g = np.zeros(256)
        g[:2] = [1.75/4096, -1.75/4096]
        small = fit(g, h, 4096)
        self.assertEqual(small.nbytes, 512)
        self.assertEqual(small.dtype, np.int16)
        self.assertEqual(small.ravel().tolist(), [1, -1] + [0]*254)
        g[:2] = [9, -12]
        large = fit(g, h, 4096)
        self.assertEqual(large.ravel().tolist(), [14745, -19660] + [0]*254)
        self.assertLessEqual(np.linalg.norm(large/4096), 6)
        self.assertFalse(h.any())
        with patch("numpy.linalg.solve", return_value=np.zeros(256)):
            with self.assertRaises(ArithmeticError):
                fit(g, h, 4096)

    def test_columns_and_interventions(self):
        f, w, local = self.f, self.foreign, self.local
        original = w.copy()
        cache = fixed(f)
        table = controls(f, w, local, 7, cache=cache)
        self.assertEqual(table.shape, (len(self.y), 12))
        self.assertEqual(table.dtype, np.int32)
        np.testing.assert_array_equal(table, controls(f, w, local, 7))
        np.testing.assert_array_equal(cache, table[:, [0, 1, 3]])
        np.testing.assert_array_equal(table[:, 0], table[:, 10])
        np.testing.assert_array_equal(table[:, 2:3], paths(f, local[None]))
        ablated = variants(w, 7)
        self.assertEqual(ablated.dtype, np.int16)
        perm = np.random.default_rng(7).permutation(16)
        np.testing.assert_array_equal(ablated[0], w)
        np.testing.assert_array_equal(ablated[1], w[perm][:, perm])
        np.testing.assert_array_equal(ablated[2], np.where(np.eye(16), w, 0))
        np.testing.assert_array_equal(ablated[3], w.clip(min=0))
        np.testing.assert_array_equal(ablated[4], w.T)
        np.testing.assert_array_equal(ablated[5], np.where(np.eye(16), 0, w))
        np.testing.assert_array_equal(table[:, 4:10], paths(f, ablated))
        np.testing.assert_array_equal(table[:, 11:], paths(dict(f, D=f["short"]), w[None]))
        np.testing.assert_array_equal(w, original)
        self.assertTrue(np.any(table[:, 11] != table[:, 4]))

    def test_online_and_retrieval(self):
        f = self.f
        u = f["u"]
        table = fixed(f)
        w = np.zeros(256)
        for t, bit in enumerate(self.y):
            p = f["base"][t] / 65536
            z = log(p/(1-p)) + np.sum(w*f["D"][t])
            q = 1 / (1+exp(-z))
            self.assertEqual(table[t, 1], min(65535, max(1, int(q*65536+0.5))))
            w += (bit-q)*f["D"][t] / (2*sqrt(1+t/256))
            w /= max(1., np.linalg.norm(w)/6)
            distances = [(np.sum((u[i]-u[t])**2), i) for i in range(max(0, t-64), t)]
            tied = [self.y[i] for d, i in distances if d == min(distances)[0]]
            retrieved = (sum(tied)+p) / (len(tied)+1)
            self.assertEqual(table[t, 2], int(retrieved*65536+0.5))

    def test_no_suffix_leak_and_reset(self):
        reference = controls(self.f, self.foreign, self.local, 9)
        for cut in (0, 1, 2, 33, 65, 201):
            changed = self.y.copy()
            changed[cut:] ^= 1
            alternate = features(changed)
            for key in ("u", "trace", "D", "short", "base"):
                np.testing.assert_array_equal(alternate[key][:cut+1], self.f[key][:cut+1])
            actual = controls(alternate, self.foreign, self.local, 9)
            np.testing.assert_array_equal(actual[:cut+1], reference[:cut+1])
        restarted = controls(features([1]), self.foreign, self.local, 9)
        np.testing.assert_array_equal(restarted, np.full((1, 12), 32768))

    def test_input_limits_and_clipping(self):
        for bad in ([], [0, -1], [0, 2], [np.nan], [0]*1601, [[1]]):
            with self.assertRaises(ValueError):
                features(bad)
        for bit, bound in ((1, 64512), (0, 1024)):
            y = np.full(1600, bit)
            self.assertEqual(components(y).shape, (1600, 129))
            self.assertEqual(features(y)["base"][-1], bound)


if __name__ == "__main__":
    unittest.main()
