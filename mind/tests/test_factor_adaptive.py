"""Independent synthetic checks of the two-stage wire bounds."""
from fractions import Fraction
import unittest

import numpy as np

from factor import adaptive as a,diagnostic,screen
from judge import factor as net
from judge.cycle import LOSS


class Adaptation(unittest.TestCase):
    def test_control_paths_and_partial_groups(self):
        y = np.random.default_rng(44).integers(0,2,1600,dtype=np.uint8)
        price = a.measure(y)["prices"]
        q = net.controls(y)
        # Joint uses a different counting rule and is outside the relaxation.
        costs = LOSS[np.where(y[:,None,None],q,65536-q)].sum(axis=0)
        self.assertTrue((costs[[0,1,2,4]]>=price[:,1]).all())
        actual = screen.issue(y,q,True)
        paid = LOSS[np.where(y[:,None],actual,65536-actual)].sum(axis=0)
        self.assertTrue((paid[[0,1,2,4]]>=a.adjusted(price[:,1].min())[0]).all())
        obs = dict(costs=np.full((16,9,2,351,3),1800.),trace=np.full((9,136,3),1800.))
        refs = np.stack([diagnostic.bounds(y)]*9)
        prices = np.stack([price]*9)
        analysis = a.analyze(prices,obs,refs)
        text = a.render(dict(prices=prices.tolist(),analysis=analysis,cpu_s=1.,elapsed_s=1.))
        self.assertIn("24,723",text)
        prices[0,0,0] += 2
        with self.assertRaises(ValueError):
            a.analyze(prices,obs,refs)

    def test_convexity_corrections(self):
        y = np.linspace(0,16,4097)
        for tol,slope in ((1,1/16),(0.5,3/80)):
            self.assertTrue((np.log2(1+tol*np.exp2(y-16))<slope*y+1/32768).all())
        self.assertEqual(a.adjusted(1600)[1]-a.adjusted(1600)[0],Fraction(40))

    def test_raw_integer_floors(self):
        for w in range(2,9):
            for x in (1,32**w,63**w):
                row = np.full(1600//w,x,np.int64)
                self.assertEqual(a.floors(row,w),a.product.floors(row,w))
        with self.assertRaises(ValueError):
            a.floors(np.array([64**8]),8)
