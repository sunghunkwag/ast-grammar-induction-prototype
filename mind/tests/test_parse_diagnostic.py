"""Check class bounds and the independent depth decomposition."""
from fractions import Fraction
import unittest

import numpy as np

from judge import parse
from parse import diagnostic as d


class Diagnostic(unittest.TestCase):
    def test_assignment(self):
        rng = np.random.default_rng(101)
        for _ in range(15):
            x = rng.integers(1,64,(32,4))
            _,maxima = d.products(x)
            self.assertEqual(maxima,d.exhaustive(x.tolist()))
            self.assertEqual(sorted(maxima),list(maxima))
        p = np.full((32,4),1)
        p[np.arange(32),np.arange(32)//8] = 63
        self.assertEqual(d.products(p)[1],tuple(63**k for k in (8,16,32,32)))
        with self.assertRaises(ValueError):
            d.products(p-1)

    def test_floor(self):
        self.assertEqual(d.lower([32**1600]*4,1600).tolist(),[[1600,1598]]*4)
        for z in (31,32,33,63):
            n = z**1600
            for (num,den),floor in zip(((n,64**1600),(n*2049**1600,(2048*64)**1600)),
                                       d.lower([n]*4,1600)[0].tolist(),strict=True):
                self.assertLessEqual(num<<floor,den)
                self.assertGreater(num<<(floor+1),den)
        with self.assertRaises(ValueError):
            d.lower([3,4,2,0],32)

    def test_partition(self):
        rule = parse.seed()
        prior = d.partition(rule.tolist(),[[1]*4]*4)
        self.assertEqual(sum(prior),1<<57)
        self.assertEqual(prior[0],int(rule[-1,:,:4].sum())<<48)
        leaf = parse.transform(rule[None],"leaf")[0]
        self.assertEqual(d.partition(leaf.tolist(),[[1]*4]*4),[1<<57,0,0,0])
        flat = parse.transform(rule[None],"flat")[0]
        self.assertEqual(d.partition(flat.tolist(),[[1]*4]*4)[2:],[0,0])
        y = np.random.default_rng(13).integers(0,2,96,dtype=np.uint8)
        q = parse.terminals(y)
        roots = [d.products(b)[0] for b in np.where(y[:,None],q,64-q).reshape(-1,32,4)]
        _,nums = parse.members(y,rule[None],True)
        _,post,loss,ratio = d.depth(rule.tolist(),roots,nums[:,0])
        self.assertAlmostEqual(sum(post),1.)
        self.assertAlmostEqual(loss[-1],sum(249-d.log2(n) for n in nums[:,0]))
        independent = Fraction(1)
        for atoms in roots:
            masses = d.partition(rule.tolist(),atoms)
            independent *= Fraction(sum(masses[2:])*sum(prior[:2]),sum(masses[:2])*sum(prior[2:]))
        self.assertEqual(Fraction(*ratio),independent)

    def test_omission(self):
        ratios = np.ones((9,9,2,1),np.uint8)
        ratios[0,:8,0] = 255
        ratios[:,8,0] = 2
        self.assertEqual(d.exact_tests(ratios),[[True,False]+[True]*8,[True]*10])
        q = np.full((16,9,351),1050.)
        b = np.tile([1050,1048],(9,4,1))
        rates = d.charges(b,q)
        self.assertGreater(rates[0][0][0],0)
        self.assertEqual(rates[1:],rates[:1]*9)
        b[0,2,1] -= 2
        with self.assertRaises(ValueError):
            d.charges(b,q)
