"""Synthetic optimality and tampering checks for monotone calibration."""
import unittest

import numpy as np

from setread.calibration_check import certify


class CalibrationCertificate(unittest.TestCase):
    def test_ties_endpoints_and_unsorted_data(self):
        q = np.array([65024, 600, 512, 700, 600, 600, 700], dtype=np.uint16)
        y = np.array([1, 1, 0, 0, 0, 1, 1], dtype=bool)
        # The middle two distinct codes have means 2/3 and 1/2.
        blocks = [(512, 1, 0), (700, 5, 3), (65024, 1, 1)]
        self.assertIs(certify(y, q, blocks), True)
        self.assertIs(certify(y[::-1], q[::-1], np.array(blocks)), True)
        for bit in (0, 1):
            self.assertIs(certify([bit], [512], [(512, 1, bit)]), True)

    def test_equal_slopes_must_coalesce(self):
        q = [512, 600, 700, 800]
        y = [1, 0, 1, 0]
        self.assertTrue(certify(y, q, [(800, 4, 2)]))
        with self.assertRaises(ValueError):
            certify(y, q, [(600, 2, 1), (800, 2, 1)])
        with self.assertRaises(ValueError):
            certify([1, 0], q[:2], [(512, 1, 1), (600, 1, 0)])

    def test_internal_violation_despite_correct_totals(self):
        # Prefixes of length one and two pass, the third falls below the chord.
        with self.assertRaises(ValueError):
            certify([1, 0, 0, 1, 0, 1], np.arange(512, 518), [(517, 6, 3)])
        # The same counts tied at one code cannot be split.
        self.assertTrue(certify([1, 0, 0, 1, 0, 1], [517]*6, [(517, 6, 3)]))
        with self.assertRaises(ValueError):
            certify([0, 1], [512, 512], [(512, 1, 0), (512, 1, 1)])

    def test_missing_wrong_or_unobserved_boundaries(self):
        for blocks in ([], [(512, 1, 0)], [(513, 1, 0), (600, 1, 1)],
                       [(512, 2, 0), (600, 1, 1)], [(512, 1, 0), (600, 1, 2)],
                       [(512, 1, 0), (600, 1, 1), (610, 1, 1)]):
            with self.subTest(blocks=blocks), self.assertRaises(ValueError):
                certify([0, 1], [512, 600], blocks)

    def test_full_length_and_invalid_inputs(self):
        self.assertTrue(certify([1, 0]*800, np.arange(512, 2112), [(2111, 1600, 800)]))
        for y, q in (([], []), ([1]*1601, [512]*1601), ([2], [512]),
                     ([0], [511]), ([0], [65025]), ([0], [512.]), ([0], [512, 512])):
            with self.assertRaises(ValueError):
                certify(y, q, [(512, 1, 0)])
        for block in ((512, 0, 0), (512, 1, 0.), (512, 1), None):
            with self.assertRaises(ValueError):
                certify([0], [512], [block])
