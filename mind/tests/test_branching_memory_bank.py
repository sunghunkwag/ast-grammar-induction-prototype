"""Independent chronological checks of the two-history archive on synthetic bits."""
import unittest
from unittest.mock import patch

import numpy as np

from judge import branching_memory as b, regimes


def reference(y, width, rule):
    """Literal integer tuples, separate mass lists and explicit successor sorting."""
    bits = y.tolist()
    empty = (0, (0,) * width)
    beam = [((empty,), 1.)]
    stats = [0] * 12
    cells = []
    codes = [32768] * min(len(bits), width)
    winners = []
    for start in range(width, len(bits), width):
        priors = [[4.] + [2.] * (len(p) - 1) + [1.] for p, _ in beam]
        scales = [weight * (sum(priors[0]) / sum(prior))
                  for (_, weight), prior in zip(beam, priors, strict=True)]
        changes = []
        for pos, t in enumerate(range(start, min(len(bits), start + width))):
            joint = total = 0.
            vectors = []
            for (parent, _), prior, scale in zip(beam, priors, scales, strict=True):
                rates = [(events[pos] + .5) / (n + 1) for n, events in parent] + [.5]
                vectors.append(rates)
                numerator = normalizer = 0.
                for value, probability in zip(prior, rates, strict=True):
                    numerator += value * probability
                    normalizer += value
                joint += scale * numerator
                total += scale * normalizer
            raw = joint / total
            if bits[t - width]:
                raw = 1. - raw
            codes.append(max(1, min(65535, int(raw * 65536 + .5))))
            event = bits[t - width] ^ bits[t]
            changes.append(event)
            for prior, rates in zip(priors, vectors, strict=True):
                for k, p in enumerate(rates):
                    prior[k] *= p if event else 1. - p
        if len(changes) < width:
            break

        stats[0] += 1
        weights, origins = {}, {}
        for j, ((parent, _), prior, scale) in enumerate(zip(beam, priors, scales, strict=True)):
            for slot, (n, counts) in enumerate((*parent, empty)):
                stats[1] += 1
                rest = [p for k, p in enumerate(parent) if k != slot and p[0]]
                head = n + 1, tuple(x + d for x, d in zip(counts, changes, strict=True))
                successor = (head, *rest[:2])
                origins.setdefault(successor, (j, slot, len(rest) > 2))
                weights[successor] = weights.get(successor, 0.) + scale * prior[slot]
        stats[2] += len(weights)
        stats[10] += sum(map(len, priors)) + (len(priors[0]) if len(beam) == 1 else 0)
        order = sorted(weights, key=lambda state: (-weights[state], origins[state]))
        lead = order[0]
        origin, slot, eviction = origins[lead]
        winners.append((lead, bool(origin), slot))
        stats[7] += origin
        stats[8] += int(origin == 1 and cells[-1] == 2)
        stats[9] += eviction
        beam = [(lead, 1.)]
        if len(order) == 1:
            cells.append(4)
            stats[11] += 1
        else:
            stats[4] += 1
            runner = order[1]
            close = weights[runner] * 2 >= weights[lead]
            stats[5] += close
            cell = 2 * close + (lead[0][0] > 4)
            cells.append(cell)
            if (rule >> cell) & 1:
                stats[6] += 1
                beam.append((runner, weights[runner] / weights[lead]))
    stats[3] = stats[1] - stats[2]
    return codes, cells, stats, winners


def unpack(state, width):
    def counts(value):
        n, *events = [(value >> (10 * j)) % 1024 for j in range(width + 1)]
        return n, tuple(events)
    return tuple(map(counts, state))


