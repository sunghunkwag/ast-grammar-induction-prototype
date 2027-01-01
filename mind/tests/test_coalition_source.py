"""Synthetic verification of donor reconstruction and native rounding."""
from io import StringIO
from struct import pack, unpack
import unittest
from unittest.mock import patch

import numpy as np

from coalition import source


def _f32(x):
    return unpack("<f", pack("<f", x))[0]


def _reference(visit):
    # Count aligned ones in a single big integer, independently of array windows.
    word = int.from_bytes(visit, "big")
    n = 8 * len(visit) - 64
    mask = (1 << n) - 1
    y = word & mask
    sy = y.bit_count()
    scores = []
    for lag in range(1, 65):
        x = (word >> lag) & mask
        sx = x.bit_count()
        cov = n * (x & y).bit_count() - sx * sy
        den = sx * (n - sx) * sy * (n - sy)
        scores.append(cov**2 / den if den else 0.0)
    peak = max(scores) or 1.0
    return [_f32(s / peak) for s in scores]


def _recover(data, records):
    with patch.object(source, "STATES") as path:
        path.open.return_value = StringIO("seed,generation,pool\n" + "\n".join(records))
        return source.recover(data)


class CoalitionSource(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(4825)
        cls.data = [bytes(1024), b"\xaa" * 1024] + [rng.bytes(1024) for _ in range(7)]
        cls.records = []
        rows = [[0.0] * 64 for _ in cls.data]
        for g in range(1, 5):
            for w, stream in enumerate(cls.data):
                codes = _reference(stream[256*(g-1):256*g])
                rows[w] = [_f32(a + _f32(_f32(c - a) / g)) for a, c in zip(rows[w], codes)]
            prior = pack("<64f", *(sum(column) / 9 for column in zip(*rows)))
            cls.records.extend(f"{seed},{g},{prior.hex()}" for seed in range(1, 17))
        cls.expected = np.array(rows, dtype=np.float32)

    def test_running_means_and_visit_boundaries(self):
        actual = _recover(self.data, self.records)
        self.assertEqual(actual.dtype, np.float32)
        self.assertEqual(actual.shape, (9, 64))
        np.testing.assert_array_equal(actual, self.expected)
        np.testing.assert_array_equal(actual[0], np.zeros(64))
        np.testing.assert_array_equal(actual[1], np.ones(64))
        suffix = [d + b"unused bytes" for d in self.data]
        np.testing.assert_array_equal(_recover(suffix, self.records[::-1]), actual)

    def test_mean_rounds_once(self):
        # Both small rows would be lost if added to 1 in binary32.
        rows = np.broadcast_to(np.array([1, 2**-24, 2**-24], dtype=np.float32)[:, None], (3, 64))
        actual = source.mean(rows)
        self.assertEqual(actual.dtype, np.float32)
        expected = _f32((1 + 2**-23) / 3)
        self.assertNotEqual(expected, _f32(1 / 3))
        np.testing.assert_array_equal(actual, np.full(64, expected))
        np.testing.assert_array_equal(source.mean(rows[1:2]), rows[1])
        with self.assertRaises(ValueError):
            source.mean(np.empty((0, 64)))

    def test_mismatch_in_any_generation(self):
        for i in (0, 20, 47, 63):
            records = self.records.copy()
            record = records[i]
            records[i] = record[:-1] + format(int(record[-1], 16) ^ 1, "x")
            with self.subTest(i=i), self.assertRaises(ValueError):
                _recover(self.data, records)

    def test_incomplete_or_duplicate_priors(self):
        for records in (self.records[:-1], self.records + self.records[:1]):
            with self.assertRaises(ValueError):
                _recover(self.data, records)

    def test_incomplete_streams(self):
        for streams in (self.data[:-1], self.data[:-1] + [bytes(1023)]):
            with self.assertRaises(ValueError):
                _recover(streams, self.records)
