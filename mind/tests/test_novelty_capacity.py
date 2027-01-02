"""Analytic tests for independent event capacity bounds. No home data needed."""
from fractions import Fraction
from math import log, log2
import unittest

import numpy as np

from novelty import capacity


class Capacity(unittest.TestCase):
    def setUp(self):
        self.tables = np.full((8,16,32,4),128,dtype=np.uint8)

    def test_event_access_and_fixed_frequencies(self):
        # Four observations at one cell with frequencies 1/4, 1/2, 1/4.
        events = [0,1,2,1]
        total = [[1,1,1,0,0]]*4
        match = np.eye(5,dtype=int)[events]
        groups = [(events,match,total,[4]*4)]*16
        result = capacity.floors(groups,self.tables)
        self.assertEqual(result.shape,(8,16,3,2))
        self.assertEqual(result.dtype,np.int64)
        self.assertTrue(np.all(result[:,:,:,0] == [0,3_000_000,6_000_000]))
        self.assertTrue(np.all(result[:,:,:,1] <= result[:,:,:,0]))
        self.assertTrue(np.all(result >= 0))
        # Changing just the context separates two cells, each with a single leaf.
        groups[2] = ([0,1],match[:2],total[:2],[4,5])
        self.assertFalse(capacity.floors(groups,self.tables)[:,2,2].any())
        # Changing only the occupancy mask also separates cells.
        groups[2] = ([0,1],match[:2],[total[0],[0,1,1,0,0]],[4,4])
        self.assertFalse(capacity.floors(groups,self.tables)[:,2,2].any())

    def test_partial_tail_chooses_better_root(self):
        # A partial group matches half of novelty and both recent leaves.
        partial = ([-1],[[1,1,1,0,0]],[[2,1,1,1,1]],[3])
        self.tables[:4,:,3,1] = 192
        self.tables[4:,:,3,1] = 64
        result = capacity.floors([partial]*16,self.tables)
        self.assertTrue(np.all(result[:4,:,1,0] == int(1e6*log2(4/3))))
        self.assertTrue(np.all(result[4:,:,1,0] == 1_000_000))
        self.assertFalse(result[:,:,0].any())
        self.assertFalse(result[:,:,2].any())
        self.tables[:,:,:,0] = 1
        np.testing.assert_array_equal(result,capacity.floors([partial]*16,self.tables))

    def test_forced_and_missing_returns(self):
        table = [[200,64,128,32]]*32
        for total, expected in (
            ([5,0,0,0,0], (0,0,0,0)),
            ([0,1,0,0,0], (65536,0,0,0)),
            ([1,0,0,3,4], (0,0,8192,57344)),
            ([0,1,2,1,0], (8192,8192,49152,0)),
        ):
            self.assertEqual(capacity._return_weights(total,table[0]),expected)
        rows = [(-1,[2,0,0,0,0],[5,0,0,0,0],1),
                (-1,[0,1,0,0,0],[0,1,2,1,0],1),
                (3,[0,0,0,1,0],[0,1,2,3,0],1)]
        actual = [Fraction(a,b) for a,b in capacity._novelty(rows,table)]
        self.assertEqual(actual,[Fraction(2,5),Fraction(1,8),Fraction(1,4)])

    def test_categorical_tangent_with_nonzero_correction(self):
        # The two complete observations have different within-event masses.
        # The best shifted distribution is analytically available.
        rows = [(0,[1,0,0,0,0],[1000,1,2,0,0],7),
                (2,[0,0,1,0,0],[1000,1,2,0,0],7)]
        ideal,wire = capacity._categorical(rows)
        a,b,delta = .001,.5,1/65536
        optimum = .5 + delta*(1/b - 1/a)/2
        value = lambda p: -log2((p*a+delta)*((1-p)*b+delta))
        g = [v/(.5*v+delta) for v in (a,b)]
        tangent = value(.5) - (max(g)-sum(g)/2)/log(2)
        target = lambda loss: 1e6*((loss-.037)*15/16-.038)
        self.assertAlmostEqual(ideal,-1e6*log2(.25*a*b),delta=1)
        self.assertLessEqual(wire,target(tangent))
        self.assertLessEqual(target(tangent),target(value(optimum)))
        self.assertLess(target(tangent)-wire,2.01)

    def test_reject_malformed_ledgers_and_tables(self):
        group = ([1],[[1,0,0,0,0]],[[1,1,0,0,0]],[0])
        with self.assertRaisesRegex(ValueError,"one leaf"):
            capacity.floors([group]*16,self.tables)
        with self.assertRaisesRegex(ValueError,"ledger"):
            capacity.floors([([0],group[1],group[2],[32])]*16,self.tables)
        with self.assertRaisesRegex(ValueError,"uint8"):
            capacity.floors([group]*16,self.tables[:7])
