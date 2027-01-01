import unittest

import numpy as np

from causes import screen
from interleave import mix
from span import screen as span


class CausePipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(4507)
        cls.y = rng.integers(2,size=203)
        bins = rng.integers(3,size=(9,8,32,4),dtype=np.int8)
        prices = rng.integers(1,2**61,size=(9,8,32,5),dtype=np.uint64)
        counts = rng.random((9,8,32,4,4))
        graph = rng.integers(1,2**61,size=(9,8,48,5)).astype(object)
        carry = rng.integers(1,2**61,size=(9,8,256),dtype=np.uint64)
        cls.data = ((bins,prices),None,(counts,carry,graph))
        cls.row = screen.record(cls.y)
        cls.rules = screen.fit(cls.data,3,7)
        cls.codes,cls.extra = screen.forecasts(cls.row,cls.rules)

    def test_controls(self):
        counts,carry,graph = self.data[2]
        old = (np.stack((counts,counts),axis=2),None,carry,graph)
        earlier,_ = span.forecasts(span.record(self.y),span.fit(old,3,7))
        self.assertEqual(self.codes.shape,(len(self.y),57))
        self.assertEqual(screen.LABELS[:51],span.LABELS[:51])
        np.testing.assert_array_equal(self.codes[:,:44],earlier[:,:44])
        np.testing.assert_array_equal(self.codes[:,44],earlier[:,4])

    def test_exclusion(self):
        past = self.data[0]
        target = tuple(a.copy() for a in past)
        target[1][3] = 0
        modified = screen.fit((target,None,self.data[2]),3,7)[0]
        np.testing.assert_array_equal(modified[:2],self.rules[0][:2])
        self.assertTrue(np.any(modified[2]!=self.rules[0][2]))
        history = screen.growth(past,3)
        np.testing.assert_array_equal(history,screen.growth(target,3))
        target[1][:,4:] = 0
        np.testing.assert_array_equal(history[:2],screen.growth(target,3)[:2])

    def test_changing_suffix_at_boundary(self):
        y = self.y.copy()
        y[128:] ^= 1
        actual,_ = screen.forecasts(screen.record(y),self.rules)
        np.testing.assert_array_equal(actual[:129,:54],self.codes[:129,:54])
        self.assertTrue(np.any(actual[129:,:54]!=self.codes[129:,:54]))

    def test_ablation_schedules(self):
        indices = self.extra["choices"]
        for i,(k,offset) in enumerate(((0,0),(1,0),(2,0),(0,4),(0,8),(0,12))):
            pieces = [self.row["codes"][:,j,int(x)+offset if x else 0]
                      for j,x in enumerate(indices[k])]
            path = mix.mixture(self.y,np.column_stack(pieces))
            np.testing.assert_array_equal(path,self.codes[:,48+i])

    def test_ceilings(self):
        grid = self.row["grid"]
        self.assertEqual(grid.shape,(9,32))
        self.assertEqual(grid.dtype,np.uint64)
        prices = mix.prices(self.y,self.codes)
        np.testing.assert_array_equal(prices[-3:-1],[int(v)/2**49 for v in (grid[:4].min(),grid[4:].min())])
        self.assertLessEqual(prices[-1],prices[[45,47,48,49,50]].min())
        self.assertEqual(screen.work()["external_prices"],288*1600*57)
