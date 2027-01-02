"""Enumerate all words to verify reach and the conditional mass comparison."""
from math import log2
import unittest

import numpy as np

from gaps import identity,reach


class Reach(unittest.TestCase):
    def test_candidates_and_bounds(self):
        self.assertEqual(reach.proposals([1],{1},4),[(set(),set(),set())]*2)
        a,b = reach.proposals([1,4,6],{1,4,6},4)
        self.assertEqual(a,({3},{8,9},{3,8,9}))
        self.assertEqual(b,(set(),{7},{7}))
        self.assertEqual(reach.proposals([1]+[3]*129,{1,3},4),[(set(),set(),set())]*2)

    def test_enumerate(self):
        w = 4
        words = [3,10,5,12,3,10,1,10,8,14]+[2,4]*21+[7,9,13]
        data = [int(bit) for v in words for bit in f"{v:04b}"]
        expected = np.zeros((2,2,3,6))
        for t,v in enumerate(words):
            prior = words[:t]
            if v in prior:
                continue
            n = max(1,t)
            prev = prior[-1] if t else 0
            transitions = list(zip(prior,prior[1:]))
            tokens = [2**20]
            for mask in [8,4,2,1]:
                flips = sum(bool((i^j)&mask) for i,j in transitions)
                num = 2*(n-1-flips if prev&mask else flips)+1
                upper = [(num*a+n)//(2*n) for a in tokens]
                tokens = [x for a,b in zip(tokens,upper,strict=True) for x in [a-b,b]]
            mass = {i:b+1 for i,b in enumerate(tokens) if i not in prior}
            total = sum(mass.values())
            loss = log2(total/mass[v])
            for i in range(2):
                anchor = prior[-1-i] if t>=2 else 0
                xor = {x for x in mass if any((x^anchor)==(a^b) for a,b in transitions)}
                add = {x for x in mass if any((x-anchor+a-b)%16==0 for a,b in transitions)}
                for j,g in enumerate((xor,add,xor|add)):
                    expected[int(t>=50),i,j] += [1,int(v in g),sum(mass[x] for x in g)/total,
                                                 len(g)/len(mass),loss,loss*(v in g)]
        actual = reach.measure(data+[0,1,0],4)
        np.testing.assert_allclose(actual,expected,atol=1e-10,rtol=0)
        np.testing.assert_array_equal(actual,reach.measure(data+[1,1],4))
        strata = identity.measure(data,w)[0][2]
        shape = (9,8)
        rows = np.broadcast_to(actual,shape+actual.shape).copy()
        ref = np.broadcast_to(strata,shape+(4,))
        widths = [[w]*8]*9
        reach.validate(rows,widths,ref)
        rows[0,0,0,0,2,1] = 1000
        with self.assertRaises(ValueError):
            reach.validate(rows,widths,ref)
