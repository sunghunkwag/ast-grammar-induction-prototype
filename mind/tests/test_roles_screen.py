import unittest

import numpy as np

from roles import screen,tables


class RoleIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(338)
        cls.loss = rng.integers(1,10000,size=(9,8,4,16,64),dtype=np.uint64)
        cls.rules = screen.fit((cls.loss,None),1,7)
        cls.y = rng.integers(2,size=550)
        cls.delayed = rng.integers(1,65536,size=len(cls.y))

    @staticmethod
    def record(y):
        q,cells,lags,suffix = screen.bank(y)
        private = tables.private(tables.block_costs(y,q[0]),cells[0])
        return (y,q,cells,lags,suffix,private)

    def test_group_order(self):
        record = self.record(self.y)
        paths,actions = screen.forecasts(record,self.rules,self.delayed)
        self.assertEqual(actions.shape,(14,5))
        self.assertEqual(paths.shape,(550,44))
        self.assertEqual(len(screen.LABELS),51)
        np.testing.assert_array_equal(paths[:,:8:2],record[4])
        np.testing.assert_array_equal(paths[:,8:22:2],record[1][0][:,[0,1,3,7,15,31,63]])
        np.testing.assert_array_equal(paths[:,1:38:2],(paths[:,:38:2]+self.delayed[:,None]+1)//2)
        for j,b in enumerate((0,1,2,0,0,0,3,0)):
            chosen = actions[j]
            control = self.rules[j-1,record[2][b]] if j else record[5]
            np.testing.assert_array_equal(chosen,control)
            t = np.arange(550)
            np.testing.assert_array_equal(paths[:,22+2*j],record[1][b,t,chosen[t//128]])
        for j in range(6):
            codes = record[1][0,t,actions[8+j,t//128]]
            if j%2:
                codes = (codes+self.delayed+1)//2
            np.testing.assert_array_equal(paths[:,38+j],codes)

    def test_history(self):
        a = screen.growth(self.loss,7)
        x = self.loss.copy()
        x[7] *= 10
        np.testing.assert_array_equal(a,screen.growth(x,7))
        x[:,6:,:,:,0] = 10000000
        x[:,6:,:,:,3] = 1
        np.testing.assert_array_equal(a[:3],screen.growth(x,7)[:3])

    def test_causal(self):
        y = self.y.copy()
        y[256:] ^= 1
        def run(z):
            return screen.forecasts(self.record(z),self.rules,self.delayed)
        a,u = run(y)
        b,v = run(self.y)
        np.testing.assert_array_equal(a[:257,:38],b[:257,:38])
        np.testing.assert_array_equal(u[:8,:3],v[:8,:3])
        self.assertTrue(np.any(a[257:,:38]!=b[257:,:38]))

    def test_growth_work(self):
        w = screen.work()
        self.assertEqual(w["bank_codes"],(1024*72+1600*18)*64*4)
        self.assertEqual(w["path_prices"],288*44*1600)
