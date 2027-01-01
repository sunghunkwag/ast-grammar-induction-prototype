"""Check external pooling signals against a separate chronological calculation."""
import unittest
from fractions import Fraction

import numpy as np

from judge.pooling import _cells, events, wire


def _stream(bits):
    # Maintain posterior odds by multiplying predictive likelihood ratios,
    # independently for each unordered pair, before receiving the next bit.
    odds = {}
    hits, visits = [0]*256, [0]*256
    context = 0
    expected = []
    for bit in bits.tolist():
        row = []
        n = visits[context]
        p = Fraction(2*hits[context]+1, 2*n+2)
        for i in range(8):
            other = context ^ (1 << i)
            pair = tuple(sorted((context,other)))
            k = visits[other]
            r = Fraction(2*hits[other]+1, 2*k+2)
            m = Fraction(2*(hits[other]+hits[context])+1, 2*(k+n)+2)
            prior = odds.get(pair,Fraction(1))
            pred = float((prior*m+p)/(prior+1))
            a = float(p)
            actions = [a + (float(m)-a)*w for w in (0, .25, .5, .75, 1)]
            cell = (16*sum(n>=x for x in (1,4,16)) + 4*sum(k>=x for x in (1,4,16))
                    + sum(abs(a-float(r))>=x for x in (.125,.25,.5)))
            row.append((cell,actions,pred))
            odds[pair] = prior*(m/p if bit else (1-m)/(1-p))
        expected.append(row)
        hits[context] += bit
        visits[context] += 1
        context = (2*context + bit) % 256
    return [np.array([[v[i] for v in row] for row in expected]) for i in range(3)]


class PoolingEvents(unittest.TestCase):
    def test_chronological_reference(self):
        rng = np.random.default_rng(7625)
        for y in (np.zeros(1,dtype=int), np.arange(144)%2, rng.integers(2,size=500),
                  np.tile([0]*10+[1]*9, 20)):
            cells, action, bayes = events(y)
            self.assertEqual(cells.dtype,np.int64)
            self.assertEqual((action.dtype,bayes.dtype),(np.float64,np.float64))
            ref, strengths, posterior = _stream(y)
            np.testing.assert_array_equal(cells,ref)
            np.testing.assert_array_equal(action,strengths)
            np.testing.assert_allclose(bayes,posterior,atol=2e-13,rtol=0)

    def test_suffix_never_changes_present(self):
        rng = np.random.default_rng(257)
        y = rng.integers(0,2,size=1600,dtype=np.uint8)
        original = events(y)
        for t in (0,1,7,8,511,1023,1599):
            changed = y.copy()
            changed[t:] ^= 1
            for a,b in zip(original,events(changed),strict=True):
                np.testing.assert_array_equal(a[:t+1],b[:t+1])

    def test_bayesian_cold_start(self):
        cells,action,bayes = events([1,0,1])
        np.testing.assert_array_equal(cells[0],0)
        np.testing.assert_array_equal(action[0],.5)
        # After the initial one, only flipping the newest bit reaches a
        # visited context. The two model likelihoods still coincide.
        self.assertEqual(cells[1,0],6)
        np.testing.assert_array_equal(action[1,0],[.5,.5625,.625,.6875,.75])
        self.assertEqual(bayes[1,0],.625)
        np.testing.assert_array_equal(bayes[1,1:],.5)

    def test_bin_and_wire_boundaries(self):
        visits = np.array([0,1,4,16])
        contrasts = np.array([0.,.125,.25,.5])
        np.testing.assert_array_equal(_cells(visits,visits,contrasts),[0,21,42,63])
        below = np.nextafter(contrasts[1:],0.)
        np.testing.assert_array_equal(_cells(visits[1:]-1,visits[1:]-1,below),[0,21,42])
        np.testing.assert_array_equal(wire(np.array([0.,1.5,301.5,65535.5,65536.])/65536),
                                      [1,2,302,65535,65535])

    def test_long_histories_and_invalid_inputs(self):
        for y in (np.zeros(1600),np.ones(1600),np.tile([1]+[0]*8,177)):
            _,action,bayes = events(y)
            self.assertTrue(np.all(np.isfinite(bayes)))
            self.assertTrue(np.all(bayes>=action.min(axis=2)))
            self.assertTrue(np.all(bayes<=action.max(axis=2)))
        for bad in ([],np.zeros(1601),[[1]],[-1],[1.5],[np.nan],["1"]):
            with self.assertRaises(ValueError):
                events(bad)
        for bad in ([-.1],[np.nan],[1.1]):
            with self.assertRaises(ValueError):
                wire(bad)
