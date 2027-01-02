"""Synthetic checks of peer identity after conditioning on occurrence count."""
from collections import Counter
from fractions import Fraction
from itertools import permutations
from math import fsum, log2
import unittest

import numpy as np

from links import identity, replay


class PeerIdentity(unittest.TestCase):
    def setUp(self):
        self.tables = np.empty((1,16,16,5),np.uint16)
        self.tables[:] = [1000,1000,1000,1000,96]

    def example(self,words,w=3,tail=""):
        bits = ''.join(f"{x:0{w}b}" for x in words)+tail
        y = np.array(list(map(int,bits)))
        r = replay.replay(y,self.tables)
        return y,w,self.tables[0,w-2],r["groups"][w-2],r["peer_totals"][w-2]

    def test_exact_permutation_mean(self):
        votes = [0,0,1,3]
        weights = self.tables[0,0,0].tolist()
        loss = identity._losses([1,2,0,2,3],[7,13,3,4,11],weights,Counter(votes))
        def price(v):
            return -log2((1000*(1/7+2/13+2/4)+96*v/11)/4096)
        self.assertAlmostEqual(loss[0],price(3))
        self.assertAlmostEqual(loss[1],fsum(price(x[-1]) for x in permutations(votes))/24)
        self.assertAlmostEqual(loss[2],price(1))
        self.assertGreater(loss[1],loss[2])

    def test_specific_first_link(self):
        # 0 -> 1 <- 2 -> 3. Only 3 and 4 have appeared once and are
        # unlinked from 0. Their peer votes are 1 and 0 respectively.
        past = [4,0,1,2,1,2,3,0]
        before = identity.measure(*self.example(past))
        for word in (3,4):
            args = self.example(past+[word])
            delta = identity.measure(*args)-before
            np.testing.assert_array_equal(delta[:5],[1,1,1,int(word==3),2])
            y,w,table,(e,m,t,c,p),pt = args
            mass = sum(Fraction(int(a)*int(b),4096*int(d))
                       for a,b,d in zip(table[c[-1]],m[-1],t[-1]))
            self.assertAlmostEqual(delta[5],-log2(float(mass)))
            self.assertGreater(delta[6],delta[7])
            self.assertEqual(bool(delta[6]>delta[5]),word==3)

    def test_unavailable_and_singleton(self):
        args = self.example([0,0,0,0,0,0],tail="01")
        row = identity.measure(*args)
        np.testing.assert_array_equal(row[:5],[1,0,0,0,1])
        np.testing.assert_array_equal(row[5:],np.full(3,row[5]))
        self.assertGreater(row[5],0)
        np.testing.assert_array_equal(identity.measure(*self.example([0,1,2,3])),np.zeros(8))

    def test_widths_and_tail(self):
        rng = np.random.default_rng(130)
        for w in (2,3,5,8,17):
            words = rng.integers(min(1<<w,16),size=55).tolist()
            args = self.example(words,w,tail="1")
            result = identity.measure(*args)
            self.assertEqual(result.dtype,np.float64)
            self.assertEqual(result[0],int((args[3][0]==1).sum()))
            self.assertGreaterEqual(result[0],result[1])
            self.assertGreaterEqual(result[1],result[2])
            self.assertGreaterEqual(result[2],result[3])
            self.assertGreaterEqual(result[4],result[0])
            self.assertGreaterEqual(result[6]+1e-12,result[7])
            np.testing.assert_array_equal(result,identity.measure(*self.example(words,w)))

    def test_replay_drift(self):
        args = self.example([4,0,1,2,1,2,3,0,3])
        for column in [*args[3],args[4]]:
            column[-1] += 1
            with self.assertRaises(ValueError):
                identity.measure(*args)
            column[-1] -= 1
