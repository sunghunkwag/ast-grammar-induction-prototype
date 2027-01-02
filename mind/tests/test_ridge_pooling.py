import unittest
import numpy as np

from ridge import capacity,pooling
from test_ridge_verify import blank


class Pooling(unittest.TestCase):
    def test_fits(self):
        a = blank()
        fees = a["training"]
        fees[4,:,0,3] -= 2**20
        fees[4,:,1,3] += 2**20
        out = pooling.fit(fees,4)
        self.assertEqual(out.shape,(8,4,152))
        self.assertTrue((out[:,:2]==0).all())
        self.assertTrue((out[:,2,0]==3).all())
        self.assertTrue((out[:,3,0]==0).all())
        self.assertTrue((pooling.fit(fees,2)[:,0,0]==0).all())
        fees[4,:,0,3] -= 2**20
        self.assertTrue((pooling.fit(fees,2)[:,0,0]==3).all())
        self.assertTrue((pooling.fit(fees,4)[:,3,:2]==3).all())

    def test_windows_and_prices(self):
        grid,_ = capacity.measure(np.zeros(1600),np.full((1600,16,17),32768))
        x = dict(grid=np.stack([grid]*9),widths=np.arange(72).reshape(9,8)%16+2,
                 width_price=np.full((9,8,13),1600.))
        a = blank()
        c = pooling.prices(a,x)
        self.assertTrue((c[0]==c[1]*16).all())
        self.assertTrue((c[1]==np.array([200,600,800])*capacity.S).all())
        self.assertFalse(pooling.criterion(pooling.effects(c)))
        r = pooling.render(dict(units=c.tolist(),cpu_s=5.,elapsed_s=5.,passed=False))
        self.assertIn("missed",r)
        x["width_price"][1,0,10] -= 1.
        with self.assertRaisesRegex(ValueError,"Mismatched"):
            pooling.prices(a,x)

    def test_signs_and_omission(self):
        costs = np.full((2,9,8,4,3),50,dtype=np.int64)
        costs[:,:,:,1,:] -= 5
        costs[:,:,:,3,:] -= 2
        diff = pooling.effects(costs)
        np.testing.assert_array_equal(diff[0,0,0,-1],[15,6,9,0,9])
        self.assertTrue(pooling.criterion(diff))
        costs[1,1:,:,1,2] += 3
        diff = pooling.effects(costs)
        self.assertGreater(diff[1,:,:,2,2].sum(),0)
        self.assertFalse(pooling.criterion(diff))
