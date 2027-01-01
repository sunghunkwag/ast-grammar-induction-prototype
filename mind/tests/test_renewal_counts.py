"""Independent streaming checks for the prior-only renewal features."""
from math import fsum, log2
import unittest

import numpy as np

from judge.renewal import estimates, signals, wire


def _reference(y):
    # Separate dictionaries for every reset. Keeping the prefix across
    # resets is important even for the second prediction after a reset.
    p = np.full((len(y)//16, len(y)), .5)
    prefix = "0"*9
    banks = []
    for i, bit in enumerate(y):
        if not i % 16:
            banks.append({})
        suffixes = [prefix[9-depth:] for depth in (0, 3, 6, 9)]
        for a, bank in enumerate(banks):
            entries = [bank.setdefault(key,[0,0]) for key in suffixes]
            total = 0.
            for ones,visits in entries:
                total += (ones+.5)/(visits+1)
            p[a,i] = total/4
            for entry in entries:
                entry[0] += int(bit)
                entry[1] += 1
        prefix = prefix[1:] + str(int(bit))
    return p


def _features(y,p):
    def loss(a,b):
        values = []
        for i in range(16*b,16*b+16):
            code = min(65535,max(1,int(65536*p[a,i]+.5)))
            values.append(16-log2(code if y[i] else 65536-code))
        return fsum(values)

    def bucket(x):
        return sum(x >= edge for edge in (-2,0,2))

    cells, response = [], []
    for b in range(1,len(y)//16):
        ref = loss(0,b-1)
        first = bucket(ref-loss(b-1,b-1))
        second = bucket(ref-loss(max(0,b-4),b-1))
        cells.append(4*first+second)
        response.append(min(8.,max(-8.,loss(0,b)-loss(b,b))))
    return cells,response


class RenewalCounts(unittest.TestCase):
    def test_independent_streaming(self):
        rng = np.random.default_rng(6825)
        for y in (np.zeros(16), np.ones(80), np.arange(160)%2,
                  rng.integers(2,size=1024,dtype=np.uint8),
                  rng.integers(2,size=1600)):
            p = estimates(y)
            self.assertEqual(p.dtype,np.float64)
            np.testing.assert_array_equal(p,_reference(y))
            actual = signals(y,p)
            self.assertEqual([a.dtype for a in actual],[np.int64,np.float64])
            for a,b in zip(actual,_features(y,p),strict=True):
                np.testing.assert_array_equal(a,b)

    def test_unchanged_prior(self):
        y = np.random.default_rng(7025).integers(2,size=1600)
        p = estimates(y)
        c,r = signals(y,p)
        for i in (0,1,15,16,17,63,64,799,800,1599):
            changed = y.copy()
            changed[i:] ^= 1
            other = estimates(changed)
            cells,reply = signals(changed,other)
            np.testing.assert_array_equal(p[:,:i+1],other[:,:i+1])
            b = i//16
            np.testing.assert_array_equal(c[:b],cells[:b])
            end = max(0,b-1)
            np.testing.assert_array_equal(r[:end],reply[:end])

    def test_edges_and_clipping(self):
        # Exact integer-bit differences at b=5, where the three starts
        # are distinct. Block 4 is the feature source, block 5 the response.
        y = np.ones(96,dtype=np.int64)
        for short,i in ((-3,0),(-2,1),(0,2),(2,3)):
            for long,j in ((-3,0),(-2,1),(0,2),(2,3)):
                p = np.full((6,96),.5)
                p[0,64] = 2.**-4
                p[4,64] = 2.**(short-4)
                p[1,64] = 2.**(long-4)
                p[5,80:] = .25
                c,r = signals(y,p)
                self.assertEqual((c[0],c[-1],r[-1]),(10,4*i+j,-8.))
                p[0,80:],p[5,80:] = .125,.5
                self.assertEqual(signals(y,p)[1][-1],8.)

    def test_wire(self):
        x = np.array([0.,.5,1.5,42.5,32768.,65534.5,65536.])/65536
        np.testing.assert_array_equal(wire(x),[1,1,2,43,32768,65535,65535])
        for bad in (np.nan,np.inf,-.1,1.2):
            with self.assertRaises(ValueError):
                wire(bad)

    def test_dimensions_and_values(self):
        for y in ([],np.ones(15),np.zeros(1616),np.ones((16,1)),
                  np.full(16,np.nan),np.full(16,2)):
            with self.assertRaises(ValueError):
                estimates(y)
        with self.assertRaises(ValueError):
            signals(np.ones(32),np.ones((3,32)))
