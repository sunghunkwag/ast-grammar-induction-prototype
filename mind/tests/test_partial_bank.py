"""Compare the partial-change judge with a direct search over old changes."""
from fractions import Fraction
from math import floor

import numpy as np
import unittest

from interleave.mix import mixture
from judge import partial
from judge.referee import _LOSS


def price(code, bit):
    return floor(_LOSS[code if bit else 65536-code] * 2**20 + 0.5)


def direct(y, w, tables, mode="normal"):
    """Find matching rows by slicing each prefix rather than looking up counts."""
    changes = []
    ledger = np.zeros((36, 17), dtype=np.int64)
    paths = [[32768]*9 for _ in range(min(w, len(y)))]
    for i in range(w, len(y), w):
        prefix = []
        pending = []
        for j, bit in enumerate(y[i:i+w]):
            anchor = y[i-w+(j+(mode == "displaced"))%w] if mode != "raw" else 0

            def code(rows):
                return int(Fraction(65536 * (2 * sum(row[j] for row in rows) + 1),
                                    2 * len(rows) + 2) + Fraction(1, 2))
            root = code(changes)
            matches = changes
            depth = 0
            for k in range(j, 0, -1):
                if mode == "short" and k > 2 or mode == "exact" and k != j:
                    continue
                sub = [a for a in changes if a[j-k:j] == prefix[j-k:]]
                if sub:
                    matches = sub
                    depth = k
                    break
            longer = code(matches)
            d = sum(depth >= v for v in (2, 4, 8))
            c = sum(len(matches) >= v for v in (2, 8))
            b = sum(abs(root-longer) >= v for v in (4096, 16384))
            cell = 9*d + 3*c + b
            online = min(range(17), key=lambda k: ledger[cell, k]+16384*(k-8)**2)
            actions = [0, online, 8, 16, *tables[:, cell].tolist()]
            options = [int(Fraction((16-k)*root+k*longer, 16)+Fraction(1, 2))
                       for k in range(17)]
            raw = [65536-v if anchor else v for v in options]
            paths.append([raw[k] for k in actions])
            pending.append((cell, [price(q, bit) for q in raw]))
            prefix.append(bit ^ anchor)
        if len(prefix) == w:
            changes.append(prefix)
            for cell, costs in pending:
                ledger[cell] += costs
    return np.asarray(paths), ledger


