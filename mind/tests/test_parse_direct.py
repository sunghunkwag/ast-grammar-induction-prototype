"""Synthetic checks for the independent Parse verifier."""
from fractions import Fraction
from itertools import product
from math import prod
import unittest

import numpy as np

from parse import direct as d


def synthetic():
    return np.random.default_rng(547).integers(0, 2, 704, dtype=np.uint8)


class ParseDirect(unittest.TestCase):
    def test_normalization(self):
        prior = d.seed()
        mass, _ = d._trees()
        self.assertEqual(sum(mass), 2**57)
        self.assertEqual(mass, sum(d._compile(prior)[-1], []))
        fitted = d.fit(d.counts(synthetic()[:64]))
        for mode in ("shuffle", "flat", "leaf", "no_copy", "uniform"):
            controls = d.transform(fitted, mode)
            np.testing.assert_array_equal(controls.sum(-1), 256)
            for rule in controls:
                for table in d._compile(rule):
                    self.assertEqual(sum(map(sum, table)), 2**57)
        self.assertFalse(d.transform(fitted, "no_copy")[..., 2:4].any())
        self.assertFalse(d.transform(fitted, "flat")[:, :-1, :, 4:].any())
        self.assertFalse(d.transform(fitted, "leaf")[..., 4:].any())
        np.testing.assert_array_equal(d.transform(d.transform(fitted, "shuffle"), "shuffle"),
                                      fitted)

    def test_posterior_constant_likelihood(self):
        # When the atoms have neutral evidence, the expected number of visits
        # follows directly by passing prior mass from parents to both children.
        prior = d.seed().tolist()
        visits = [[Fraction(0), Fraction(0)] for _ in range(4)]
        visits[-1] = [Fraction(1, 2)] * 2
        expected = np.zeros((4, 2, 16), np.int64)
        for i in reversed(range(4)):
            for t in range(2):
                for a, weight in enumerate(prior[i][t]):
                    uses = visits[i][t] * weight / 256
                    expected[i, t, a] = int(uses * 65536 + Fraction(1, 2))
                    if a >= 4 and weight:
                        left, types = divmod(a, 4)
                        visits[left-1][types // 2] += uses
                        visits[i-left][types % 2] += uses
        got = d.counts(np.zeros(32, np.uint8))[0]
        np.testing.assert_array_equal(got, expected)
        self.assertGreater(got[0].sum(), 65536)  # repeated visits count

    def test_complete_likelihood(self):
        y = synthetic()[:96]
        q = d.terminals(y)
        codes, nums = d.members(y, d.seed()[None], details=True)
        self.assertEqual(nums[0, 0], 2**(249 - 32))
        self.assertEqual(codes.dtype, np.int32)
        self.assertEqual(nums.dtype, object)
        mass, _ = d._trees()
        atoms = np.where(y[:, None], q, 64 - q).reshape(-1, 4, 8, 4).prod(axis=2)
        for i, root in enumerate(atoms.tolist()):
            exact = sum(w * prod(root[j][a] for j, a in enumerate(labels))
                        for w, labels in zip(mass, product(range(4), repeat=4)))
            self.assertEqual(nums[i, 0], exact)

    def test_suffix_isolation(self):
        y = synthetic()[:128]
        altered = y.copy()
        altered[67:] ^= 1
        for calculate in (d.terminals, d.replay, lambda s: d.members(s, d.seed()[None])):
            np.testing.assert_array_equal(calculate(y)[:68], calculate(altered)[:68])
            np.testing.assert_array_equal(calculate(y)[:67], calculate(y[:67]))
        np.testing.assert_array_equal(d.counts(y)[:2], d.counts(altered)[:2])
        self.assertTrue((d.terminals(y)[:32] == 32).all())

    def test_restart(self):
        y = synthetic()
        rule = d.seed()
        q = d.members(y, rule[None])[:, 0]
        for at in (0, 31, 32, 648, 651):
            np.testing.assert_array_equal(d.wake(y, rule, at), q)

    def test_replay_after_closing_root(self):
        y = synthetic()[:96]
        prior = np.zeros((1, 4, 2, 16), np.int64)
        fits = d.fit(np.concatenate((prior, d.counts(y)[:2].cumsum(axis=0))))
        q = d.members(y, fits)
        np.testing.assert_array_equal(d.replay(y), q[np.arange(96), np.arange(96) // 32])


if __name__ == "__main__":
    unittest.main()
