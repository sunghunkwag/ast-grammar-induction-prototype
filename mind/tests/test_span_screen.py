import unittest

import numpy as np

from span import screen
from edges import screen as graph
from interleave import mix


class SpanPipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(3452)
        cls.y = rng.integers(2,size=203)
        train = rng.random((9,8,2,32,4,4))
        graph_prices = rng.integers(1,2**61,size=(9,8,48,5)).astype(object)
        prior_prices = rng.integers(1,2**61,size=(9,8,256),dtype=np.uint64)
        cls.data = (train,None,prior_prices,graph_prices)
        cls.row = screen.record(cls.y)
        cls.rules = screen.fit(cls.data,4,5)
        cls.codes,cls.extra = screen.forecasts(cls.row,cls.rules)

    def test_prior_menu_unchanged(self):
        train,_,carry,old = self.data
        policies = graph.fit((old,None,carry),4,5)
        earlier,_ = graph.forecasts(graph.record(self.y),policies)
        self.assertEqual(self.codes.shape,(len(self.y),52))
        self.assertEqual(screen.LABELS[:44],graph.LABELS[:44])
        np.testing.assert_array_equal(self.codes[:,:37],earlier[:,:37])

    def test_every_eligible_path_invariant_through_changed_tick(self):
        y = self.y.copy()
        y[122:] ^= 1
        other,_ = screen.forecasts(screen.record(y),self.rules)
        np.testing.assert_array_equal(self.codes[:123,:50],other[:123,:50])
        self.assertTrue(np.any(other[123:,:50]!=self.codes[123:,:50]))

    def test_historical_exclusion(self):
        x = self.data[0].copy()
        x[4] = 0
        old = self.rules[0]
        new = screen.matrices(x,4,5)
        np.testing.assert_array_equal(new[[0,1,2,4]],old[[0,1,2,4]])
        self.assertTrue(np.any(new[3]!=old[3]))
        np.testing.assert_array_equal(screen.growth(x,4),screen.growth(self.data[0],4))
        x[:,4:] = 0
        np.testing.assert_array_equal(screen.growth(x,4)[:2],screen.growth(self.data[0],4)[:2])
        self.assertTrue(np.any(screen.growth(x,4)[2:]!=screen.growth(self.data[0],4)[2:]))
        repeated = screen.matrices(self.data[0],4,13)
        np.testing.assert_array_equal(repeated[[0,1,3,4]],old[[0,1,3,4]])

    def test_matrix_identity_and_strength(self):
        raw,random = self.row["detail"]
        matrices = self.rules[0]
        np.testing.assert_array_equal(screen.transfer(raw,matrices[1],0),self.row["fixed"][0])
        self.assertEqual(len(self.row["fixed"]),5)
        for j in range(5):
            p = screen.transfer(raw if j!=4 else random,matrices[j])
            np.testing.assert_array_equal(self.codes[:,42+j],mix.mixture(self.y,p))
        for i,a in enumerate(screen.STRENGTHS):
            path = screen.transfer(raw,matrices[1],a)
            np.testing.assert_array_equal(self.codes[:,47+i],mix.mixture(self.y,path))

    def test_exact_best_widths(self):
        grid = self.extra["grid"]
        self.assertEqual(grid.shape,(10,32))
        self.assertEqual(grid.dtype,np.uint64)
        prices = mix.prices(self.y,self.codes[:,-2:])
        np.testing.assert_array_equal(prices,[int(x)/2**49 for x in (grid[:6].min(),grid[6:].min())])
        for i in range(5):
            np.testing.assert_array_equal(mix.prices(self.y,self.row["fixed"][i]),grid[i]/float(2**49))
        self.assertEqual(screen.work()["grid_prices"],288*1600*32*10)
