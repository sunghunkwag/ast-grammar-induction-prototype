"""Exact small examples for the sharing and validation intervention."""
from itertools import combinations, product
from math import prod
import unittest
from unittest.mock import patch

import numpy as np

from edits import capacity, position
from judge.cycle import LOSS


def enumerate_edits(rows, fees, delay):
    """Select ordered edit times and actions with no prefix or suffix memoization."""
    best = 0
    for depth in range(4):
        for times in combinations(range(1+delay, len(rows)), depth):
            for actions in product(range(8), repeat=depth):
                p, score = 0, 1
                for t, row in enumerate(rows):
                    if t in times:
                        child = 8*p+1+actions[times.index(t)]
                        if delay and fees[t-1][child] >= fees[t-1][p]:
                            break
                        p = child
                    score *= row[p]
                else:
                    best = max(best, score)
    return best


class Position(unittest.TestCase):
    def test_all_legal_edits(self):
        rng = np.random.default_rng(1734)
        for n in (1, 2, 3, 5, 6):
            rows = rng.integers(1, 1000, (n, 585)).tolist()
            fees = rng.integers(0, 5, (n, 585)).tolist()
            self.assertEqual(position._solve(rows, fees),
                             (enumerate_edits(rows, fees, 1), enumerate_edits(rows, fees, 0),
                              prod(max(r) for r in rows)))

    def test_delay_tie_and_consecutive_wins(self):
        rows = [[1]*585 for _ in range(5)]
        fees = [[1]*585 for _ in rows]
        for t, node in enumerate((8, 8, 8, 72, 584)):
            rows[t][node] = 3
            fees[t][node] = 0
        # An edit into the first or second block is forbidden under validation.
        fees[2][8] = fees[3][72] = 1
        fees[2][72] = fees[3][584] = 0
        self.assertEqual(position._solve(rows, fees), (27, 81, 243))
        fees[1][8] = 1
        self.assertEqual(position._solve(rows, fees)[0], 1)
        with patch.object(position, "_backward", return_value=(0,0,0)):
            with self.assertRaises(ArithmeticError):
                position._solve(rows, fees)

    def test_shared_validation_can_win(self):
        bits = np.ones(6, dtype=np.uint8)
        q = np.full((6, 585), 20000, dtype=np.uint16)
        q[2:4, 1] = [50000, 11000]
        q[5, 1] = 60000
        # The child wins the second block overall but loses at position one,
        # the only position where adopting it would improve the third block.
        with patch.object(position, "_BLOCK", 2):
            shared, free, any_node, local, separate, unrestricted = position._width(bits, q, 2)
        self.assertEqual(local, 20000**6)
        self.assertEqual(shared, 3*local)
        self.assertGreaterEqual(separate, free)
        self.assertGreaterEqual(unrestricted, any_node)

    def test_absolute_clock_and_partial_tail(self):
        rng = np.random.default_rng(781)
        y = rng.integers(2, size=14, dtype=np.int8)
        q = rng.integers(512, 65025, size=(14,585), dtype=np.uint16)
        actual = np.where(y[:,None], q, 65536-q.astype(np.int64))
        ticks = np.arange(len(y))
        def solve(mask):
            rows, fees = [], []
            for b in range(4):
                part = actual[mask & (ticks//4 == b)]
                rows.append([prod(col.tolist()) for col in part.T])
                fees.append(np.floor((1<<20)*LOSS[part]+.5).sum(axis=0).tolist())
            return enumerate_edits(rows, fees, 1), enumerate_edits(rows, fees, 0), prod(map(max, rows))
        shared = solve(ticks >= 0)
        separate = [solve(ticks%3 == j) for j in range(3)]
        expected = (*shared, *(prod(values) for values in zip(*separate, strict=True)))
        with patch.object(position, "_BLOCK", 4):
            self.assertEqual(position._width(y, q, 3), expected)
        with patch.object(capacity, "BLOCK", 4):
            self.assertEqual(shared[1:], capacity._products(y, q)[-2:])

    def test_sum_width_products_before_pricing(self):
        y = np.zeros(1600)
        q = np.broadcast_to(np.uint16(32768), (1600,16,585))
        rows = [(i+1, i+2, i+3, i+4, i+5, i+6) for i in range(16)]
        with patch.object(position,"_width",side_effect=rows) as call:
            x = position.measure(y,q)
        self.assertEqual([args.args[2] for args in call.call_args_list], list(range(2,18)))
        self.assertEqual(x.dtype, np.float64)
        np.testing.assert_array_equal(x, [capacity._floor(sum(z)) for z in zip(*rows,strict=True)])
        for b,c in ((y[:-1],q),(y+2,q),(y,q[:,:,:-1]),(y,q.view(np.int16)),
                    (y,np.broadcast_to(np.uint16(511),q.shape))):
            with self.assertRaises(ValueError):
                position.measure(b,c)
