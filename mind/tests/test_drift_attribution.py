"""Post hoc decomposition on synthetic prices and forecasts."""
import unittest

import numpy as np

from drift import attribution as a
from judge.drift import GRID


class Attribution(unittest.TestCase):
    def test_substitutions(self):
        laws = np.tile(GRID[0],(136,1))
        laws[-1] = GRID[-1]
        v = a.hybrids(laws).reshape(8,8,3)
        np.testing.assert_array_equal(v[0,0],GRID[0])
        np.testing.assert_array_equal(v[7,7],GRID[-1])
        np.testing.assert_array_equal(v[1,5],GRID[0]+[1536,0,1536])
        p,t = a.measure(np.arange(93)%2,laws)
        np.testing.assert_array_equal(p[0],p[-1])
        np.testing.assert_array_equal(t[0],t[-1])

    def test_exact_shares_and_interaction(self):
        # The third coordinate participates only in a three-way interaction.
        saving = [6*(i&1)-2*((i>>1)&1)+3*(i==7) for i in range(8)]
        prices = np.tile([200.,800.,1600.],(9,8,8,1))
        prices[:,:,:,2] -= saving
        u = a.allocation(prices)
        self.assertEqual((u[0,0,:,-1]//(6*a.UNIT)).tolist(),[7,7,-1,1,6,-2,0])
        self.assertEqual(a.criteria(u),dict(dominant=[True,False,False],foreign=[False,True,False]))

    def test_all_omissions_and_strict_signs(self):
        u = np.zeros((9,8,7,4),dtype=object)
        u[0,:,0,:] = 4
        u[0,:,1,:] = 6
        u[0,:,2,:] = -2
        self.assertFalse(any(a.criteria(u)["dominant"]))
        self.assertFalse(any(a.criteria(u)["foreign"]))
        u[:,:,0,:] = 4
        u[:,:,1,:] = 2
        u[:,:,2,:] = 1
        u[:,:,3,:] = 1
        self.assertFalse(any(a.criteria(u)["dominant"]))

    def test_display_divides_by_the_full_integer_scale(self):
        values = np.zeros((9,8,7,4),dtype=object)
        values[:,:,0] = [6*a.UNIT*k for k in (25,100,300,425)]
        msg = a.render(dict(cpu_s=1.,elapsed_s=1.,analysis=a.criteria(values)),values)
        self.assertIn("| All parameters | 1–25 | +1.0000000 |",msg)
        self.assertIn("| All parameters | 1–200 | +2.1250000 |",msg)
