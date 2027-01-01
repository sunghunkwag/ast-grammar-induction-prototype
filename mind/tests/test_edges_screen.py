import unittest

import numpy as np

from carry import screen as earlier
from edges import screen
from interleave import mix


class GraphIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(2084)
        cls.y = rng.integers(2,size=230)
        cls.training = rng.integers(1,2**61,size=(9,8,48,5)).astype(object)
        cls.historical = rng.integers(1,2**61,size=(9,8,2,256),dtype=np.uint64)
        cls.rules = screen.fit((cls.training,None,cls.historical[:,:,0]),3,1)
        cls.row = screen.record(cls.y)
        cls.pred,cls.extra = screen.forecasts(cls.row,cls.rules)

    def test_unchanged_first_menu(self):
        rules = earlier.fit((self.historical,None),3,1)
        prev = earlier.forecasts(earlier.record(self.y),rules)
        self.assertEqual(screen.LABELS[:35],earlier.LABELS[:35])
        self.assertEqual(self.pred.shape,(len(self.y),42))
        np.testing.assert_array_equal(self.pred[:,:28],prev[:,:28])
        np.testing.assert_array_equal(self.pred[:,28],prev[:,4])

    def test_causal_pipeline_even_at_boundary(self):
        y = self.y.copy()
        y[128:] ^= 1
        other,_ = screen.forecasts(screen.record(y),self.rules)
        np.testing.assert_array_equal(other[:129,:40],self.pred[:129,:40])
        self.assertTrue(np.any(other[129:,:40]!=self.pred[129:,:40]))

    def test_table_and_displacement(self):
        for col,j in enumerate([0,1,2,0],36):
            row = self.row
            q = row["rotated" if col==39 else "actions"]
            indices = self.rules[0][j][row["cells"]]
            w = q[np.arange(len(self.y))[:,None],np.arange(32),indices]
            np.testing.assert_array_equal(self.pred[:,col],mix.mixture(self.y,w))
        np.testing.assert_array_equal(self.extra["usage"].sum(axis=1),len(self.y)*32)
        s = self.extra["structure"]
        np.testing.assert_array_equal(s[:,1],s[:,2:].sum(axis=1))
        self.assertGreater(s[:,1].min(),0)

    def test_source_and_history_exclusion(self):
        changed = self.training.copy()
        changed[3] = 0
        before,after = [screen.policies(a,3,1) for a in (self.training,changed)]
        np.testing.assert_array_equal(before[:2],after[:2])
        self.assertTrue(np.any(before[2]!=after[2]))
        np.testing.assert_array_equal(screen.growth(self.training,3),screen.growth(changed,3))
        changed[:,4:] = 0
        np.testing.assert_array_equal(screen.growth(self.training,3)[:2],screen.growth(changed,3)[:2])
        self.assertFalse(np.array_equal(screen.growth(self.training,3)[2:],screen.growth(changed,3)[2:]))
        repeated = screen.policies(changed,3,9)
        np.testing.assert_array_equal(before[0],repeated[0])
        self.assertFalse(np.array_equal(before[1],repeated[1]))

    def test_grid_and_sum_precision(self):
        grid = self.row["grid"]
        expected = grid[:,:7].min(),grid[:,7].min()
        np.testing.assert_array_equal(mix.prices(self.y,self.pred[:,-2:]),
                                      [int(x)/screen._UNIT for x in expected])
        np.testing.assert_array_equal(self.row["prices"].sum(axis=1),grid[:,:5])
        wide = self.training*123456789
        np.testing.assert_array_equal(screen.unpack(screen.pack(wide)),wide)
        with self.assertRaises(ValueError):
            screen.pack([-1])
        with self.assertRaises(ValueError):
            screen.unpack(np.array([1,2**60],dtype=np.uint64))

    def test_usage_changes_at_a_fixed_node(self):
        lags = np.ones((8,32,2),dtype=int)
        lags[:,:,1] = 2
        ids = np.zeros((8,32),dtype=int)
        ids[2,0],ids[4,0] = 3,2
        counts,moves = screen.usage(ids,lags)
        np.testing.assert_array_equal(counts,[254,0,1,1,0])
        self.assertEqual(moves,[1,3,1,1,1])
        self.assertLess(screen.work()["valid_edges"],screen.work()["padded_edges"])
