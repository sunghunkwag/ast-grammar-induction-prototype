"""Independent chronological replay of bitwise arithmetic state programs."""
from fractions import Fraction
import unittest

import numpy as np

from judge.carry import ADD,MEMORYLESS,SUB,paths


def _literal(sequence,width,program,displaced=False):
    words = []
    current = []
    totals = [0]*width
    answers = []
    state = 0
    for bit in sequence:
        k = len(current)
        x = words[-1][(k+int(displaced))%width] if words else 0
        change = Fraction(2*totals[k]+1,2*(len(words)+1))
        chance = 1-change if state^x else change
        answers.append(max(1,min(65535,int(65536*chance+Fraction(1,2)))))
        y = int(bit)
        totals[k] += y^state^x
        state = (program >> (4*x+2*y+state)) & 1
        current.append(y)
        if len(current)==width:
            words.append(current)
            current = []
            state = 0
    return answers


def _arithmetic(sequence,width,subtract):
    # Compute differences as whole integers to avoid sharing carry logic.
    answers = []
    totals = [0]*width
    prior = 0
    for i in range(0,len(sequence),width):
        word = sum(int(bit)<<k for k,bit in enumerate(sequence[i:i+width]))
        value = word-prior if subtract else word+prior
        for k in range(min(width,len(sequence)-i)):
            # Replace the current and later bits by zero before prediction.
            prefix = word % (1<<k)
            transformed = prefix-prior if subtract else prefix+prior
            invert = (transformed>>k)&1
            p = (totals[k]+.5)/(i//width+1)
            answers.append(int((1-p if invert else p)*65536+.5))
            totals[k] += (value>>k)&1
        prior = word
    return answers


class WordPrograms(unittest.TestCase):
    def test_full_grid_and_trailing_words(self):
        y = np.random.default_rng(71).integers(2,size=93)
        for w in (2,9,33):
            for displaced in (False,True):
                q = paths(y,w,displaced)
                self.assertEqual(q.shape,(93,256))
                self.assertEqual(q.dtype,np.uint16)
                expected = [_literal(y,w,j,displaced) for j in range(256)]
                np.testing.assert_array_equal(q,np.asarray(expected).T)

    def test_arithmetic_controls(self):
        y = np.random.default_rng(9275).integers(2,size=1600)
        self.assertEqual(SUB,178)
        self.assertEqual(ADD,232)
        for w in (2,3,8,25,33):
            q = paths(y,w)
            np.testing.assert_array_equal(q[:,SUB],_arithmetic(y,w,True))
            np.testing.assert_array_equal(q[:,ADD],_arithmetic(y,w,False))
            np.testing.assert_array_equal(q[:,0],_literal(y,w,0))
            self.assertTrue(np.all(q[:w]==32768))

    def test_memoryless(self):
        def independent(j):
            bits = f"{j:08b}"
            return bits[::2]==bits[1::2]
        self.assertEqual(len(MEMORYLESS),16)
        self.assertEqual(MEMORYLESS,tuple(j for j in range(256) if independent(j)))

    def test_suffix_intervention(self):
        y = np.random.default_rng(167).integers(2,size=1600,dtype=np.uint8)
        for displaced in (False,True):
            w = 23
            q = paths(y,w,displaced)
            for tick in (0,1,22,23,24,92,539,1599):
                other = y.copy()
                other[tick:] ^= 1
                np.testing.assert_array_equal(q[:tick+1],paths(other,w,displaced)[:tick+1])
                np.testing.assert_array_equal(q[:tick+1],paths(y[:tick+1],w,displaced))

    def test_validation(self):
        np.testing.assert_array_equal(paths([1],33,True),np.full((1,256),32768))
        for bad in (None,[],[2],["1"],[-1],[.1],[np.nan],[[0]],np.zeros(1601)):
            with self.assertRaises(ValueError):
                paths(bad,2)
        for w in (1,34,2.5):
            with self.assertRaises((TypeError,ValueError)):
                paths([1],w)
