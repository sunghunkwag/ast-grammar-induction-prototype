"""Synthetic donor exclusion, causal block timing and posterior equivalence."""
import unittest

import numpy as np

from lift import direct,screen,mixture_check,verify
from judge import lift


def prices():
    return np.random.default_rng(531).integers(1,100000,(9,8,3,36))


class Pipeline(unittest.TestCase):
    def test_fit(self):
        data = prices()
        laws,other = screen.fits(data,1)
        for v,w in zip((laws,other),verify.refit(data,1),strict=True):
            np.testing.assert_array_equal(v,w)
        self.assertEqual(other.shape,(9,5,3))
        data[1] = 10
        newer,again = screen.fits(data,1)
        np.testing.assert_array_equal(newer[:-1],laws[:-1])
        np.testing.assert_array_equal(again,other)
        np.testing.assert_array_equal(newer[-1],[0]*3)
        data[5,6] = 1000000
        data[5,6,np.arange(3),(newer[6]+1)%36] = 0
        last,_ = screen.fits(data,1)
        mask = [(m&64)==0 for m in screen.SUBSETS]
        np.testing.assert_array_equal(last[mask],newer[mask])
        self.assertFalse(np.array_equal(last[6],newer[6]))

    def test_choices(self):
        rng = np.random.default_rng(991)
        y = rng.integers(0,2,153,dtype=np.uint8)
        q = rng.integers(128,65409,(len(y),3,36),dtype=np.int32)
        r = screen.replay(y,q)
        np.testing.assert_array_equal(r,mixture_check.replay(y,q))
        np.testing.assert_array_equal(screen.mix3(y,r),mixture_check.posterior(y,r,at=63))
        a = screen.controls(y,q)
        np.testing.assert_array_equal(a,screen.controls(y,q,direct))
        flipped = y.copy()
        flipped[65:] ^= 1
        np.testing.assert_array_equal(a[:66],screen.controls(flipped,q)[:66])
        with self.assertRaises(ValueError):
            mixture_check.check_uniform(y,q.reshape(len(y),108),np.zeros(len(y),np.int64))
        verify.check_blend(y,np.column_stack((y,a,screen.blend(y,a))))

    def test_agreement(self):
        y = np.random.default_rng(143).integers(0,2,83,dtype=np.uint8)
        for cross in (False,True):
            q = lift.bank(y,cross)
            np.testing.assert_array_equal(q,direct.bank(y,cross))
            for j,w in enumerate((2,3,4)):
                np.testing.assert_array_equal(lift.coordinates(y,w),direct.coordinates(y,w))
        np.testing.assert_array_equal(lift.train(y),direct.train(y))
        laws,_ = screen.fits(prices(),3)
        selected = laws[[0,0,1,2,0]]
        regular = lift.bank(y)
        out = screen.members(y,regular,selected)
        for k,rule in enumerate(selected):
            cols = np.column_stack([regular[:,i,r] for i,r in enumerate(rule)])
            np.testing.assert_array_equal(out[:,k],mixture_check.posterior(y,cols))

    def test_prices(self):
        w = screen.work()
        self.assertEqual(w["recipient_predictions"]+w["retention_predictions"],4746240)
        self.assertEqual(w["historical_program_ticks"],72*1024*108)
        self.assertEqual(w["recipient_program_ticks_both_pairings"],2*18*1600*108)
