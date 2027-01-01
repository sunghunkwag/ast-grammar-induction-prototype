"""Independent checks for exact joint likelihoods in the capacity diagnosis."""
from fractions import Fraction
from itertools import product
import unittest

import numpy as np

from judge.span import bank
from span.group import groups,verify


def _literal(sequence,s):
    """Allocate exact span masses uniformly over compatible whole words."""
    differences = []
    old = (0,)*s
    spans = []
    source = [Fraction(1,4)]*4
    for t in range(0,len(sequence),s):
        observed = sequence[t:t+s]
        order = sorted(range(s),key=lambda i:-sum(d[i] for d in differences))
        def extent(word):
            return max((rank for rank,i in enumerate(order,1) if old[i]!=word[i]),default=0)
        histogram = [Fraction(spans.count(k)) + Fraction(1,2) for k in range(s+1)]
        total = sum(histogram)
        edges = [sum(histogram[:k])/total for k in range(s+2)]
        quartiles = [Fraction(i,4) for i in range(5)]
        shares = [[max(0,min(edges[k+1],quartiles[j+1])-max(edges[k],quartiles[j]))
                   for j in range(4)] for k in range(s+1)]
        whole = [set() for _ in range(s+1)]
        for word in product((0,1),repeat=s):
            whole[extent(word)].add(word)
        likelihood = [Fraction(0)]*4
        for k,words in enumerate(whole):
            matching = sum(word[:len(observed)]==observed for word in words)
            for j in range(4):
                likelihood[j] += 4*shares[k][j]*Fraction(matching,len(words))
        yield source,likelihood
        if len(observed)==s:
            k = extent(observed)
            source = [overlap/(edges[k+1]-edges[k]) for overlap in shares[k]]
            differences.append(tuple(x^b for x,b in zip(old,observed,strict=True)))
            old = observed
            spans.append(k)


class ExactGroups(unittest.TestCase):
    def test_all_small_sequences_and_trailing_prefixes(self):
        for n in range(1,8):
            for seq in product((0,1),repeat=n):
                for s in range(2,6):
                    actual = groups(seq,s)
                    for (prev,emission,den),(source,p) in zip(actual,_literal(seq,s),strict=True):
                        self.assertEqual([Fraction(v,sum(prev)) for v in prev],source)
                        self.assertEqual([Fraction(v,den) for v in emission],p)
                        self.assertTrue(all(type(x) is int for x in (*prev,*emission,den)))

    def test_against_chronological_transitions_and_outputs(self):
        rng = np.random.default_rng(368)
        for bits in (rng.integers(2,size=1600),np.zeros(217),np.arange(43)%2):
            counts,p,q,_ = bank(bits,"adaptive")
            for i in range(32):
                s = i+2
                rows = groups(bits,s)
                self.assertTrue(verify(bits,s,rows,p[:,i],q[:,i]))
                # One span is feasible for a complete group. Its posterior
                # from uniform quartiles gives the observed membership.
                u = [np.array(b)/sum(b) for _,b,_ in rows[:len(bits)//s]]
                for (prev,_,_),membership in zip(rows[1:],u):
                    self.assertTrue(np.array_equal(np.array(prev)/sum(prev),membership))
                independent = np.zeros((4,4))
                for left,right in zip(u,u[1:]):
                    independent += np.outer(left,right)
                np.testing.assert_allclose(counts[i],independent,atol=1e-14,rtol=1e-14)

    def test_detect_changed_membership_likelihood_or_row(self):
        y = np.array([1,0,0,0,1,0,1,0])
        s = 3
        rows = groups(y,s)
        _,prior,like,_ = bank(y,"adaptive")
        p = prior[:,s-2]
        q = like[:,s-2]
        altered = p.copy()
        altered[-1,0] += .01
        with self.assertRaises(ValueError):
            verify(y,s,rows,altered,q)
        for end in (2,5,7):
            modified = q.copy()
            modified[end,0,y[end]] += .01
            with self.assertRaises(ValueError):
                verify(y,s,rows,p,modified)
        with self.assertRaises(ValueError):
            verify(y,s,rows[:-1],p,q)
        with self.assertRaises(ValueError):
            verify(y,s,[([1]*4,[0]*4,1),*rows[1:]],p,q)

    def test_validation(self):
        for bad in (None,[],["1"],[2],[-1],[.1],[np.nan],[[0]],np.zeros(1601)):
            with self.assertRaises(ValueError):
                groups(bad,3)
        for s in (0,1,34,2.5):
            with self.assertRaises((TypeError,ValueError)):
                groups([1],s)


if __name__=="__main__":
    unittest.main()
