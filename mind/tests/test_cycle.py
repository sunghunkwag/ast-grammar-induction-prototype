"""Synthetic, chronological reference checks for the cycle address screen."""
import math
import unittest

import numpy as np

from judge.cycle import codes, paths, price


def online(keys, bits):
    """Use independent per-cell counters and exact integer rounding."""
    history = {}
    predictions = []
    for key, bit in zip(keys, bits, strict=True):
        visits, ones = history.get(key, (0, 0))
        q, remainder = divmod((2 * ones + 1) * 32768, visits + 1)
        if 2 * remainder >= visits + 1:
            q += 1
        predictions.append(min(65535, max(1, q)))
        history[key] = visits + 1, ones + int(bit)
    return predictions


def reference(bits, seed):
    """Build keys as Python tuples. Missing past observations are zero."""
    n = len(bits)
    yield "global", online([None] * n, bits)
    for p in range(1, 129):
        past = [bits[t-p] if t >= p else 0 for t in range(n)]
        yield f"past{p}", online(past, bits)
    for kind in ("phase", "cross", "random", "mixed"):
        for p in range(2, 129):
            rng = np.random.default_rng(seed * 1000 + p)
            keys = []
            for start in range(0, n, p):
                order = rng.permutation(p) if kind in ("random", "mixed") else range(p)
                for t, phase in zip(range(start, min(n, start+p)), order):
                    if kind in ("cross", "mixed"):
                        keys.append((phase, bits[t-p] if t >= p else 0))
                    else:
                        keys.append(phase)
            yield f"{kind}{p}", online(keys, bits)


class CycleTests(unittest.TestCase):
    def test_exclusive_counts_on_interleaved_sparse_keys(self):
        keys = np.array([7, 21, 7, 21, 7, 1000, 7, 21], dtype=np.int64)
        bits = np.array([1, 0, 1, 1, 0, 1, 0, 1], dtype=np.int64)
        expected = [32768, 32768, 49152, 16384, 54613, 32768, 40960, 32768]
        np.testing.assert_array_equal(codes(keys, bits), expected)
        np.testing.assert_array_equal(codes(keys[2:], bits[2:]), online(keys[2:], bits[2:]))

    def test_halfway_rounding_and_wire_limits(self):
        # At 65,535 previous visits the unrounded code is exactly ones + 1/2.
        keys = np.zeros(65537, dtype=np.int64)
        bits = np.zeros_like(keys)
        self.assertEqual(codes(keys, bits)[-1], 1)
        self.assertEqual(codes(keys, 1-bits)[-2], 65535)
        bits[:6] = 1
        np.testing.assert_array_equal(codes(keys, bits)[-2:], [7, 6])

    def test_all_ordered_partitions_match_online_counts(self):
        # A partial final block exercises both padding and RNG consumption.
        bits = np.random.default_rng(291).integers(2, size=521, dtype=np.int64)
        original = bits.copy()
        expected = reference(bits.tolist(), 13)
        labels = []
        for (name, q), (label, target) in zip(paths(bits, 13), expected, strict=True):
            self.assertEqual(name, label)
            labels.append(name)
            self.assertEqual(q.shape, bits.shape)
            self.assertTrue(np.issubdtype(q.dtype, np.integer))
            np.testing.assert_array_equal(q, target, err_msg=name)
        self.assertEqual(len(labels), 637)
        self.assertEqual(len(set(labels)), 637)
        np.testing.assert_array_equal(bits, original)

    def test_suffix_invariance_through_first_changed_bit(self):
        bits = np.random.default_rng(71).integers(2, size=318, dtype=np.int64)
        split = 153
        altered = bits.copy()
        altered[split:] ^= 1
        short = bits[:split+1]
        baseline = dict(paths(bits, 5))
        for name, q in paths(altered, 5):
            np.testing.assert_array_equal(q[:split+1], baseline[name][:split+1], err_msg=name)
            if name == "global":
                self.assertNotEqual(q[split+1], baseline[name][split+1])
        for name, q in paths(short, 5):
            np.testing.assert_array_equal(q, baseline[name][:len(short)], err_msg=name)
        for name, q in paths(bits, 6):
            if not name.startswith(("random", "mixed")):
                np.testing.assert_array_equal(q, baseline[name], err_msg=name)
            elif name in ("random7", "mixed7"):
                self.assertFalse(np.array_equal(q, baseline[name]))

    def test_prices_and_unique_counts_include_native_duplicates(self):
        bits = np.array([1, 0, 1, 1, 0, 0, 1, 0, 1, 0, 1], dtype=np.int64)
        expected = [q for _, q in reference(bits.tolist(), 3)]
        native = [expected[0], expected[0], [1] * len(bits)]
        costs, count = price(bits, 3, native)
        unique = {tuple(q) for q in expected + native}
        self.assertEqual(count, len(unique))
        losses = [math.fsum(-math.log2((v if bit else 65536-v) / 65536)
                            for bit, v in zip(bits, q)) for q in expected]
        np.testing.assert_allclose(costs, losses, atol=1e-12, rtol=0)


if __name__ == "__main__":
    unittest.main()
