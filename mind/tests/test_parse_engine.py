"""Exhaustive small grammars, prefix causality and exact wire code checks."""
from itertools import product
from math import prod
import unittest

import numpy as np

from judge import parse as g


def trees(grammar, i, n, t):
    """List complete derivations with no packing or dynamic programming."""
    for k in range(4):
        yield grammar[n-1][t][k], [k]*n, [(n-1, t, k)]
    for j in range(1, n):
        for a, b in product(range(2), repeat=2):
            k = 4*j + 2*a + b
            for u, left, l in trees(grammar, i, j, a):
                for v, right, r in trees(grammar, i+j, n-j, b):
                    yield grammar[n-1][t][k]*u*v, left+right, [(n-1, t, k)]+l+r


def spans(observed):
    return {(i, n): [prod(q[k] for q in observed[i:i+n]) for k in range(4)]
            for i in range(len(observed)) for n in range(len(observed)+1-i)}


class ParseEngine(unittest.TestCase):
    def test_all_small_derivations(self):
        grammar = g.seed().tolist()
        for n in (1, 2, 3):
            # One synthetic disclosure per atom suffices to sum the entire
            # outcome space. Include repeated uses of a rule in the same tree.
            table = [[1, 51, 33, 63], [19, 25, 53, 3], [37, 2, 42, 19]][:n]
            total = 0
            for bits in product((0, 1), repeat=n):
                obs = [[p if b else 64-p for p in q] for b, q in zip(bits, table)]
                uses = np.zeros((4, 2, 16), object)
                den = 0
                for t in range(2):
                    for w, terminals, rules in trees(grammar, 0, n, t):
                        mass = w*256**(2*n-1-len(rules))
                        mass *= prod(q[k] for q, k in zip(obs, terminals))
                        den += mass
                        for rule in rules:
                            uses[rule] += mass
                total += den
                chart, _ = g._chart(spans(obs), grammar, size=n)
                self.assertEqual(sum(chart[0, n]), den)
                expected = (2*uses*65536+den)//(2*den)
                np.testing.assert_array_equal(g._posterior(spans(obs), grammar, n), expected)
            self.assertEqual(total, 2*256**(2*n-1)*64**n)

    def test_prefix_ratios(self):
        # Recompute two complete scalar charts at each tick, replacing every
        # undisclosed emission with one. This bypasses the packed prefix code.
        y = np.random.default_rng(5).integers(2, size=128)
        grammar = g.fit(g.counts(y[:64]).sum(axis=0, keepdims=True))
        q, likelihood = g.members(y, grammar, details=True)
        observed = [[1]*4 for _ in range(4)]
        den = 2*256**7
        for i, (bit, p) in enumerate(zip(y[-32:], g.terminals(y)[-32:].tolist())):
            j = i//8
            prev = observed[j]
            masses = []
            for b in (0, 1):
                observed[j] = [u*(v if b else 64-v) for u, v in zip(prev, p)]
                chart, _ = g._chart(spans(observed), grammar[0].tolist())
                masses.append(sum(chart[0, 4]))
                if b == bit:
                    actual = observed[j]
            observed[j] = actual
            self.assertEqual(sum(masses), den*64)
            self.assertEqual(q[96+i, 0], (masses[1]*1024 + den//2)//den)
            den = masses[bit]
        self.assertEqual(likelihood[-1, 0], den)
        self.assertEqual(likelihood[0, 0], 1 << 217)

    def test_frozen_terminals_and_matching(self):
        y = np.random.default_rng(10).integers(2, size=384)
        table = g.terminals(y)
        self.assertTrue((table[:32] == 32).all())
        self.assertTrue((table[:64, 3] == 32).all())
        np.testing.assert_array_equal(table[32:, 2], 8 + 48*y[:-32])
        for r in range(64, len(y), 32):
            refs = range(max(16, r-256), r-31)
            best = min(refs, key=lambda i: ((y[i-16:i] != y[r-16:r]).sum(), -i))
            np.testing.assert_array_equal(table[r:r+32, 3], 8+48*y[best:best+32])
        self.assertTrue((g.terminals([0]*64)[32:, :2] == 1).all())

    def test_restart_and_replay(self):
        y = np.random.default_rng(57).integers(2, size=224)
        maps = g.seed()[None]
        q = g.members(y, maps)
        prior = g.replay(y)
        for t in (1, 32, 67, 153, 223):
            changed = y.copy()
            changed[t-1:] ^= 1
            np.testing.assert_array_equal(g.members(changed, maps)[:t], q[:t])
            np.testing.assert_array_equal(g.replay(changed)[:t], prior[:t])
            np.testing.assert_array_equal(g.members(y[:t], maps), q[:t])
            np.testing.assert_array_equal(g.replay(y[:t]), prior[:t])
            np.testing.assert_array_equal(g.counts(y[:t]), g.counts(y)[:t//32])
        for i in range(0, len(y), 32):
            grammar = g.fit(g.counts(y)[:i//32].sum(axis=0, keepdims=True))
            np.testing.assert_array_equal(prior[i:i+32], g.members(y, grammar)[i:i+32, 0])

    def test_controls(self):
        a = g.seed()[None]
        np.testing.assert_array_equal(a[0, 0, 0, :4], [96, 96, 32, 32])
        np.testing.assert_array_equal(a[0, 0, 1, :4], [33, 33, 95, 95])
        for mode in ("shuffle", "flat", "leaf", "no_copy", "uniform"):
            out = g.transform(a, mode)
            self.assertTrue((out.sum(axis=-1) == 256).all())
            self.assertTrue((out[a == 0] == 0).all())
        np.testing.assert_array_equal(g.transform(g.transform(a, "shuffle"), "shuffle"), a)
        np.testing.assert_array_equal(g.transform(a, "flat")[0, 3], a[0, 3])
        self.assertFalse(g.transform(a, "flat")[:, :3, :, 4:].any())
        self.assertFalse(g.transform(a, "leaf")[..., 4:].any())
        self.assertFalse(g.transform(a, "no_copy")[..., 2:4].any())
        self.assertTrue((g.transform(a, "uniform")[0, 2, 0, :4] == 22).all())
        with self.assertRaises(ValueError):
            g.members([0, 1], a*0)
        with self.assertRaises(ValueError):
            g.counts([0, 2])


if __name__ == "__main__":
    unittest.main()
