"""Synthetic checks of key timing, transition programs and probability evidence."""
import unittest
from math import fsum,log

import numpy as np

from judge.automata import REDUCED,data,predict


def _stream(bits,d,w,update=True):
    # Separate online simulation with a list of past outcomes per tuple key,
    # normalizing the posterior after every observed change or repeat.
    ids = range(513) if len(w)==513 else (0,255,256,511,512)
    table = []
    for i in range(8):
        row = []
        for j in ids:
            e = .125 if j<256 else .25 if j<512 else .5
            row.append(1-e if (j%256)&(2**i) else e)
        table.append(np.asarray(row))
    prefix = [0]*d
    outputs,weights = {},{}
    forecasts = []
    for bit in bits:
        key = tuple(prefix[-d:])
        old = outputs.setdefault(key,[])
        posterior = weights.setdefault(key,w/w.sum())
        theta = (sum(old)+.5)/(len(old)+1)
        pred = simple = .5
        if old:
            flips = [int(v!=u) for v,u in zip(old,old[1:])]
            i = sum((2**j)*b for j,b in enumerate(flips[::-1][:3]))
            rate = table[i]
            q = posterior @ rate
            r = (sum(flips)+.5)/len(old)
            pred,simple = (1-q,1-r) if old[-1] else (q,r)
            if update:
                multiplier = rate if bit!=old[-1] else 1-rate
                posterior = posterior*multiplier
                weights[key] = posterior/posterior.sum()
        forecasts.append((pred,theta,simple))
        old.append(bit)
        prefix.append(bit)
    return np.array(forecasts),len(outputs),sum(len(row)>1 for row in outputs.values())


class ProgramEvents(unittest.TestCase):
    def test_against_sequential_posteriors(self):
        rng = np.random.default_rng(8025)
        bits = rng.integers(2,size=431,dtype=np.uint8)
        for d in (2,5,8):
            r = data(bits,d)
            self.assertEqual(r.y.dtype,np.int64)
            for width in (513,5):
                weights = rng.random((3,width))
                for update in (True,False):
                    p = predict(r,weights,update)
                    self.assertEqual(p.shape,(len(bits),3))
                    for j,w in enumerate(weights):
                        ref,first,transitions = _stream(bits.tolist(),d,w,update)
                        self.assertEqual(first,r.first)
                        self.assertEqual(r.logL.shape,(transitions,513))
                        np.testing.assert_array_equal(r.beta,ref[:,1])
                        np.testing.assert_array_equal(r.change_beta,ref[:,2])
                        np.testing.assert_allclose(p[:,j],ref[:,0],atol=1e-12,rtol=0)

    def test_evidence_telescopes(self):
        rng = np.random.default_rng(8225)
        for y in (np.zeros(1600),np.arange(1600)%2,rng.integers(2,size=1600)):
            r = data(y,5)
            for width in (513,5):
                w = rng.dirichlet(np.ones(width))
                p = predict(r,w[None,:])[:,0]
                recorded = fsum(log(x) for x in np.where(y,p,1-p))
                final = r.logL if width==513 else r.logL[:,REDUCED]
                integrated = np.logaddexp.reduce(final+np.log(w),axis=1)
                self.assertAlmostEqual(recorded,fsum(integrated)-r.first*log(2),places=8)

    def test_prefix_and_current_bit_are_hidden(self):
        rng = np.random.default_rng(8425)
        y = rng.integers(2,size=1600)
        w = rng.random((2,513))
        r = data(y,8)
        base = predict(r,w)
        for cut in (1,400,800,1200,1599):
            changed = y.copy()
            changed[cut:] ^= 1
            other = data(changed,8)
            for a,b in ((r.beta,other.beta),(r.change_beta,other.change_beta),
                        (base,predict(other,w))):
                np.testing.assert_array_equal(a[:cut+1],b[:cut+1])
            prefix = data(y[:cut],8)
            np.testing.assert_allclose(predict(prefix,w),base[:cut],atol=1e-14,rtol=0)

    def test_first_observations_and_sparse_priors(self):
        r = data([1,1,1],2)
        self.assertEqual(r.first,3)
        self.assertEqual(r.logL.shape,(0,513))
        np.testing.assert_array_equal(predict(r,np.ones((2,5))),.5)
        # On the constant stream, the all-change program has vanishing
        # likelihood but a point mass on that rule must still retain it.
        r = data(np.zeros(1600),2)
        w = np.eye(513)[REDUCED]
        p = predict(r,w)
        np.testing.assert_array_equal(p[0],.5)
        np.testing.assert_allclose(p[1:],np.tile([.125,.875,.25,.75,.5],(1599,1)),
                                   atol=1e-15,rtol=0)
        np.testing.assert_allclose(predict(r,np.eye(5)),p,atol=1e-15,rtol=0)

    def test_invalid(self):
        for bad in ([],np.zeros(1601),[[0]],[.5],[2],[np.nan],["0"]):
            with self.assertRaises(ValueError):
                data(bad,2)
        for d in (3,"2",8.0):
            with self.assertRaises(ValueError):
                data([1],d)
        r = data([0],2)
        for w in ([],np.zeros((0,5)),np.zeros((2,5)),np.ones((3,4)),
                  [[1,1,1,1,-1]],[[1,1,1,1,np.nan]]):
            with self.assertRaises(ValueError):
                predict(r,w)
