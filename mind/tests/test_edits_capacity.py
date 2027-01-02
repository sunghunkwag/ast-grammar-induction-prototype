"""Exact finite-schedule checks for the private grammar ceiling."""
from decimal import Decimal, localcontext
from fractions import Fraction
from itertools import combinations, product
import json
from math import prod
import unittest
from unittest.mock import patch

import numpy as np

from edits import capacity as cap


def enumerate_schedules(rows):
    """Enumerate by ordered edit IDs and choice of boundaries, without recursion."""
    maxima = []
    best = 0
    for depth in range(4):
        for times in combinations(range(1, len(rows)), depth):
            for actions in product(range(8), repeat=depth):
                score = 1
                node = 0
                for t, block in enumerate(rows):
                    if t in times:
                        node = 8*node + 1 + actions[times.index(t)]
                    score *= block[node]
                best = max(best, score)
        maxima.append(best)
    return (*maxima, prod(max(row) for row in rows))


class Capacity(unittest.TestCase):
    def test_both_directions_against_enumeration(self):
        rng = np.random.default_rng(5288)
        for n in (1, 2, 4, 6):
            rows = rng.integers(1, 2**24, (n, 585)).tolist()
            expected = enumerate_schedules(rows)
            self.assertEqual(cap._forward(rows), expected)
            self.assertEqual(cap._backward(rows), expected)

    def test_forced_root_and_extension_clock(self):
        rows = [[1]*585 for _ in range(4)]
        for b in range(4):
            rows[b][-1] = 20
        rows[1][8] = 3
        rows[2][72] = 5
        rows[3][0] = 2
        self.assertEqual(cap._forward(rows), (2, 3, 15, 300, 20**4))
        self.assertEqual(cap._backward(rows), cap._forward(rows))

    def test_complement_and_partial_block(self):
        bits = np.array([0, 1, 0, 0, 1], dtype=np.uint8)
        bank = np.full((5, 585), 512, dtype=np.uint16)
        bank[2:, 1] = 65024
        paid = [[int(q) if bit else 65536-int(q) for q in row]
                for bit, row in zip(bits, bank, strict=True)]
        rows = [[prod(col) for col in zip(*paid[t:t+2], strict=True)] for t in range(0, 5, 2)]
        with patch.object(cap, "BLOCK", 2):
            self.assertEqual(cap._products(bits, bank), enumerate_schedules(rows))
            with patch.object(cap, "_backward", return_value=(0,)*5):
                with self.assertRaises(ArithmeticError):
                    cap._products(bits, bank)

    def test_measure_mixture_and_directed_log(self):
        # Identical programs within a width, different likelihoods across widths.
        rng = np.random.default_rng(7578)
        y = rng.integers(2, size=11)
        q = rng.integers(512, 65025, (11, 16, 1), dtype=np.uint16)
        padded = np.broadcast_to(q, (11, 16, 585))
        with patch.object(cap, "TICKS", 11), patch.object(cap, "BLOCK", 3):
            actual = cap.measure(y, padded)
        path_totals = [prod(int(v) if b else 65536-int(v) for v, b in zip(row, y, strict=True))
                       for row in q[:, :, 0].T]
        with localcontext() as ctx:
            ctx.prec = 90
            target = ((Decimal(16*65536**11)/sum(path_totals)).ln()
                      - 11*(Decimal(513)/512).ln())/Decimal(2).ln()-Decimal(".002")
            self.assertLessEqual(Decimal(actual[0]), target)
            self.assertLess(target-Decimal(actual[0]), Decimal("1e-13"))
        np.testing.assert_array_equal(actual, np.full(5, actual[0]))
        self.assertEqual(cap._floor(16 << (16*1600)), 0.)
        with self.assertRaises(ValueError):
            cap._floor(0)

    def test_cap_threshold_and_free_blocks(self):
        price = 6400-float(cap.CHARGE)
        q = np.full((16, 9, 299), price)
        x = np.tile([1200., price, price-64, price-128, price-256], (9, 1))
        result = cap.analyze(x, q)
        self.assertFalse(result["below"])
        self.assertFalse(result["all_omissions_below"])
        self.assertEqual(result["bounds"][0], [0., 0., 1., 2., 4.])
        self.assertEqual(result, json.loads(json.dumps(result, allow_nan=False)))
        x[0, 3] = np.nextafter(x[0, 3], np.inf)
        result = cap.analyze(x, q)
        self.assertTrue(result["below"])
        self.assertFalse(result["all_omissions_below"])
        self.assertEqual(result["bounds"][1][3], 2.)
        self.assertIn("Omit this family", cap.render(x, q))

    def test_best_of_all_299_and_omission(self):
        q = np.full((16, 9, 299), 1200.)
        q[0, 3, 298] = 840.
        q[1, 3, 298] = 950.
        q[:, 3, 0] += 500.
        floors = np.full((9, 5), 1200.)
        floors[3] = 900.
        d = cap.analyze(floors, q)
        cost = 144*(Fraction(1200)+cap.CHARGE)+16*500
        self.assertEqual(d["gain_bits"][0][3], 14*300+50)
        self.assertEqual(d["bounds"][0][3], float(100*(14*300+50)/cost))
        self.assertEqual(d["bounds"][4][3], 0.)
        self.assertEqual(d["bounds"][9][3], float(100*(14*300+50)/(cost-16*(1200+cap.CHARGE))))
        text = cap.render(floors, q)
        self.assertIn("116,961", text)
        self.assertIn("| Weather | 0.00000000%", text)

    def test_invalid_inputs(self):
        q = np.broadcast_to(np.uint16(32768), (1600, 16, 585))
        for y, x in ((np.zeros(1599), q), (np.full(1600, 2), q),
                     (np.zeros(1600), q[:, :, :-1]), (np.zeros(1600), q.view(np.int16)),
                     (np.ones(1600), np.broadcast_to(np.uint16(511), q.shape))):
            with self.assertRaises(ValueError):
                cap.measure(y, x)
        query = np.ones((16, 9, 299))
        bounds = np.ones((9, 5))
        for x, y in ((bounds[:, :4], query), (bounds, query[:, :, :298]),
                     (bounds*np.nan, query), (bounds, query*0), (bounds, query*np.inf),
                     (bounds*np.arange(5), query), (bounds, query.astype(np.float32))):
            with self.assertRaises(ValueError):
                cap.analyze(x, y)
