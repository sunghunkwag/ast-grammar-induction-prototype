"""Enumerate small conditional change sequences directly, without home records."""
from fractions import Fraction
from itertools import combinations,product
from numbers import Rational
import unittest

import numpy as np

from duration import rates


def arrangements(length,number):
    for selected in combinations(range(length),number):
        yield tuple(int(t in selected) for t in range(length))


def enumerate_counts(lengths,changes,private):
    """Every admissible arrangement has equal weight. Start a new run at each position."""
    if private:
        rows = product(*(arrangements(n,k) for n,k in zip(lengths,changes,strict=True)))
    else:
        offsets = np.cumsum((0,*lengths))
        rows = (tuple(sequence[a:b] for a,b in zip(offsets[:-1],offsets[1:],strict=True))
                for sequence in arrangements(sum(lengths),sum(changes)))
    totals = np.zeros((9,2),dtype=np.int64)
    samples = 0
    for row in rows:
        samples += 1
        for position in row:
            age = 1
            for event in position:
                group = sum(age>=lo for lo in (2,3,4,5,9,17,33,65))
                totals[group,0] += 1
                totals[group,1] += event
                age = 1 if event else age+1
            # The last observed run receives no further exposure.
    return np.array([[Fraction(int(value),samples) for value in pair] for pair in totals],dtype=object)


class DurationRates(unittest.TestCase):
    def compare(self,lengths,changes,private):
        actual = rates.expected(lengths,changes,private)
        self.assertEqual(actual.shape,(9,2))
        self.assertEqual(actual.dtype,object)
        self.assertTrue(all(isinstance(x,Rational) for x in actual.flat))
        np.testing.assert_array_equal(actual,enumerate_counts(lengths,changes,private))
        self.assertEqual(sum(actual[:,0]),sum(lengths))
        self.assertEqual(sum(actual[:,1]),sum(changes))
        return actual

    def test_exhaustive_short_histories(self):
        for lengths in ((1,),(6,),(3,4),(3,3,2),(0,2,1,3)):
            for changes in product(*(range(n+1) for n in lengths)):
                for private in (True,False):
                    with self.subTest(lengths=lengths,changes=changes,private=private):
                        self.compare(lengths,changes,private)

    def test_conditioning_changes_the_answer(self):
        a = self.compare((2,2),(2,0),True)
        b = self.compare((2,2),(2,0),False)
        np.testing.assert_array_equal(a[:2],[[3,2],[1,0]])
        np.testing.assert_array_equal(b[:2],[[3,Fraction(4,3)],[1,Fraction(2,3)]])
        np.testing.assert_array_equal(b,self.compare((2,2),(1,1),False))
        self.assertFalse(np.array_equal(a,self.compare((2,2),(1,1),True)))

    def test_no_terminal_event_or_extra_exposure(self):
        for private in (True,False):
            empty = self.compare((0,0),(0,0),private)
            self.assertFalse(empty.any())
            changing = self.compare((2,3),(2,3),private)
            np.testing.assert_array_equal(changing[0],[5,5])
            self.assertFalse(changing[1:].any())
            constant = self.compare((75,),(0,),private)
            np.testing.assert_array_equal(constant[:,0],[1,1,1,1,4,8,16,32,11])
            self.assertFalse(constant[:,1].any())

    def test_absorbing_age_group(self):
        for private in (True,False):
            # One event at every possible transition tests every age boundary.
            a = self.compare((71,),(1,),private)
            self.assertEqual(a[-1,1],Fraction(7,71))
            self.compare((66,2),(1,0),private)
            self.compare((66,2),(65,2),private)


if __name__=="__main__":
    unittest.main()
