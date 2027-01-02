"""Synthetic checks of the analyst's bound, independent of the home streams."""
from decimal import Decimal, localcontext
import math
import unittest

import numpy as np

from influence import dual


def _loss(y, base, D, packed):
    """Price a feasible Q12 witness using only scalar logits and the wire rule."""
    logloss, wire = [], []
    weights = packed.ravel().tolist()
    for bit, code, row in zip(y.tolist(), base.tolist(), D.tolist(), strict=True):
        z = math.log(code / (65536-code)) + math.fsum(
            x*w for x, w in zip(row, weights, strict=True)) / 4096
        logloss.append(math.log2(1 + math.exp((1 - 2*bit) * z)))
        forecast = min(65535, max(1, math.floor(65536 / (1 + math.exp(-z)) + 0.5)))
        wire.append(16 - math.log2(forecast if bit else 65536 - forecast))
    return math.fsum(logloss), math.fsum(wire)


def _reference(y, base, D, numerators):
    """Evaluate the dual directly in logit coordinates at higher precision."""
    with localcontext() as ctx:
        ctx.prec = 90
        value, rounding = Decimal(0), Decimal(0)
        g = [Decimal(0)] * 256
        for bit, code, row, num in zip(y, base, D, numerators, strict=True):
            q, bit = Decimal(int(num)) / (1 << 28), int(bit)
            p = Decimal(int(code)) / 65536
            offset = p.ln() - (1-p).ln()
            value += (q-bit) * offset
            for mass in (q, 1-q):
                if mass:
                    value -= mass * mass.ln()
            squares = Decimal(0)
            for i, x in enumerate(row):
                d = Decimal(float(x))
                squares += d*d
                g[i] += d*(q-bit)
            worst = (2*bit-1) * offset - 6 * squares.sqrt()
            minimum = 1 / (1 + (-worst).exp())
            rounding += ((minimum + Decimal(1)/65536) / minimum).ln()
        value -= 6 * sum(x*x for x in g).sqrt()
        scale = Decimal(1_000_000) / Decimal(2).ln()
        return max(Decimal(0), value * scale), rounding * scale


class InfluenceDual(unittest.TestCase):
    def test_arbitrary_duals_and_directed_rounding(self):
        rng = np.random.default_rng(202)
        y = rng.integers(2, size=32, dtype=np.uint8)
        base = rng.integers(1024, 64513, size=len(y), dtype=np.uint16)
        base[:3] = [64512, 1024, 32768]
        D = rng.integers(-8192, 8193, size=(len(y), 256)) / (1 << 22)
        D[0] *= 0
        q = rng.integers(0, 1 << 28, size=len(y), dtype=np.uint32)
        q[:5] = [0, 1, 1 << 28, (1 << 28)-1, 1 << 27]
        expected, allowance = _reference(y, base, D, q)
        self.assertGreater(expected, 0)
        with localcontext() as ctx:
            ctx.prec = 7  # The proof must supply its own arithmetic context.
            ideal, rounding, lower = dual.certify(y, base, D, q)
        self.assertLessEqual(ideal, expected)
        self.assertLessEqual(expected - ideal, 1)
        self.assertGreaterEqual(rounding, allowance)
        self.assertLessEqual(rounding - allowance, 1)
        self.assertEqual(lower, ideal - rounding - 1000)

    def test_known_optima_interior_boundary_and_zero(self):
        # One active coordinate. The best unconstrained logit is log(3)
        # for 3:1 labels and positive infinity for 4:0 labels.
        for labels, design, shift in [([1,1,1,0], .5, math.log(3)),
                                      ([1,1,1,1], .125, .75),
                                      ([0,0,1,0], 0., 0.)]:
            y = np.array(labels)
            base = np.full(len(y), 32768)
            D = np.zeros((len(y), 256))
            D[:, 9] = design
            result = dual.solve(y, base, D)
            exact = math.fsum(math.log2(1 + math.exp((1-2*b)*shift)) for b in labels)
            self.assertLessEqual(result["ideal"] / 1e6, exact)
            self.assertLess(exact - result["ideal"] / 1e6, 1.1e-6)
            self.assertEqual(result["iterations"], 256)
            self.assertEqual(result["matrix"].dtype, np.int16)
            self.assertEqual(result["matrix"].shape, (16, 16))
            self.assertEqual(result["duals"].dtype, np.uint32)
            self.assertAlmostEqual(result["matrix"][0, 9] * design / 4096,
                                   shift, delta=1 / 4096)
            self.assertEqual(dual.certify(y, base, D, result["duals"]),
                             (result["ideal"], result["rounding"], result["lower"]))

    def test_bound_and_witness_against_independent_prices(self):
        rng = np.random.default_rng(93)
        y = rng.integers(2, size=75)
        base = rng.integers(1024, 64513, size=len(y))
        D = rng.integers(-262144, 262145, size=(len(y), 256)) / (1 << 22)
        result = dual.solve(y, base, D)
        zero = np.zeros((16,16), dtype=np.int16)
        for matrix in [result["matrix"], zero, rng.integers(-1400, 1401, size=(16,16))]:
            self.assertLessEqual(sum(x*x for x in matrix.ravel().tolist()), (6*4096)**2)
            ideal, wire = _loss(y, base, D, matrix)
            self.assertGreaterEqual(ideal * 1e6, result["ideal"])
            self.assertGreaterEqual(wire * 1e6, result["lower"])
            self.assertLessEqual((ideal-wire) * 1e6, result["rounding"])
        witness = _loss(y, base, D, result["matrix"])[0]
        self.assertLess(witness, _loss(y, base, D, zero)[0])
        self.assertLess(witness - result["ideal"]/1e6, .01)

    def test_maximum_dot_product_and_nonnegative_clamp(self):
        n = 1600
        D = np.zeros((n, 256))
        D[:, 0] = 1
        # The gradient numerator is 1600 * 2^50. Squaring it needs Python ints.
        ideal, rounding, lower = dual.certify(
            np.ones(n), np.full(n, 1024), D, np.zeros(n, dtype=np.uint32))
        self.assertEqual((ideal, lower), (0, 0))
        self.assertGreater(rounding, 0)

    def test_reject_out_of_class_inputs(self):
        row = np.zeros((1, 256))
        for y, base, D, q in [
                ([2], [32768], row, [0]), ([1], [1023], row, [0]),
                ([1], [32768], row + 1/3, [0]), ([1], [32768], row + 1/8, [0]),
                ([1], [32768], row + np.nan, [0]), ([1], [32768], row[:, :-1], [0]),
                ([1], [32768], row, [-1]), ([1], [32768], row, [(1<<28)+1]),
                ([1], [32768], row, [0.5]), ([1], [32768], row, [0, 0])]:
            with self.assertRaises(ValueError):
                dual.certify(y, base, D, q)
