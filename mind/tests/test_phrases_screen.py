import unittest

import numpy as np

from judge.pooling import wire
from phrases import screen


class PhraseIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(92)
        cls.loss = rng.uniform(100,1000,(9,8,64))
        cls.weights = screen.fit((cls.loss,None),1,8)
        cls.y = rng.integers(2,size=340)
        cls.delayed = rng.integers(1,65536,size=len(cls.y))

    def test_forecasts(self):
        record = (self.y,*screen.bank(self.y))
        paths = screen.forecasts(record,self.weights,self.delayed)
        self.assertEqual(paths.shape,(340,162))
        self.assertEqual(len(screen.LABELS),169)
        np.testing.assert_array_equal(paths[:,34::2],wire(record[1]))
        np.testing.assert_array_equal(paths[:,35::2],wire(.5*(record[1]+self.delayed[:,None]/65536)))
        for pos,k in enumerate([*screen.FIXED,self.weights[0].argmax()]):
            j = 8+pos*2 if pos<4 else 28
            np.testing.assert_array_equal(paths[:,j:j+2],paths[:,34+2*k:36+2*k])

    def test_disclosure(self):
        def q(y):
            return screen.forecasts((y,*screen.bank(y)),self.weights,self.delayed)
        other = self.y.copy()
        other[147:] ^= 1
        a,b = q(self.y),q(other)
        np.testing.assert_array_equal(a[:148],b[:148])
        self.assertTrue(np.any(a[148:]!=b[148:]))

    def test_history_exclusions(self):
        a = screen.growth(self.loss,3)
        x = self.loss.copy()
        x[3] *= 2
        np.testing.assert_array_equal(a,screen.growth(x,3))
        x[:,4:] *= 2
        b = screen.growth(x,3)
        np.testing.assert_array_equal(a[:2],b[:2])
        self.assertFalse(np.array_equal(a[2:],b[2:]))

    def test_work(self):
        work = screen.work()
        self.assertEqual(work["parser_ticks"],6561792)
        self.assertEqual(work["mask_prices"]+work["group_prices"],288*1600*162)
