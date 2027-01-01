import unittest

import numpy as np

from roles import alignment


class AlignedRemovals(unittest.TestCase):
    def test_panel(self):
        x = np.random.default_rng(90).integers(0,1<<60,size=(9,8,9,16,64),dtype=np.uint64)
        rules = alignment.fit(x)
        for w,j,b,c in [(1,2,4,5),(0,3,8,15),(8,4,1,0)]:
            costs = [sum(int(x[k,j,b,c,m]) for k in range(9) if k!=w) for m in range(64)]
            self.assertEqual(rules[j,w,b,c],costs.index(min(costs)))
        x[0] = 0
        other = alignment.fit(x)
        np.testing.assert_array_equal(rules[:,0],other[:,0])

    def test_positions_only_and_changes(self):
        rng = np.random.default_rng(85)
        table = rng.integers(0,64,(9,16),dtype=np.uint8)
        cells = rng.integers(0,16,(9,3))
        q = rng.integers(1,65536,(9,290,64))
        forecast = alignment.forecasts(q,table,cells)
        self.assertEqual(forecast.shape,(290,25))
        for t in (0,126,128,199,290-1):
            j = t//128
            base = table[0,cells[0,j]]
            self.assertEqual(forecast[t,0],q[0,t,base])
            for r in range(8):
                k = r+1
                masks = (base,table[0,cells[k,j]],table[k,cells[k,j]])
                for mode,m in enumerate(masks):
                    self.assertEqual(forecast[t,1+8*mode+r],q[k,t,m])

    def test_work(self):
        w = alignment.work()
        self.assertEqual(w["prices"],8*9*25*1600)
        self.assertEqual(w["original_paths"],16*9*2)
        self.assertEqual(w["fit_prices"],72*9*1024*64)
