"""Accounting checks with known width winners and altered later evidence."""
import unittest

import numpy as np

from featurefit import decompose


def uniform():
    return np.full((9,18,17,5),[768.,1600.,200.,600.,800.])


class Accounting(unittest.TestCase):
    def test_exact_tie(self):
        c = uniform()
        k,m,gap = decompose.terms(c)
        self.assertTrue((k==2).all() and (m==2).all())
        self.assertFalse(gap.any())
        self.assertEqual(decompose.accounting(c),(0.,0.))

    def test_cost_identity(self):
        c = uniform()
        c[1,4,0,1] += 10
        c[1,4,1,1] -= 5
        c[1,4,16,1] -= 1
        _,m,gap = decompose.terms(c)
        self.assertEqual(m[1,4],3)
        np.testing.assert_allclose(gap[1,4,1:],np.array([-10,15,-4,1])/200)

    def test_earlier_choice(self):
        c = uniform()
        c[7,1,2,2] = 180
        c[7,16,3,2] = 150
        c[7,1,2,3] -= 7
        c[7,1,3,3] += 6
        c[7,16,3,3] -= 10
        expected = [-16,7,-3,0]
        np.testing.assert_array_equal(decompose.prefix(c)[7,1,:,3],expected)
        c[7,1,7,:2] = 200
        c[7,16,4,4] = 100
        np.testing.assert_array_equal(decompose.prefix(c)[7,1,:,3],expected)
