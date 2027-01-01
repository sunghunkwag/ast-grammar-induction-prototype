"""Literal tick-by-tick replay independent of the grouped count routine."""
from collections import defaultdict
from fractions import Fraction
import unittest

import numpy as np

from judge.interleave import bank


def _literal(y,s,scrambled):
    rng = np.random.Generator(np.random.PCG64(73000+s))
    channels = list(range(s))
    histories = [[] for _ in range(s)]
    counts = defaultdict(lambda:[0,0])
    result = []
    for t,bit in enumerate(y):
        if scrambled and t%s==0:
            channels = list(range(s))
            rng.shuffle(channels)
        j = channels[t%s]
        keys = [tuple(([0]*d+histories[j])[-d:]) for d in (1,2,4)]
        all_keys = [("shared",k) for k in keys]+[(j,k) for k in keys]+[(j,)]
        row = []
        for k in all_keys:
            n,r = counts[k]
            code = int(Fraction((2*r+1)*32768,n+1)+Fraction(1,2))
            row.append(max(1,min(65535,code)))
        result.append(row)
        histories[j].append(int(bit))
        for k in all_keys:
            counts[k][0] += 1
            counts[k][1] += int(bit)
    return np.array(result)


class ChannelBank(unittest.TestCase):
    def test_literal_replay_and_order(self):
        y = np.random.default_rng(32).integers(2,size=201)
        for scrambled in (False,True):
            shared,split,phase = bank(y,scrambled)
            for i,s in enumerate(range(2,34)):
                expected = _literal(y,s,scrambled)
                actual = np.column_stack((shared[:,3*i:3*i+3],split[:,3*i:3*i+3],phase[:,i]))
                np.testing.assert_array_equal(actual,expected)

    def test_prefix_and_fragment_reset(self):
        y = np.random.default_rng(73).integers(2,size=1600,dtype=np.uint8)
        for scrambled in (False,True):
            full = bank(y,scrambled)
            other = y.copy()
            other[509:] ^= 1
            for a,b,c in zip(full,bank(other,scrambled),bank(y[:509],scrambled),strict=True):
                self.assertEqual(a.dtype,np.int64)
                self.assertTrue(np.all((a>0)&(a<65536)))
                np.testing.assert_array_equal(a[:510],b[:510])
                np.testing.assert_array_equal(a[:509],c)
                self.assertTrue(np.any(a[510:]!=b[510:]))

    def test_shared_and_split_counts(self):
        y = np.array([1,0,0,0,0,1])
        shared,split,phase = bank(y)
        self.assertEqual(shared.shape,(6,96))
        self.assertEqual(split.shape,(6,96))
        self.assertEqual(phase.shape,(6,32))
        # The second channel has not yet observed a bit. The shared model
        # has already seen a one after the padded zero context.
        self.assertTrue((shared[1]==49152).all())
        self.assertTrue((split[1]==32768).all())
        self.assertTrue((phase[1]==32768).all())
        self.assertEqual(phase[2,0],49152)
        self.assertEqual(split[2,0],32768)
        self.assertNotEqual(split[4,0],split[4,1])

    def test_fragment_edges_and_invalid_data(self):
        for scrambled in (False,True):
            for path in bank([0],scrambled):
                self.assertTrue((path==32768).all())
        for y in ([],None,[[1]],np.zeros(1601),[0,-1],[0,.1],[2],["1"],[np.nan]):
            with self.assertRaises(ValueError):
                bank(y)
