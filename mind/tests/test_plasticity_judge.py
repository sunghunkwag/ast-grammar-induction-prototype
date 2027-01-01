"""Synthetic controls for all 168 external plasticity paths."""
import math
import unittest

import numpy as np

from judge.plasticity import LABELS, paths


def fixture():
    gen = np.random.default_rng(23)
    native = gen.integers(1, 65536, (1600, 6), dtype=np.int64)
    native[0] = [1, 65535, 123, 32768, 65535, 1]
    y = gen.integers(2, size=1600, dtype=np.uint8)
    bank = np.full((3, 64), .25)
    bank[0, 0] += 48
    bank[1, [2, 33]] += 24
    bank[2, 63] += 48
    adaptive = np.ones((1600, 64))
    for block in range(1, 7):
        adaptive[256*block:256*(block+1)] = bank[block % 3]
    return native, y, bank, adaptive


def scalar(native, y, bank, adaptive, group, baseline, decay, rate, end):
    """One path with an explicit raw prefix and Python scalar arithmetic."""
    weights = [0.] * 65
    votes = []
    for t in range(end):
        q = 32768 if baseline is None else native[t][baseline]
        x = [1] + [2*y[t-j]-1 if t >= j else 0 for j in range(1, 65)]
        z = math.log(q / (65536-q)) + math.fsum(a*b for a, b in zip(weights, x))
        p = 1 / (1 + math.exp(-z))
        votes.append(min(65535, max(1, math.floor(65536*p + .5))))
        if group == "freeze200" and t >= 200:
            continue
        if group == "uniform" or (group == "reset200" and t >= 200):
            lag = [1.] * 64
        elif group == "adaptive":
            lag = adaptive[t]
        elif group == "local_long":
            lag = bank[1]
        elif group == "shuffled":
            lag = bank[2]
        else:
            lag = bank[0]
        step = rate / math.sqrt(1 + t/64) if decay else rate
        for j, multiplier in enumerate([1., *lag]):
            value = weights[j] + step * (y[t]-p) * multiplier * x[j] / 65
            weights[j] = min(4., max(-4., value))
    return votes


class PlasticityJudgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs = fixture()
        cls.output = paths(*cls.inputs)

    def test_layout_and_independent_scalar_trajectories(self):
        native, y, bank, adaptive = self.inputs
        out = self.output
        self.assertIsInstance(LABELS, tuple)
        self.assertEqual(len(LABELS), 175)
        self.assertEqual(len(set(LABELS)), 175)
        self.assertEqual((out.shape, out.dtype), ((1600, 175), np.int64))
        self.assertTrue(np.all((out >= 1) & (out <= 65535)))
        np.testing.assert_array_equal(out[:, :6], native)
        np.testing.assert_array_equal(out[:, 6], np.full(1600, 32768))
        for before, after in zip(fixture(), self.inputs):
            np.testing.assert_array_equal(before, after)
        inputs = [a.tolist() for a in (native, y, bank, adaptive)]
        col = 7
        for group in ("uniform", "adaptive", "foreign", "shuffled", "local_long",
                      "freeze200", "reset200"):
            for baseline in (1, 5, None):
                for decay in (False, True):
                    for rate in (.0625, .25, 1, 4):
                        # Exercise every ordering through both update boundaries,
                        # and a complete long trajectory for each group.
                        end = 1600 if (baseline, decay, rate) == (5, True, 4) else 270
                        expected = scalar(*inputs, group, baseline, decay, rate, end)
                        np.testing.assert_array_equal(out[:end, col], expected, err_msg=LABELS[col])
                        col += 1
        self.assertEqual(col, 175)

    def test_freeze_reset_and_delayed_adaptation(self):
        groups = self.output[:, 7:].reshape(1600, 7, 24)
        uniform, adaptive, foreign, _, _, frozen, reset = groups.transpose(1, 0, 2)
        # The first changed update follows tick 200, affecting forecast 201.
        for ablation in (frozen, reset):
            np.testing.assert_array_equal(ablation[:201], foreign[:201])
            self.assertTrue(np.any(ablation[201] != foreign[201]))
        self.assertTrue(np.any(reset[201] != uniform[201]))
        self.assertTrue(np.any(frozen[201] != reset[201]))
        np.testing.assert_array_equal(uniform[:257], adaptive[:257])
        self.assertTrue(np.any(uniform[257] != adaptive[257]))
        # An intercept update on the first label must be identical across lag scales.
        for i in range(1, 7):
            np.testing.assert_array_equal(groups[:2, 0], groups[:2, i])

    def test_changed_suffix_preserves_current_prediction(self):
        native, y, bank, adaptive = fixture()
        cut = 781
        y[cut:] ^= 1
        native[cut+1:] = 65536 - native[cut+1:]
        adaptive[cut+1:] = 1
        changed = paths(native, y, bank, adaptive)
        np.testing.assert_array_equal(changed[:cut+1], self.output[:cut+1])
        # The neutral head has no native forecast that could explain a change.
        self.assertTrue(np.any(changed[cut+1, 23:31] != self.output[cut+1, 23:31]))

    def test_equal_scales_and_clipping(self):
        native, y, bank, adaptive = fixture()
        native[:] = 1
        native[700:] = 65535
        y[:] = 1
        out = paths(native, y, np.ones_like(bank), np.ones_like(adaptive))
        groups = out[:, 7:].reshape(1600, 7, 24)
        for i in (1, 2, 3, 4, 6):
            np.testing.assert_array_equal(groups[:, 0], groups[:, i])
        self.assertEqual(groups[0, 0, 3], 1)
        self.assertEqual(groups[700, 0, 3], 65535)

    def test_reject_bad_shapes_codes_and_scales(self):
        for pos, replacement in ((0, np.zeros((1600, 6), dtype=int)), (1, np.full(1600, 2)),
                                 (2, np.ones((2, 64))), (2, np.full((3, 64), np.nan)),
                                 (3, np.ones((1599, 64))), (3, np.full((1600, 64), -1.))):
            args = list(self.inputs)
            args[pos] = replacement
            with self.subTest(input=pos), self.assertRaises(ValueError):
                paths(*args)


if __name__ == "__main__":
    unittest.main()
