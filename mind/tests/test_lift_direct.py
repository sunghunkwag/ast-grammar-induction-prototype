"""Streaming verifier against direct synthetic block probabilities."""
from itertools import product
from math import floor
import unittest

import numpy as np

from judge.referee import _LOSS
from lift import direct


def pair(a, b, rule, k):
    m, u = ((0, 0), (1, 0), (1, 1), (1, -1), (-1, 0), (-1, -1))[rule]
    d = (b-m*a) % k
    r = d if d < k//2 else d-k
    return (a+floor(u*r/2)) % k, d


def split(raw, w, rule, cross):
    k = 1 << w
    x, y, z, t = [(raw >> (w*j)) % k for j in (3, 2, 1, 0)]
    a, d = pair(x, y, rule//6, k)
    b, e = pair(z, t, rule//6, k)
    if cross:
        b, e = e, b
    return (*pair(a, b, rule % 6, k), d, e)


def uniform_history(code, observations, k):
    mass = 1
    for value, target in zip(code, zip(*observations)):
        previous = (0, *target)
        changes = [(b-a) % k for a,b in zip(previous, target)]
        mass *= 1 + target.count(value) + changes.count((value-target[-1]) % k)
    return mass


class Streaming(unittest.TestCase):
    def test_inverse(self):
        for k in (4, 8, 16):
            for rule, a, b in product(range(6), range(k), range(k)):
                c, d = pair(a, b, rule, k)
                self.assertEqual(direct._undo(c, d, rule, k), k*a+b)

    def test_full_marginalization(self):
        # Enumerate all 256 raw completions for all 72 maps after prior blocks.
        data = [0xAA, 0x83, 0xF0, 0x22, 0x8B]
        y = np.unpackbits(np.asarray(data, np.uint8))
        for cross in (False, True):
            q = direct.bank(y, cross)[:, 0]
            for j in range(36):
                coords = [split(i, 2, j, cross) for i in range(256)]
                self.assertEqual(len(set(coords)), 256)
                history = [coords[b] for b in data[:-1]]
                p = [uniform_history(z, history, 4) for z in coords]
                self.assertEqual(sum(p), (4+2*len(history))**4)
                for t, bit in enumerate(y[-8:]):
                    mid = len(p)//2
                    num,den = sum(p[mid:]),sum(p)
                    code = max(128, min(65408,(num*65536 + den//2)//den))
                    self.assertEqual(code,q[-8+t,j])
                    p = p[mid:] if bit else p[:mid]

    def test_incomplete_and_changed_suffix(self):
        y = np.random.default_rng(19).integers(2, size=109, dtype=np.uint8)
        for w in (2, 3, 4):
            a = direct.coordinates(y, w)
            self.assertEqual(a.shape, (109//(4*w), 36, 4))
            self.assertEqual(direct.coordinates(y[:1], w).shape, (0, 36, 4))
            for i, row in enumerate(a):
                raw = sum(int(b) << j for j,b in enumerate(y[i*4*w:(i+1)*4*w][::-1]))
                self.assertEqual(row.tolist(), [list(split(raw,w,j,False)) for j in range(36)])
        for cross in (False,True):
            q = direct.bank(y,cross)
            z = y.copy()
            z[73:] ^= 1
            np.testing.assert_array_equal(q[:74],direct.bank(z,cross)[:74])
            np.testing.assert_array_equal(q[:73],direct.bank(y[:73],cross))
            self.assertTrue((q[:8]==32768).all())

    def test_online_wake(self):
        y = np.random.default_rng(0).integers(2, size=713, dtype=np.uint8)
        ids = np.array([29,32,15])
        expected = direct.bank(y)[:,np.arange(3),ids]
        for at in (0,647,648,653):
            np.testing.assert_array_equal(direct.wake(y,ids,at),expected)
        stream = direct._Stream(4, [32])
        for b in y[:653].tolist():
            stream.disclose(b)
        self.assertLess(len(stream.save()),4096)
        self.assertEqual(int(stream.values.sum()),4*(653//16))

    def test_prices_and_restricted_selection(self):
        y = np.random.default_rng(27).integers(2,size=86,dtype=np.uint8)
        a = direct.train(y)
        bank = direct.bank(y)
        for w,j in product(range(3),range(36)):
            self.assertEqual(a[w,j],sum(round_price(b,int(p)) for b,p in zip(y,bank[:,w,j])))
        stats = np.full((2,3,36),50,np.int64)
        stats[0,:,[18,7,28]] = 2
        stats[0,0,17] = 1
        result = direct.fit(stats)
        self.assertEqual(result.tolist(), [[17,7,7],[0,0,0]])
        for mode,expected in (("cross",[17,7,7]), ("single",[12,6,6]), ("no_update",[10,7,7]),
                              ("shallow",[18]*3), ("detail",[7]*3)):
            self.assertEqual(direct.transform(stats,result,mode).tolist(), [expected,[0]*3])
        with self.assertRaises(ValueError):
            direct.transform(stats,result,"unknown")


def round_price(bit, code):
    return floor(_LOSS[code if bit else 65536-code]*(1 << 20)+0.5)
