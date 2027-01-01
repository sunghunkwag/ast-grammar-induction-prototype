"""Synthetic chronological checks for all stages of delayed credit."""
from fractions import Fraction
from math import prod
import unittest

import numpy as np

from judge import consolidation as c, regimes


def stream(changes):
    words = np.array([[0] * len(changes[0]), *changes], dtype=np.int64)
    return np.bitwise_xor.accumulate(words, axis=0).ravel()


def exact(rows, new):
    return prod(Fraction(2 * sum(row[j] == bit for row in rows) + 1, 2 * len(rows) + 2)
                for j, bit in enumerate(new))


def reference(y, s, masks):
    """Literal append/discard replay, rebuilding every rate from accepted groups."""
    bits = y.tolist()
    out = np.full((len(y), len(masks) + 1), 32768, np.int32)
    history = {0: []}
    committed = [{0: []} for m in masks]
    last = {0: 0}
    winners, cells = [], []
    for g, start in enumerate(range(s, len(y), s), 1):
        ids = sorted(history, key=last.get, reverse=True)
        end = min(start + s, len(bits))
        read = [history]
        for ledger in committed:
            counts = ledger.copy()
            active = ids[0]
            counts[active] = counts[active] + history[active][-1:]
            read.append(counts)
        weights = [[4.] + [2.] * (len(ids) - 1) + [1.] for _ in read]
        events = []
        for t in range(start, end):
            before = bits[t - s]
            change = before ^ bits[t]
            events.append(change)
            for k, (ledger, mass) in enumerate(zip(read, weights, strict=True)):
                rates = []
                for slot in ids:
                    log = ledger[slot]
                    rates.append((sum(row[t % s] for row in log) + .5) / (len(log) + 1))
                rates.append(.5)
                weighted = total = 0.
                for w, q in zip(mass, rates, strict=True):
                    weighted += w * q
                    total += w
                raw = weighted / total
                if before:
                    raw = 1. - raw
                out[t, k] = max(1, min(65535, int(raw * 65536 + .5)))
                for i, q in enumerate(rates):
                    mass[i] *= q if change else 1. - q
        if len(events) != s:
            break
        win = weights[0].index(max(weights[0]))
        if win == len(ids):
            slot = g
            if len(ids) == 3:
                for store in [history, last, *committed]:
                    del store[ids[-1]]
            for store in [history, *committed]:
                store[slot] = []
            winners.append(3)
        else:
            slot = ids[win]
            winners.append(win)
        rows = history[slot]
        cell = 8
        if rows:
            credit = exact(rows, events) > exact(rows[:-1], events)
            cell = 4 * credit + 2 * (slot != ids[0]) + (len(rows) >= 4)
            for rule, ledger in zip(masks, committed, strict=True):
                if rule & (1 << cell):
                    ledger[slot].append(rows[-1])
        rows.append(events)
        last[slot] = g
        cells.append(cell)
    return out, cells, winners


