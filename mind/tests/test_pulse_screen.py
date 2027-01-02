"""End-to-end donor exclusion, cross-implementation and online mixture checks."""
import unittest

import numpy as np

from pulse import direct,screen,mixture_check,verify
from judge import pulse


def prices():
    rng = np.random.default_rng(531)
    return np.stack([pulse.train(rng.integers(0,2,1024,dtype=np.uint8))
                     for _ in range(72)]).reshape(9,8,3,2,6,16)


class Pipeline(unittest.TestCase):
    def test_fit(self):
        data = prices()
        laws,other = screen.fits(data,1)
        for v,w in zip((laws,other),verify.refit(data,1),strict=True):
            np.testing.assert_array_equal(v,w)
        self.assertEqual(other.shape,(9,5,3,2,5,16))
        data[1] = pulse.train(np.zeros(1024,np.uint8))
        newer,again = screen.fits(data,1)
        np.testing.assert_array_equal(newer[:-1],laws[:-1])
        np.testing.assert_array_equal(again,other)
        self.assertFalse(np.array_equal(newer[-1],laws[-1]))
        data[5,6] = data[1,0]
        last,_ = screen.fits(data,1)
        mask = [(m&64)==0 for m in screen.SUBSETS]
        np.testing.assert_array_equal(last[mask],newer[mask])
        self.assertFalse(np.array_equal(last[6],newer[6]))

    def test_controls(self):
        rng = np.random.default_rng(991)
        y = rng.integers(0,2,153,dtype=np.uint8)
        q = rng.integers(1024,64513,(len(y),3),dtype=np.int32)
        np.testing.assert_array_equal(screen.mix3(y,q),mixture_check.posterior(y,q,at=63))
        a = screen.combine(y,pulse.controls(y),pulse)
        np.testing.assert_array_equal(a,screen.combine(y,direct.controls(y),direct))
        flipped = y.copy()
        flipped[65:] ^= 1
        np.testing.assert_array_equal(a[:66],screen.combine(flipped,pulse.controls(flipped),pulse)[:66])
        verify.check_blend(y,np.column_stack((y,a,screen.blend(y,a))))
        q[35,0] = 1
        with self.assertRaises(ValueError):
            screen.combine(y,q[:,None],pulse)

    def test_agreement(self):
        y = np.random.default_rng(143).integers(0,2,83,dtype=np.uint8)
        np.testing.assert_array_equal(pulse.train(y),direct.train(y))
        laws,other = screen.fits(prices(),3)
        selected = laws[[0,0,1,2,0]]
        for mode,batch in zip(screen.MODES[7:],[selected,*other.transpose(1,0,2,3,4,5)],strict=True):
            a = pulse.members(y,batch,mode)
            np.testing.assert_array_equal(a,direct.members(y,batch,mode))
            np.testing.assert_array_equal(screen.combine(y,a,pulse),screen.combine(y,a,direct))
            np.testing.assert_array_equal(a[:38],direct.members(y[:38],batch,mode))

    def test_prices(self):
        w = screen.work()
        self.assertEqual(w["recipient_predictions"]+w["retention_predictions"],4746240)
        self.assertEqual(w["historical_width_blocks"],72*(128+85+64))
        self.assertEqual(w["recipient_width_predictions"],(2160-18)*1600*3)
