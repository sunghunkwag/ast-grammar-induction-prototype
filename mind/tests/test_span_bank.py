"""Exhaustive small-group and prefix checks for the quartile transition model."""
from fractions import Fraction
from itertools import product
import unittest

import numpy as np

from judge.span import bank,train


ORDERS = ("adaptive","arrival","reverse","random")


def _literal(y,s,layout):
    """Enumerate whole binary words, retaining only those matching the prefix."""
    rng = np.random.Generator(np.random.PCG64(63000+s))
    random = rng.permutation(np.arange(1,s+1)).tolist()
    previous = [0]*s
    hits = [0]*s
    hist = [Fraction(1,2)]*(s+1)
    old = [Fraction(0)]*4
    counts = [[Fraction(0)]*4 for _ in range(4)]
    prior,like,online = [],[],[]
    for start in range(0,len(y),s):
        if layout=="adaptive":
            order = sorted(range(s),key=lambda i:(-hits[i],i))
            ranks = [1+order.index(i) for i in range(s)]
        elif layout=="random":
            ranks = random
        else:
            ranks = list(range(1,s+1))
            if layout=="reverse":
                ranks.reverse()
        if start:
            weights = [sum(old[j]*(counts[j][k]+Fraction(1,2))/(sum(counts[j])+2)
                           for j in range(4)) for k in range(4)]
        else:
            weights = [Fraction(1,4)]*4

        # Express boundaries as exact rational probabilities, independently
        # of the vectorized integer overlap calculation.
        widths = [v/sum(hist) for v in hist]
        overlaps = []
        left = Fraction(0)
        for width in widths:
            right = left+width
            overlaps.append([max(Fraction(0),min(right,Fraction(j+1,4))-max(left,Fraction(j,4)))
                             for j in range(4)])
            left = right
        assert left==1

        possibilities = []
        for word in product((0,1),repeat=s):
            span = max((r if b!=x else 0) for r,b,x in zip(ranks,word,previous,strict=True))
            # There are 2**(k-1) equiprobable words in a positive span k.
            probability = [4*o/(1<<max(span-1,0)) for o in overlaps[span]]
            possibilities.append((word,probability))
        observed = []
        for i in range(min(s,len(y)-start)):
            joint = [[Fraction(0),Fraction(0)] for _ in range(4)]
            for word,probability in possibilities:
                if word[:i]==tuple(observed):
                    for j,p in enumerate(probability):
                        joint[j][word[i]] += p
            prior.append(old)
            online.append(weights)
            like.append(joint)
            observed.append(int(y[start+i]))
        if len(observed)==s:
            extent = 0
            for i,bit in enumerate(observed):
                if bit!=previous[i]:
                    extent = max(extent,ranks[i])
                    hits[i] += 1
            current = [o/widths[extent] for o in overlaps[extent]]
            for j in range(4):
                for k in range(4):
                    counts[j][k] += old[j]*current[k]
            old = current
            hist[extent] += 1
            previous = observed
    return [np.asarray(x,dtype=float) for x in (counts,prior,like,online)]


class GroupSpans(unittest.TestCase):
    def test_exhaustive_whole_words(self):
        bits = np.random.default_rng(771).integers(2,size=47).tolist()
        for layout in ORDERS:
            counts,prior,like,online = bank(bits,layout)
            for i in range(5):
                expected = _literal(bits,i+2,layout)
                actual = counts[i],prior[:,i],like[:,i],online[:,i]
                for got,want in zip(actual,expected,strict=True):
                    np.testing.assert_allclose(got,want,atol=2e-15,rtol=2e-15)

    def test_uniform_start_ties_and_fractional_memberships(self):
        bits = [0,0,1,0,1,0]
        counts,prior,like,online = bank(bits,"adaptive")
        np.testing.assert_array_equal(prior[:2,0],0.)
        np.testing.assert_array_equal(online[:4,0],.25)
        # With width two the first zero span occupies [0,1/3]. It contributes
        # to quartiles zero and one, using the pre-observation histogram.
        np.testing.assert_array_equal(prior[2:4,0],[[.75,.25,0.,0.]]*2)
        for x,y in zip(bank([0]*4,"adaptive"),bank([0]*4,"arrival"),strict=True):
            np.testing.assert_array_equal(x,y)
        self.assertTrue(np.any(counts[0]>0))
        np.testing.assert_allclose(like[0].sum(axis=-1),1.,atol=1e-15)

    def test_future_intervention_and_partial_groups(self):
        bits = np.random.default_rng(8222).integers(2,size=103,dtype=np.uint8)
        for layout in ORDERS:
            result = bank(bits,layout)
            for t in (0,1,7,32,69,102):
                changed = bits.copy()
                changed[t:] ^= 1
                long = bank(changed,layout)
                short = bank(changed[:t+1],layout)
                for a,b,c in zip(result[1:],long[1:],short[1:],strict=True):
                    np.testing.assert_array_equal(a[:t+1],b[:t+1])
                    np.testing.assert_array_equal(a[:t+1],c)
            complete = train(bits[:96],layout)
            tail = train(bits[:101],layout)
            for s in (8,12,16,24,32):
                np.testing.assert_array_equal(complete[s-2],tail[s-2])

    def test_normalization_and_shared_training(self):
        bits = np.random.default_rng(863).integers(2,size=1600)
        for layout in ORDERS:
            counts,prior,like,online = bank(bits,layout)
            np.testing.assert_array_equal(train(bits,layout),counts)
            np.testing.assert_allclose(counts.sum(axis=(1,2)),1600//np.arange(2,34)-1)
            np.testing.assert_allclose(online.sum(axis=2),1.)
            for i,s in enumerate(range(2,34)):
                np.testing.assert_array_equal(prior[:s,i],0.)
                np.testing.assert_allclose(prior[s:,i].sum(axis=1),1.)
                np.testing.assert_allclose(like[::s,i].sum(axis=-1),1.)
                # Summing over this tick's outcomes restores the mass assigned
                # by the preceding tick to the realized prefix in the same group.
                nxt = np.flatnonzero(np.arange(1600)%s)
                previous = like[nxt-1,i,:,bits[nxt-1]]
                np.testing.assert_allclose(like[nxt,i].sum(axis=-1),previous,atol=1e-15)
            self.assertTrue(np.all(like>=0))
            self.assertTrue(np.all((like*online[:,:,:,None]).sum(axis=2)>0))

    def test_api_validation(self):
        counts,prior,like,online = bank([1],"random")
        self.assertEqual(counts.shape,(32,4,4))
        self.assertEqual(prior.shape,(1,32,4))
        self.assertEqual(like.shape,(1,32,4,2))
        self.assertEqual(online.shape,(1,32,4))
        for a in (counts,prior,like,online):
            self.assertEqual(a.dtype,np.float64)
        np.testing.assert_array_equal(counts,0)
        for function in (bank,train):
            for bad in (None,[],["1"],[2],[-1],[.1],[np.nan],[[0]],np.zeros(1601)):
                with self.assertRaises(ValueError):
                    function(bad,"adaptive")
            for bad in (None,"","reversed",["arrival"]):
                with self.assertRaises(ValueError):
                    function([0],bad)


if __name__=="__main__":
    unittest.main()