class DelayedCredit(unittest.TestCase):
    def compare(self, y, s, masks):
        d = c.width(y, s)
        q, cells, winners = reference(y, s, masks)
        np.testing.assert_array_equal(d["codes"][:, masks], q[:, 1:])
        np.testing.assert_array_equal(d["immediate"], q[:, 0])
        np.testing.assert_array_equal(d["cells"], cells)
        np.testing.assert_array_equal(d["winners"], winners)
        return d

    def test_independent_history_with_evictions(self):
        y = np.random.default_rng(5563).integers(2, size=491)
        masks = (0, 1, 2, 17, 40, 95, 127, 166, 240, 255)
        observed = set()
        evictions = 0
        for s in (2, 3, 5, 8, 11, 17, 32, 33):
            d = self.compare(y, s, masks)
            observed.update(d["cells"])
            evictions += d["stats"][5]
        self.assertGreater(evictions, 0)
        self.assertEqual(observed, set(range(9)))

    def test_credit_requires_a_later_group(self):
        z, o = [0] * 8, [1] * 8
        y = stream([z, z, o, o, z, o, z, z, z, o])
        d = self.compare(y, 8, list(range(256)))
        np.testing.assert_array_equal(d["cells"][:5], [8, 4, 8, 4, 6])
        np.testing.assert_array_equal(d["winners"][:5], [0, 0, 3, 0, 1])
        q = d["codes"]
        # Mask 16 accepts only the first positive stay. A verdict at the
        # end of group two cannot change any prediction within that group.
        np.testing.assert_array_equal(q[:24, 0], q[:24, 16])
        self.assertNotEqual(q[24, 0], q[24, 16])
        np.testing.assert_array_equal(q[:48, 0], q[:48, 64])
        self.assertNotEqual(q[48, 0], q[48, 64])
        # At the first displacement the immediate writer still reads
        # the dormant profile's most recent unvalidated evidence.
        np.testing.assert_array_equal(q[:32, 255], d["immediate"][:32])
        self.assertNotEqual(q[32, 255], d["immediate"][32])

    def test_integer_credit(self):
        rng = np.random.default_rng(17)
        for n, s in ((1, 33), (4, 7), (45, 33), (798, 2)):
            for k in range(10):
                rows = rng.integers(2, size=(n, s)).tolist()
                totals = [sum(j) for j in zip(*rows, strict=True)]
                new = rng.integers(2, size=s).tolist()
                self.assertEqual(c._credit(n, totals, rows[-1], new),
                                 exact(rows, new) > exact(rows[:-1], new))

    def test_partial_groups_and_changed_suffix(self):
        y = np.random.default_rng(718).integers(2, size=381)
        for s in (2, 9, 23, 33):
            d = c.width(y, s)
            t = s * 7 + 1
            tail = y.copy()
            tail[t:] ^= 1
            changed = c.width(tail, s)
            np.testing.assert_array_equal(changed["codes"][:t + 1], d["codes"][:t + 1])
            self.assertTrue(np.any(changed["codes"][t + 1:] != d["codes"][t + 1:]))
            prefix = c.width(y[:t], s)
            np.testing.assert_array_equal(prefix["codes"], d["codes"][:t])
            np.testing.assert_array_equal(prefix["cells"], d["cells"][:6])
            np.testing.assert_array_equal(prefix["winners"], d["winners"][:6])
            self.assertEqual(prefix["stats"][0], 6)
            self.assertTrue(np.all(c.width(y[:s], s)["codes"] == 32768))

    def test_original_writer_and_shapes(self):
        y = np.random.default_rng(97135).integers(2, size=163)
        b = c.bank(y)
        old = regimes.bank(y)
        np.testing.assert_array_equal(b["stats"], old["stats"])
        np.testing.assert_array_equal(b["immediate"], old["codes"][:, :, 3])
        self.assertEqual(b["codes"].shape, (len(y), 32, 256))
        self.assertEqual(b["codes"].dtype, np.int32)
        self.assertEqual(b["credits"].shape, (32, 9))
        self.assertEqual(b["credits"].dtype, np.int64)
        np.testing.assert_array_equal(b["credits"].sum(axis=1), b["stats"][:, 0])
        np.testing.assert_array_equal(b["credits"][:, 8], b["stats"][:, 4] + 1)
        np.testing.assert_array_equal(b["credits"][:, [2, 3, 6, 7]].sum(axis=1),
                                      b["stats"][:, 2:4].sum(axis=1))
        self.assertTrue(np.all((0 < b["codes"]) & (b["codes"] < 65536)))
        for s in (3, 5, 9):
            row = c.width(y, s)
            np.testing.assert_array_equal(row["codes"], b["codes"][:, s - 2])

    def test_input_rejection(self):
        for y in ([], [[0]], [0, 2], [np.nan], [0] * 1601):
            with self.assertRaises(ValueError):
                c.bank(y)
        for s in (1, 34):
            with self.assertRaises(ValueError):
                c.width([0], s)
