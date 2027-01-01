from math import floor,fsum,log2
import unittest

import numpy as np

from phrases.mixture import initial_weights,posterior,prices,prior


class PhraseMixture(unittest.TestCase):
    def test_segment_prices_and_chronology(self):
        rng = np.random.default_rng(10)
        y = rng.integers(2,size=75)
        p = rng.random((len(y),64))
        p[0,:4] = [0.,1.,.5+.5/65536,.25-.5/65536]
        w = rng.dirichlet(np.ones(64))
        expected = []
        loss = []
        current = w.copy()
        for bit,row in zip(y,p,strict=True):
            expected.append(current.copy())
            q = np.array([min(65535,max(1,floor(x*65536+.5))) for x in row])
            probability = (q if bit else 65536-q)/65536
            loss.append([16-log2(x*65536) for x in probability])
            current *= probability
            current /= current.sum()
        np.testing.assert_allclose(posterior(y,p,w),expected,atol=1e-13,rtol=1e-12)
        np.testing.assert_array_equal(prices(y,p),[fsum(col) for col in zip(*loss)])
        a = posterior(y,p,w)
        y[34:] ^= 1
        p[34:] = .5
        np.testing.assert_array_equal(posterior(y,p,w)[:35],a[:35])

    def test_empty_support_for_some_rules_and_recovery(self):
        w = np.zeros(64)
        w[:2] = .5
        p = np.full((1600,64),.5)
        p[:,0] = .75
        p[:,1] = .25
        y = np.arange(len(p))>=700
        result = posterior(y,p,w)
        self.assertEqual(result[700,0],0.)
        np.testing.assert_allclose(result[1400,:2],w[:2],atol=1e-10)
        self.assertGreater(result[-1,0],.9999)
        self.assertTrue((result[:,2:]==0).all())
        np.testing.assert_allclose(result.sum(axis=1),1.)
        np.testing.assert_array_equal(posterior(y[:1],p[:1],w),w[None,:])

    def test_panel_and_repeats(self):
        rng = np.random.default_rng(44)
        data = rng.integers(500,1200,size=(9,8,64))
        for seed in range(1,17):
            w = seed%9
            foreign,shuffle,local = initial_weights(data,w,seed)
            donor = np.stack([data[j,(seed-1)%8] for j in range(9) if j!=w])
            for observed,rows in ((foreign,donor),(local,data[w])):
                expected = 2.**(-rows.sum(axis=0)/128.)
                np.testing.assert_allclose(observed,expected/expected.sum(),rtol=1e-14)
            order = np.random.Generator(np.random.PCG64(seed)).permutation(64)
            np.testing.assert_array_equal(shuffle,foreign[order])
            changed = data.copy()
            changed[w,:,0] += 1000
            other = initial_weights(changed,w,seed)
            np.testing.assert_array_equal(other[0],foreign)
            self.assertFalse(np.array_equal(other[2],local))
            if seed<=8:
                np.testing.assert_array_equal(initial_weights(data,w,seed+8)[0],foreign)

    def test_cumulative_rounds(self):
        rows = np.full((64,64),16000.)
        rows[:,1] += 2
        for n in (16,32,48,64):
            w = prior(rows[:n])
            self.assertAlmostEqual(w[0]/w[1],2.**(2*n/128.))
            self.assertEqual(w.argmax(),0)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            prior(np.empty((0,64)))
        with self.assertRaises(ValueError):
            prior(np.full((8,64),np.nan))
        with self.assertRaises(ValueError):
            initial_weights(np.zeros((9,8,64)),4,17)
        with self.assertRaises(ValueError):
            posterior([1],np.ones((1,64)),np.zeros(64))
        with self.assertRaises(ValueError):
            prices([2],np.ones((1,64)))
        with self.assertRaises(ValueError):
            prices([0],np.ones((1,63)))
