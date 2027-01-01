"""Synthetic checks for the cumulative foreign ridge diagnostic."""
import unittest

import numpy as np

from innovation import filters
from innovation.growing import _fit, _moment, _pool, _rounded, growing


def _stacked(data):
    """Explicit signed rows, target first, resetting lags in every segment."""
    packed = np.frombuffer(data, dtype=np.uint8).reshape(-1, 128)
    bits = 2.0 * np.unpackbits(packed, axis=1, bitorder="big") - 1.0
    rows = np.empty((len(bits) * 960, 65), dtype=np.float64)
    for lag in range(65):
        rows[:, lag] = bits[:, 64-lag:1024-lag].ravel()
    return (rows.T @ rows).astype(np.int64)


class Growing(unittest.TestCase):
    def test_eight_segments_agree_with_original(self):
        rng = np.random.default_rng(97)
        for stream in (rng.bytes(1024), b"\xaa" * 1024, bytes(1024)):
            moment = sum(_moment(stream[i:i+128]) for i in range(0, 1024, 128))
            np.testing.assert_array_equal(moment, _stacked(stream))
            np.testing.assert_array_equal(_fit(moment), filters._fit(stream))

    def test_foreign_pool_matches_direct_stacked_fit(self):
        rng = np.random.default_rng(17)
        data = [rng.bytes(1100) for _ in range(9)]
        pooled = _pool(data)
        weights = growing(data)
        self.assertEqual(weights.shape, (9, 4, 3, 64))
        self.assertEqual(weights.dtype, np.int64)
        for g, w in enumerate((8, 0, 6, 3), start=1):
            foreign = b"".join(d[:256*g] for i, d in enumerate(data) if i != w)
            direct = _stacked(foreign)
            np.testing.assert_array_equal(pooled[w, g-1], direct)
            np.testing.assert_array_equal(weights[w, g-1], _fit(direct))

    def test_rounding_and_missing_inputs(self):
        self.assertEqual([_rounded(i, 8192) for i in (-5, -3, -1, 1, 3, 5)],
                         [-2, -2, 0, 0, 2, 2])
        for data in ([bytes(1024)] * 8, [bytes(1023)] * 9):
            with self.assertRaises(ValueError):
                growing(data)
