"""Synthetic checks for reversible lifting and causal prefix marginalization."""
import unittest

import numpy as np

from judge import lift
from judge.cycle import LOSS


STEPS = ((0, 0), (1, 0), (1, 1), (1, -1), (-1, 0), (-1, -1))


def undo(coarse, detail, k, action):
    m, u = STEPS[action]
    signed = (detail+k//2) % k - k//2
    a = (coarse - (u*signed)//2) % k
    return a, (detail+m*a) % k


def inverse(k, index, cross):
    """Every coordinate tuple mapped back to its raw block, in row-major order."""
    symbols = np.indices([k]*4, dtype=np.int64).reshape(4, -1)
    c, f, d, e = symbols
    a, b = undo(c, f, k, index % 6)
    if cross:
        b, e = e, b
    x0, x1 = undo(a, d, k, index//6)
    x2, x3 = undo(b, e, k, index//6)
    number = ((x0*k+x1)*k+x2)*k+x3
    return number, symbols


def enumerate_paths(y, w, index, cross):
    """Independent enumeration of the product measure on all raw suffixes."""
    k = 1 << w
    order, symbols = inverse(k, index, cross)
    coordinates = symbols[:, np.argsort(order)]
    visits = np.zeros((4, k), np.int64)
    steps = np.zeros((4, k), np.int64)
    previous = [0]*4
    forecast = []
    for start in range(0, len(y), 4*w):
        prob = np.ones(k**4, np.int64)
        for i, z in enumerate(coordinates):
            prob *= 1 + visits[i, z] + steps[i, (z-previous[i]) % k]
        if prob.sum() != (k + start//(2*w))**4:
            raise AssertionError("Unnormalized raw distribution")
        block = y[start:start+4*w]
        actual = 0
        for bit in block.tolist():
            left, right = np.split(prob, 2)
            total = int(prob.sum())
            code = (int(right.sum())*65536 + total//2)//total
            forecast.append(min(65408, max(128, code)))
            prob = right if bit else left
            actual = 2*actual + bit
        if len(block) == 4*w:
            for i, z in enumerate(coordinates[:, actual]):
                visits[i, z] += 1
                steps[i, (z-previous[i]) % k] += 1
                previous[i] = z
    return forecast


class LiftEngine(unittest.TestCase):
    def test_bijection(self):
        for w in (2, 3, 4):
            k = 1 << w
            # All pair states at each stage are invertible. Check the composition
            # explicitly for every small block and for representative larger maps.
            c, d = lift._tables(w)
            for action in range(6):
                a, b = undo(c[action], d[action], k, action)
                np.testing.assert_array_equal(a*k+b, np.arange(k*k))
            for cross in (False, True):
                for code in (range(36) if w == 2 else (0, 13, 23, 35)):
                    order, _ = inverse(k, code, cross)
                    np.testing.assert_array_equal(np.sort(order), np.arange(k**4))

    def test_enumeration(self):
        y = np.random.default_rng(875).integers(0, 2, 71, dtype=np.uint8)
        for cross in (False, True):
            paths = lift.bank(y, cross)
            self.assertEqual(paths.dtype, np.int32)
            self.assertEqual(paths.shape, (len(y), 3, 36))
            for w in (2, 3, 4):
                for i in (range(36) if w == 2 else (0, 7, 14, 23, 34, 35)):
                    expected = enumerate_paths(y, w, i, cross)
                    np.testing.assert_array_equal(paths[:, w-2, i], expected)

    def test_coordinates(self):
        y = np.random.default_rng(27).integers(0, 2, 347, dtype=np.uint8)
        for w in (2, 3, 4):
            used = len(y)//(4*w)
            a = lift.coordinates(y, w)
            self.assertEqual(a.dtype, np.int64)
            self.assertEqual(a.shape, (used, 36, 4))
            self.assertEqual(lift.coordinates(y[:3], w).shape, (0, 36, 4))
            raw = [int("".join(map(str, block)), 2) for block in
                   y[:used*4*w].reshape(-1, 4*w)]
            for i in range(36):
                k = 1 << w
                c, f, d, e = a[:, i].T
                x, z = undo(c, f, k, i % 6)
                l, r = undo(x, d, k, i//6)
                p, q = undo(z, e, k, i//6)
                np.testing.assert_array_equal(((l*k+r)*k+p)*k+q, raw)

    def test_prefixes(self):
        y = np.random.default_rng(1051).integers(0, 2, 91, dtype=np.uint8)
        for cross in (False, True):
            bank = lift.bank(y, cross)
            for w in (2, 3, 4):
                self.assertTrue((bank[:4*w, w-2] == 32768).all())
            for t in (0, 12, 32, 43, 68, 83):
                flipped = y.copy()
                flipped[t:] ^= 1
                np.testing.assert_array_equal(lift.bank(flipped, cross)[:t+1], bank[:t+1])
                np.testing.assert_array_equal(lift.bank(y[:t+1], cross), bank[:t+1])

    def test_train_and_controls(self):
        y = np.tile([0, 1, 0, 0, 1], 21)
        q = lift.bank(y)
        actual = np.where(y[:, None, None], q, 65536-q)
        expected = (LOSS[actual]*(1 << 20)+0.5).astype(np.int64).sum(axis=0)
        np.testing.assert_array_equal(lift.train(y), expected)
        a = np.full((2, 3, 36), 100, np.int64)
        a[0, :, 35] = 0
        a[0, :, 30] = 1
        a[0, :, 10] = 2
        chosen = lift.fit(a)
        np.testing.assert_array_equal(chosen, [[35]*3, [0]*3])
        for mode, winner in (("cross", 35), ("single", 30), ("no_update", 28),
                             ("shallow", 30), ("detail", 10)):
            values = lift.transform(a, chosen, mode)
            self.assertEqual(values.dtype, np.int64)
            np.testing.assert_array_equal(values, [[winner]*3, [0]*3])

    def test_input_and_extremes(self):
        for y in ([], [0, 1, 2], [0.0], [1]*1601):
            with self.assertRaises(ValueError):
                lift.bank(y)
        with self.assertRaises(ValueError):
            lift.coordinates([0], 1)
        with self.assertRaises(ValueError):
            lift.fit(np.full((1, 3, 36), -1))
        q = lift.bank(np.zeros(1600, np.uint8))
        self.assertTrue(((q >= 128) & (q <= 65408)).all())
        np.testing.assert_array_equal(q[:, 2, 0], enumerate_paths(
            np.zeros(1600, np.uint8), 4, 0, False))
