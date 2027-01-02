"""Synthetic checks for pricing the Feature training proxy and deployed mixture."""
import unittest

import numpy as np

from featurefit import objective


def forecasts():
    y = np.arange(1600,dtype=np.int64)%2
    bank = np.full((1600,2,16),32768,dtype=np.int32)
    mixed = np.full((1600,2),32768,dtype=np.int64)
    return y,bank,mixed


def costs():
    # Columns are matched, full, first 25, middle 75 and last 100 bytes.
    return np.full((9,18,17,5),[768.,1600.,200.,600.,800.])


def contrasts():
    s = np.zeros((9,3,5))
    s[:,0,:2] = 1.
    s[:,2,:2] = -1.
    return s


class FeatureObjective(unittest.TestCase):
    def test_wire_boundaries_and_outcome_direction(self):
        y,bank,mixed = forecasts()
        # Giving the observed symbol probability 1/128 adds exactly six bits.
        ticks = [0,199,200,255,256,799,800,1023,1024,1599]
        bank[ticks,0,15] = np.where(y[ticks],512,65024)
        # The mixed column has its own prices, unrelated to the width mean.
        mixed[:,1] = np.where(y,16384,49152)
        actual = objective.summarize(y,bank,mixed)
        self.assertEqual(actual.shape,(2,17,5))
        self.assertEqual(actual.dtype,np.float64)
        expected = costs()[0,:2]
        expected[0,15] += 6*np.array([4,10,2,4,4])
        expected[1,16] *= 2
        np.testing.assert_allclose(actual,expected,rtol=0,atol=1e-10)

    def test_reject_malformed_stream_and_wire_codes(self):
        y,bank,mixed = forecasts()
        for args in ((y[:-1],bank,mixed),(y[:,None],bank,mixed),
                     (y,bank[:-1],mixed),(y,bank[:,:,:15],mixed),
                     (y,bank,mixed[:,:1]),(y,bank,mixed[:,0]),
                     (y,bank.astype(float),mixed),(y,bank,mixed.astype(float))):
            with self.assertRaises((ValueError,TypeError)):
                objective.summarize(*args)
        for slot,value in ((0,2),(0,-1),(1,511),(1,65025),(2,511),(2,65025)):
            args = forecasts()
            args[slot].flat[-1] = value
            with self.assertRaises((ValueError,TypeError)):
                objective.summarize(*args)

    def test_map_specific_best_full_width_carries_through_ties(self):
        c = costs()
        # Width 5 wins a tie with width 17 despite its much worse first window.
        c[3,8,3] = [740,1400,225,525,650]
        c[3,8,15] = [730,1400,175,550,675]
        # The mixture is cheaper than any single width. It must stay separate.
        c[3,8,16] = [610,1300,150,500,650]
        c[8,17,14] = [724,1500,200,550,750]
        rates = objective.metrics(c)
        self.assertEqual(rates.shape,(9,18,3,5))
        self.assertEqual(rates.dtype,np.float64)
        scale = np.array([96,200,25,75,100])
        np.testing.assert_allclose(rates[:,:,0],c[:,:,:16].mean(axis=2)/scale)
        np.testing.assert_allclose(rates[:,:,2],c[:,:,16]/scale)
        np.testing.assert_allclose(rates[3,8,1],c[3,8,3]/scale)
        np.testing.assert_allclose(rates[8,17,1],c[8,17,14]/scale)
        np.testing.assert_allclose(rates[0,0],8.)

    def test_reversal_ignores_hindsight_and_disjoint_windows(self):
        s = contrasts()
        s[:,1,:] = 1e3
        s[:,0,2:] = -2.
        s[:,2,2:] = 2.
        self.assertEqual(tuple(objective.reversal(s)),(True,True))
        s[:,1,:] *= -1
        s[:,0,0] = -1.
        self.assertEqual(tuple(objective.reversal(s)),(False,True))
        s[:,0,0] = 1.
        s[:,2,1] = 0.
        self.assertEqual(tuple(objective.reversal(s)),(True,False))

    def test_single_home_omissions_are_strict_and_independent(self):
        for home in range(9):
            for method,sign in ((0,1.),(2,-1.)):
                for window in (0,1):
                    s = contrasts()
                    # Pooled signs hold, but excluding one home gives an exact tie.
                    s[:,method,window] = 0.
                    s[home,method,window] = sign
                    expected = (window!=0,window!=1)
                    self.assertEqual(tuple(objective.reversal(s)),expected)
                    # The omitted mean now has the wrong sign. Pooled still passes.
                    s[(home+1)%9,method,window] = -.5*sign
                    self.assertEqual(tuple(objective.reversal(s)),expected)