class BranchingBank(unittest.TestCase):
    def test_literal_replay_merges_recoveries_and_evictions(self):
        y = np.random.default_rng(7061).integers(2, size=199)
        summed = np.zeros(12, dtype=int)
        for s in (2, 4, 5, 10, 19, 32):
            d = b.width(y, s)
            for mask in range(16):
                q, cells, stats, winners = reference(y, s, mask)
                np.testing.assert_array_equal(d["codes"][:, mask], q)
                np.testing.assert_array_equal(d["cells"][:, mask], cells)
                np.testing.assert_array_equal(d["stats"][mask], stats)
                trace = []
                b._path(y.tolist(), s, mask, b._Rates(s), trace)
                self.assertEqual([(unpack(x, s), r, k) for x, r, k, _ in trace], winners)
                summed += stats
        self.assertGreater(summed[3], summed[11])
        self.assertTrue(np.all(summed[7:10] > 0))

    def test_later_assignment_changes_after_recovery(self):
        # Group two ties stay and fresh. Retaining the fresh explanation
        # recovers on group three. Its displaced profile wins group four.
        y = [0, 1, 1, 0, 1, 0, 1, 0, 0, 1, 0, 1, 0, 1, 1, 0, 1, 1, 0, 0]
        greedy, branch = [], []
        q0, _, _ = b._path(y, 2, 0, b._Rates(2), greedy)
        q1, cells, stats = b._path(y, 2, 15, b._Rates(2), branch)
        self.assertEqual(cells[:2], [4, 2])
        self.assertEqual(branch[1][2], 0)
        self.assertEqual(branch[1][0], greedy[1][0])
        self.assertTrue(branch[2][1])
        self.assertEqual(unpack(branch[2][0], 2), ((2, (0, 0)), (1, (1, 1))))
        self.assertEqual((branch[3][2], greedy[3][2]), (1, 0))
        self.assertNotEqual(branch[3][0], greedy[3][0])
        self.assertNotEqual(q1[10:12], q0[10:12])
        self.assertEqual(stats[7:9], [1, 1])

    def test_dual_execution_and_initial_alias(self):
        bits = [0, 1, 1, 0] * 13
        path = b._proposals
        with patch.object(b, "_proposals", wraps=path) as call:
            _, cells, stats = b._path(bits, 4, 0, b._Rates(4))
        self.assertEqual(call.call_count, 2 * stats[0])
        self.assertEqual(stats[10], 2 * stats[1])
        self.assertEqual(cells[0], 4)
        initial = b.width(bits[:8], 4)
        expected = [1, 2, 1, 1, 0, 0, 0, 0, 0, 0, 4, 1]
        np.testing.assert_array_equal(initial["stats"], np.tile(expected, (16, 1)))

    def test_greedy_reference_and_cell_histograms(self):
        y = np.random.default_rng(4072).integers(2, size=281)
        bank = b.bank(y)
        old = regimes.bank(y)
        self.assertEqual(bank["codes"].shape, (len(y), 32, 16))
        self.assertEqual(bank["codes"].dtype, np.int32)
        self.assertEqual(bank["stats"].shape, (32, 16, 12))
        self.assertEqual(bank["stats"].dtype, np.int64)
        self.assertEqual(bank["cells"].shape, (32, 16, 5))
        self.assertEqual(bank["cells"].dtype, np.int64)
        np.testing.assert_array_equal(bank["codes"][:, :, 0], old["codes"][:, :, 3])
        np.testing.assert_array_equal(bank["stats"][:, 0, 9], old["stats"][:, 5])
        counts = bank["cells"]
        np.testing.assert_array_equal(counts.sum(axis=2), bank["stats"][:, :, 0])
        np.testing.assert_array_equal(counts[:, :, 4], bank["stats"][:, :, 11])
        np.testing.assert_array_equal(counts[:, :, 2:4].sum(axis=2), bank["stats"][:, :, 5])
        for m in range(16):
            retained = counts[:, m, :4] @ ((m >> np.arange(4)) & 1)
            np.testing.assert_array_equal(retained, bank["stats"][:, m, 6])

    def test_boundaries_suffix_and_partial_groups(self):
        bits = np.random.default_rng(972).integers(2, size=326)
        for s in (2, 5, 8, 27, 33):
            d = b.width(bits, s)
            for t in (s * 7, s * 7 + 1, s * 8 - 1):
                y = bits.copy()
                y[t:] ^= 1
                other = b.width(y, s)
                prefix = b.width(bits[:t], s)
                np.testing.assert_array_equal(d["codes"][:t + 1], other["codes"][:t + 1])
                np.testing.assert_array_equal(d["codes"][:t], prefix["codes"])
                np.testing.assert_array_equal(prefix["cells"], d["cells"][:6])
                self.assertEqual(prefix["cells"].dtype, np.int8)
                self.assertTrue(np.all(prefix["stats"][:, 0] == 6))
                self.assertTrue(np.any(other["codes"][t + 1:] != d["codes"][t + 1:]))
            self.assertEqual(b.width(bits[:1], s)["cells"].shape, (0, 16))
            self.assertTrue(np.all(d["codes"][:s] == 32768))

    def test_count_range_and_invalid_inputs(self):
        y = np.zeros(1600, dtype=int)
        trace = []
        b._path(y.tolist(), 2, 0, b._Rates(2), trace)
        self.assertEqual(unpack(trace[-1][0], 2), ((799, (0, 0)),))
        for y in ([], [np.nan], [0, 2], np.ones((2, 2)), [1] * 1601):
            with self.assertRaises(ValueError):
                b.bank(y)
        for s in (1, 34):
            with self.assertRaises(ValueError):
                b.width([0], s)