class PartialBankTests(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(2944)
        self.bits = rng.integers(2, size=133)
        self.tables = rng.integers(17, size=(5, 16, 36), dtype=np.uint8)

    def controls(self, features):
        return partial.control_members(features, self.tables[1:], self.tables[0], 7)

    def test_direct_search_on_all_widths_and_ablations(self):
        f = partial.features(self.bits)
        got = self.controls(f)
        self.assertEqual(got.shape, (133, 13, 16))
        self.assertEqual(got.dtype, np.int32)
        train = partial.counts(self.bits)
        for i, w in enumerate(range(2, 18)):
            with self.subTest(width=w):
                y = self.bits.tolist()
                paths, ledger = direct(y, w, self.tables[:, i])
                np.testing.assert_array_equal(paths, got[:, [0,1,3,12,2,4,6,7,8], i])
                np.testing.assert_array_equal(ledger, train[i])
                for idx, mode in enumerate(("displaced", "short", "exact", "raw")):
                    other, _ = direct(y, w, self.tables[:, i], mode)
                    np.testing.assert_array_equal(other[:, 5], got[:, (5,9,10,11)[idx], i])

    def test_mixture_matches_components_and_foreign_paths(self):
        f = partial.features(self.bits)
        plain = self.controls(f)
        q = partial.controls(f, self.tables[1:], self.tables[0], 1, cache=partial.fixed(f))
        self.assertEqual(q.dtype, np.int32)
        np.testing.assert_array_equal(q, np.column_stack(
            [mixture(self.bits, plain[:, i]) for i in range(13)]))
        np.testing.assert_array_equal(partial.members(f, self.tables),
                                      plain[:, [2, 4, 6, 7, 8]])
        np.testing.assert_array_equal(q, partial.controls(f, self.tables[1:], self.tables[0], 16))

    def test_no_future_information_reset_and_partial_tail(self):
        original = self.controls(partial.features(self.bits))
        for i in (0, 3, 20, 98, 132):
            changed = self.bits.copy()
            changed[i:] ^= 1
            v = self.controls(partial.features(changed))
            np.testing.assert_array_equal(v[:i+1], original[:i+1])
            short = self.controls(partial.features(self.bits[:i+1]))
            np.testing.assert_array_equal(short, original[:i+1])
        np.testing.assert_array_equal(original, self.controls(partial.features(self.bits)))
        prices = partial.counts(self.bits)
        for i, w in enumerate(range(2, 18)):
            n = len(self.bits)//w*w
            np.testing.assert_array_equal(prices[i], partial.counts(self.bits[:n])[i])
            self.assertTrue((original[:2*w, :, i] == 32768).all())

    def test_round_before_decoding_and_cell_thresholds(self):
        # A one-half tie rounds up in change coordinates, then flips.
        ctx = np.array([[1, 31000, 31001, 0], [0, 31000, 30999, 0]], dtype=np.int32)
        np.testing.assert_array_equal(partial._wire(ctx, 8).ravel(), [34535, 31000])
        self.assertEqual(partial._entry(1, 20480, 2, (1, 0))[3], 10)
        self.assertEqual(partial._entry(1, 16384, 8, (8, 4))[3], 35)
        self.assertEqual(partial._entry(0, 32768, 4, (2, 1))[3], 21)

    def test_longest_suffix_and_full_depth(self):
        # Two equal changes witness depth 16 before the final bit.
        bits = [1]*17+[0]*17+[1]*17
        normal, short, exact = partial._contexts(bits, 17, alternatives=True)
        self.assertEqual(normal[-1, 3]//9, 3)
        self.assertEqual(short[-1, 3]//9, 1)
        np.testing.assert_array_equal(exact[-1], normal[-1])

    def test_price_pooling_penalty_and_tie_breaking(self):
        data = np.zeros((16, 36, 17), dtype=np.int64)
        self.assertTrue((partial.normalize(data) == 8).all())
        data[2, 0, 8] = 16384
        self.assertEqual(partial.normalize(data)[2, 0], 7)
        self.assertEqual(partial.normalize(data, volume=2)[2, 0], 8)
        data = np.random.default_rng(785).integers(10**6, size=data.shape)
        original = data.copy()
        for projection, stride, count in (("depth", 9, 4), ("count", 3, 3),
                                          ("disagreement", 1, 3)):
            actions = partial.normalize(data, volume=3, omit=projection)
            self.assertEqual(actions.dtype, np.uint8)
            for cell in range(36):
                first = cell - stride*((cell//stride)%count)
                pooled = data[:, first:first+stride*count:stride].sum(axis=1)
                want = (pooled + 3*16384*(np.arange(17)-8)**2).argmin(axis=1)
                np.testing.assert_array_equal(want, actions[:, cell])
        np.testing.assert_array_equal(data, original)

    def test_bad_inputs(self):
        for invalid in ([], [2], [-1], [[0]], [0]*1601, [np.nan], [0.5]):
            with self.assertRaises(ValueError):
                partial.features(invalid)
            with self.assertRaises(ValueError):
                partial.counts(invalid)
        f = partial.features([1])
        for law in (self.tables[0], self.tables.astype(np.int64), self.tables[:0],
                    self.tables+17):
            with self.assertRaises(ValueError):
                partial.members(f, law)
        data = np.zeros((16, 36, 17), dtype=np.int64)
        for invalid in (data[0], data.astype(float), data-1, data+2**57):
            with self.assertRaises(ValueError):
                partial.normalize(invalid)
        with self.assertRaises(ValueError):
            partial.normalize(data, volume=0)
        with self.assertRaises(ValueError):
            partial.normalize(data, omit="unknown")
