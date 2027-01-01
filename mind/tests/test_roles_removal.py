"""Matched lag-removal checks against the primary banks and direct counts."""
from collections import Counter
from fractions import Fraction
import unittest

import numpy as np

from judge import removal,roles


def _lag_score(bits,lag):
    table = Counter((bits[i-lag] if i>=lag else 0,y) for i,y in enumerate(bits))
    a,b,c,d = (table[i,j] for i in range(2) for j in range(2))
    den = (a+b)*(c+d)*(a+c)*(b+d)
    return Fraction(len(bits)*(a*d-b*c)**2,den) if den else Fraction(0)


def _predict(bits,selected):
    def key(t):
        return tuple(bits[t-k] if t>=k else 0 for k in selected)
    context = key(len(bits))
    matches = [y for i,y in enumerate(bits) if key(i)==context]
    return (65536*(2*sum(matches)+1)+len(matches)+1)//(2*len(matches)+2)


class RemovalBank(unittest.TestCase):
    def test_membership_and_ties(self):
        _,cells,lags = removal.bank(np.zeros(129,dtype=int))
        np.testing.assert_array_equal(cells,2)
        self.assertEqual(removal._candidates(None),list(range(1,65)))
        all_dropped = []
        for r in range(8):
            drop = list(range(r or 8,65,8))
            keep = [k for k in range(1,65) if k not in drop]
            self.assertEqual(len(keep),56)
            self.assertEqual(removal._candidates(r),keep)
            np.testing.assert_array_equal(lags[1+r],np.tile(keep[:6],(2,1)))
            all_dropped.extend(drop)
        self.assertEqual(sorted(all_dropped),list(range(1,65)))

    def test_reproduces_both_original_paths(self):
        y = np.random.default_rng(115).integers(2,size=1600)
        q,cells,lags = removal.bank(y)
        self.assertEqual(q.shape,(9,1600,64))
        self.assertEqual(cells.shape,(9,13))
        self.assertEqual(lags.shape,(9,13,6))
        for a,b in zip((q,cells,lags),roles.bank(y)[:3],strict=True):
            self.assertEqual(a.dtype,np.int64)
            np.testing.assert_array_equal(a[:2],b[[0,3]])
        self.assertTrue(np.all(lags[1:]%8!=np.arange(8)[:,None,None]))
        self.assertTrue(np.all(q[:,:,0]==q[0,:,0]))

    def test_direct_reassignment_and_membership(self):
        bits = np.random.default_rng(402).integers(2,size=527).tolist()
        q,cells,lags = removal.bank(bits)
        for t in (0,128,256,512):
            values = {k:_lag_score(bits[:t],k) for k in range(1,65)}
            order = sorted(values,key=lambda k:(-values[k],k))
            for r in range(8):
                ranked = [k for k in order if k%8!=r][:6]
                a,b = (values[k] for k in ranked[:2])
                base = 0 if a<4 else 4 if a<16 else 8 if a<64 else 12
                expected = base+2*(b>=a/2)+(t>=512)
                np.testing.assert_array_equal(lags[1+r,t//128],ranked)
                self.assertEqual(cells[1+r,t//128],expected)
                for mask in (1,21,42,63):
                    selected = [k for i,k in enumerate(ranked) if mask&(1<<i)]
                    for end in (t,t+11):
                        self.assertEqual(q[1+r,end,mask],_predict(bits[:end],selected))

    def test_current_bit_and_future_hidden(self):
        y = np.random.default_rng(388).integers(2,size=300)
        q,cells,lags = removal.bank(y)
        for cut in (0,127,128,256,299):
            z = y.copy()
            z[cut:] ^= 1
            p,c,l = removal.bank(z)
            np.testing.assert_array_equal(q[:,:cut+1],p[:,:cut+1])
            np.testing.assert_array_equal(cells[:,:cut//128+1],c[:,:cut//128+1])
            np.testing.assert_array_equal(lags[:,:cut//128+1],l[:,:cut//128+1])

    def test_minimum_and_invalid(self):
        np.testing.assert_array_equal(removal.bank([0])[0],32768)
        for bad in ([],np.zeros(1601),[-1],[.5],["0"],[[0]],[np.nan],0):
            with self.assertRaises(ValueError):
                removal.bank(bad)
