from fractions import Fraction
from math import fsum,log2
import unittest

import numpy as np

from interleave.mix import GRID,fit,frozen,mixture,prices,prior,switches


class Switching(unittest.TestCase):
    def test_independent_filter(self):
        rng = np.random.default_rng(991)
        y = rng.integers(2,size=29)
        shared,split = rng.integers(1,65536,size=(2,len(y)))
        shared[0],split[0] = 1,65534
        self.assertEqual(GRID,(0,1/256,1/32,1/4,1))
        result = switches(y,shared,split)
        self.assertEqual(result.shape,(len(y),25))
        for j,a in enumerate(map(Fraction,GRID)):
            for k,b in enumerate(map(Fraction,GRID)):
                z = Fraction(1,2)
                for i,bit in enumerate(y):
                    p,q = int(shared[i]),int(split[i])
                    pred = (1-z)*p+z*q
                    self.assertEqual(result[i,5*j+k],int(pred+Fraction(1,2)))
                    u = z*(q if bit else 65536-q)/(pred if bit else 65536-pred)
                    z = (1-u)*a+u*(1-b)
        np.testing.assert_array_equal(result[1:,4],shared[1:])
        np.testing.assert_array_equal(result[1:,20],split[1:])

    def test_unchanged_through_disclosure(self):
        rng = np.random.default_rng(7)
        y = rng.integers(2,size=50)
        p,q = rng.integers(1,65536,size=(2,len(y)))
        alt = y.copy()
        alt[14:] ^= 1
        a,b = switches(y,p,q),switches(alt,p,q)
        np.testing.assert_array_equal(a[:15],b[:15])
        np.testing.assert_array_equal(mixture(y,a)[:15],mixture(alt,b)[:15])
        self.assertTrue(np.any(a[15:]!=b[15:]))

    def test_rare_state_recovers(self):
        y = np.arange(1600)>=700
        q = np.tile([16384,49152],(len(y),1))
        table = switches(y,*q.T)
        self.assertEqual(table[1400,0],32768)
        self.assertEqual(table[-1,0],49152)
        np.testing.assert_array_equal(mixture(y,q),table[:,0])

    def test_prices_and_mixture(self):
        rng = np.random.default_rng(21)
        y = rng.integers(2,size=38)
        q = rng.integers(1,65536,size=(len(y),9))
        q[0] = [300,301,200,201,1,65535,2,3,1234]
        w = np.array([.125,.125,.25,.25,0.,0.,.125,.125,0.])
        expected = []
        current = list(map(Fraction,w))
        for bit,row in zip(y,q.tolist(),strict=True):
            value = sum(x*r for x,r in zip(current,row))/sum(current)
            expected.append(int(value+Fraction(1,2)))
            current = [x*(r if bit else 65536-r) for x,r in zip(current,row)]
        self.assertEqual(expected[0],176)
        np.testing.assert_array_equal(mixture(y,q,w),expected)
        np.testing.assert_array_equal(frozen(q,w),np.floor(q@w+.5))
        costs = [fsum(16-log2(r if bit else 65536-r) for bit,r in zip(y,col)) for col in q.T]
        np.testing.assert_array_equal(prices(y,q),costs)
        np.testing.assert_array_equal(mixture(y,q,np.eye(9)[3]),q[:,3])

    def test_history_and_sampling(self):
        rng = np.random.default_rng(234)
        loss = rng.integers(500,650,size=(9,8,2,25))
        for seed in range(1,17):
            w = seed%9
            rows = np.stack([loss[j,(seed-1)%8] for j in range(9) if j!=w])
            f,s,l,c = fit(loss,w,seed)
            for got,data in ((f,rows[:,0]),(l,loss[w,:,0]),(c,rows[:,1])):
                direct = np.exp2(-data.mean(axis=0)/2)
                np.testing.assert_allclose(got,direct/direct.sum(),atol=0,rtol=1e-14)
                np.testing.assert_array_equal(got,prior(np.tile(data,(8,1))))
            np.testing.assert_array_equal(s,f[np.random.default_rng(seed).permutation(25)])
            other = loss.copy()
            other[w] = 200
            np.testing.assert_array_equal(fit(other,w,seed)[[0,1,3]],np.stack((f,s,c)))

    def test_validation(self):
        with self.assertRaises(ValueError):
            switches([1],[0],[65536])
        with self.assertRaises(ValueError):
            prices([.5],[[12]])
        with self.assertRaises(ValueError):
            prior(np.empty((0,25)))
        with self.assertRaises(ValueError):
            mixture([0],[[1,2]],[-.1,1.1])
