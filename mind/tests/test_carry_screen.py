import unittest

import numpy as np

from carry import screen
from interleave import mix


class CarryIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(121)
        cls.loss = rng.integers(1,2**59,size=(9,8,2,256),dtype=np.uint64)
        cls.rules = screen.fit((cls.loss,None),7,4)
        cls.y = rng.integers(2,size=175)
        cls.row = screen.record(cls.y)

    def test_columns_and_optima(self):
        a = screen.forecasts(self.row,self.rules)
        self.assertEqual(a.shape,(len(self.y),38))
        self.assertEqual(len(screen.LABELS),45)
        _,q,_,_,_,off,_,grid,totals = self.row
        np.testing.assert_array_equal(a[:,4],q[:,0])
        np.testing.assert_array_equal(a[:,5],q[:,screen.SUB])
        np.testing.assert_array_equal(a[:,6],q[:,screen.ADD])
        np.testing.assert_array_equal(a[:,7:23],q[:,screen.MEMORYLESS])
        np.testing.assert_array_equal(a[:,31],q[:,self.rules[0][0].argmax()])
        np.testing.assert_array_equal(a[:,33],off)
        self.assertEqual(screen.LABELS[34],"adapt")
        np.testing.assert_array_equal(a[:,27],mix.mixture(self.y,q,self.rules[0][0]))
        control = grid[list(screen.CONTROLS)].min()
        target = [int(x)/2**49 for x in (control,grid.min(),totals.min(),grid[0].min())]
        np.testing.assert_array_equal(mix.prices(self.y,a[:,34:]),target)

    def test_complete_causality(self):
        y = self.y.copy()
        y[100:] ^= 1
        a = screen.forecasts(self.row,self.rules)
        b = screen.forecasts(screen.record(y),self.rules)
        np.testing.assert_array_equal(a[:101,:34],b[:101,:34])
        self.assertTrue(np.any(a[101:,:34]!=b[101:,:34]))

    def test_stable_order(self):
        grid = np.ones((256,32),dtype=np.uint64)
        totals = grid[:,0].copy()
        self.assertEqual(screen.best(grid,totals),((0,0),(0,0),0,0))
        grid[1,4] = grid[8,3] = grid[screen.SUB,2] = 0
        self.assertEqual(screen.best(grid,totals),((screen.SUB,2),(1,4),0,0))

    def test_growth(self):
        a = screen.growth(self.loss,1)
        other = self.loss.copy()
        other[1] = 1
        np.testing.assert_array_equal(screen.growth(other,1),a)
        other[:,4:] = 1
        np.testing.assert_array_equal(screen.growth(other,1)[:2],a[:2])
        self.assertFalse(np.array_equal(screen.growth(other,1)[2:],a[2:]))
        self.assertEqual(screen.work()["bank_codes"],2*256*32*(72*1024+18*1600))
