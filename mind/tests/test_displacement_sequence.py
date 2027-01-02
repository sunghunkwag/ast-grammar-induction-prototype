"""Synthetic checks of the displacement permutation expectation and selection."""
from itertools import permutations
from math import log2
import unittest

import numpy as np

from displacement import screen,sequence
from innovation.screen import sha
from judge import displacement
from merging.veto import fees


def observed(changes,w):
    table = np.zeros((5,2*w),dtype=np.uint16)
    context = 0
    for delta in changes:
        length = abs(delta).bit_length()
        band = length+(w-1)*(delta<0)
        table[context,band] += 1
        context = (4*length+w-1)//w
    return table


class DisplacementSequence(unittest.TestCase):
    def test_permutation_expectation_including_equal_bands(self):
        for w,changes in ((2,[0]),(2,[-2,1,1,0]),(4,[-8,0,1,1,2,3]),(17,[0,-65536,32768,-4])):
            x = observed(changes,w)
            tables = np.array([observed(order,w) for order in permutations(changes)],dtype=np.int64)
            expected = sequence.expected_numerators(x,w)
            np.testing.assert_array_equal(expected*len(tables),tables.sum(axis=0)*len(changes))
            np.testing.assert_array_equal(expected.sum(axis=0),x.sum(axis=0)*len(changes))

    def test_half_counts_and_width_normalization(self):
        # Two zero events in width three. Both see context zero.
        local = np.zeros((5,6),dtype=np.uint16)
        local[0,0] = 5
        local[1,1] = 3
        events = observed([0,0],3)
        actual,shuffled,gap = sequence.effect(local,events,3)
        self.assertAlmostEqual(actual,8/3*log2((5.5/8)/(5.5/11)))
        self.assertEqual(actual,shuffled)
        self.assertEqual(gap,0)
        # Empty rows and an empty training table yield the same marginal and conditional law.
        self.assertEqual(sequence.effect(local*0,observed([1,0,-4],3),3),(0.,0.,0.))

    def test_expected_score_against_exact_enumeration(self):
        w = 5
        changes = [3,2,0,-1,1]
        law = np.arange(50,dtype=np.uint16).reshape(5,10)
        actual,shuffled,gap = sequence.effect(law,observed(changes,w),w)
        gains = [sequence.effect(law,observed(order,w),w)[0] for order in permutations(changes)]
        self.assertAlmostEqual(np.mean(gains),shuffled)
        self.assertAlmostEqual(actual-shuffled,gap)
        self.assertGreater(abs(gap),1e-6)

    def test_exact_wire_tie_and_support_hash(self):
        y = np.array([0,1],dtype=np.int64)
        bank = np.zeros((8,32,5,34),dtype=np.uint16)
        tags = [sha(np.full(2,32768),"<u2").encode()]*8
        prices,choice = sequence.select(y,bank,tags)
        np.testing.assert_array_equal(prices[0],fees(y,np.full((2,32),32768)))
        self.assertEqual(choice.tolist(),[0]*8)
        tags[7] = b"corrupt"
        with self.assertRaisesRegex(ValueError,"Support mismatch"):
            sequence.select(y,bank,tags)

    def test_foreign_local_support_lock_and_event_validation(self):
        segment = displacement.counts(np.zeros(1024,dtype=int))
        a = dict(training=np.tile(segment,(9,8,1,1,1)))
        law = screen.fit_subset(a["training"],0,1)
        a["policy"] = np.full((9,136),sha(law,"<u2"),dtype="S64")
        prices = np.full((9,8,32),1500*sequence._UNIT,dtype=np.uint64)
        prices[:,1,2] -= np.uint64(1)
        events = np.zeros((9,8,5,34),dtype=np.uint16)
        events[:,:,0,0] = 799
        events[:,1,0,0] = 532
        x = sequence.analyze(a,prices,events)
        self.assertEqual(x["choice"][0].tolist(),[0,2,0,0,0,0,0,0])
        np.testing.assert_array_equal(x["scores"][:,:,6],0)
        events[0,0,0,0] -= 1
        with self.assertRaisesRegex(ValueError,"Query event drift"):
            sequence.analyze(a,prices,events)

    def test_omission_gate_and_render(self):
        x = np.ones((9,8,7))
        self.assertTrue(sequence.summarize(x)["supported"])
        x[:,:,6] = 0
        x[3,:,6] = 1
        result = sequence.summarize(x)
        self.assertFalse(result["supported"])
        self.assertFalse(result["criteria"][sequence.METRICS[6]])
        self.assertGreater(result["mean"][6],0)
        text = sequence.render(dict(summary=result,cpu_s=2,elapsed_s=2,reused=[]),
                               dict(choice=np.tile(np.arange(8,dtype=np.uint8),(9,1))))
        self.assertIn("H2 | L2 | H3",text)
        self.assertIn("Foreign minus local advantage failed",text)

    def test_invalid_counts(self):
        with self.assertRaisesRegex(ValueError,"Missing"):
            sequence.expected_numerators(observed([],4),4)
        x = np.zeros((5,8),dtype=np.uint16)
        x[3,0] = 1
        with self.assertRaisesRegex(ValueError,"terminal"):
            sequence.expected_numerators(x,4)
