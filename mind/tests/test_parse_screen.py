"""End-to-end agreement on bounded, artificial bit histories only."""
import unittest

import numpy as np

from parse import screen,verify,direct
from judge import parse


def history():
    r = np.random.default_rng(9284)
    counts = r.integers(0,1<<20,(9,8,4,2,16))
    counts[...,parse.seed()==0] = 0
    return counts


class Agreement(unittest.TestCase):
    def test_fits(self):
        counts = history()
        laws,controls = screen.fits(counts,2)
        for a,b in zip((laws,controls),verify.refit(counts,2),strict=True):
            np.testing.assert_array_equal(a,b)
        self.assertEqual(controls.shape,(9,5,4,2,16))
        counts[2] = 0
        altered,new = screen.fits(counts,2)
        np.testing.assert_array_equal(controls,new)
        np.testing.assert_array_equal(laws[:-1],altered[:-1])
        self.assertFalse(np.array_equal(laws[-1],altered[-1]))
        counts[3,4] = 0
        after,_ = screen.fits(counts,2)
        np.testing.assert_array_equal(altered[[not m&16 for m in screen.SUBSETS]],
                                      after[[not m&16 for m in screen.SUBSETS]])
        self.assertFalse(np.array_equal(after[4],altered[4]))

    def test_exact(self):
        y = np.random.default_rng(391).integers(0,2,192,dtype=np.uint8)
        for method in ("seed","terminals","counts","replay"):
            args = () if method=="seed" else (y,)
            np.testing.assert_array_equal(getattr(parse,method)(*args),getattr(direct,method)(*args))
        laws,controls = screen.fits(history(),1)
        bank = np.concatenate([laws[:3],controls[2]])
        for a,b in zip(parse.members(y,bank,True),direct.members(y,bank,True),strict=True):
            np.testing.assert_array_equal(a,b)
        np.testing.assert_array_equal(parse.members(y,bank)[:,0],direct.wake(y,bank[0],at=85))

    def test_cost(self):
        work = screen.work()
        self.assertEqual(work["recipient_predictions"]+work["retention_predictions"],4746240)
        self.assertEqual(work["forecast_roots"],(185+55-10)*9*50+1260*32)
        self.assertEqual(work["inside_production_slots"],160*(work["forecast_roots"]+3204))
        fake = np.full((50,2),1<<248,dtype=object)
        self.assertEqual(len(set(screen.likelihood_tags(fake))),1)
        fake[4,1] += 1
        self.assertEqual(len(set(screen.likelihood_tags(fake))),2)
        fake[0,0] = 1<<249
        with self.assertRaises(ValueError):
            screen.likelihood_tags(fake)
