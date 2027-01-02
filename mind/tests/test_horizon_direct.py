"""Scalar reference checks for the independent horizon replay, on generated bits only."""
from fractions import Fraction
import unittest

import numpy as np

from horizon import direct as d


def stream(n=256):
    return np.random.default_rng(60847).integers(0,2,n,dtype=np.uint8)


def reference(y,w,key):
    """Price one width with dictionaries, exact fractions and no vector operations."""
    visits = {}
    total = {}
    history = [0]*16
    issued = []
    for t in range(len(y)):
        pos = t%w
        prev = int(y[t-w]) if t>=w else 0
        bit = int(y[t])
        r,j = key(history)
        n,s = visits.get((pos,r),(0,0))
        N,S = total.get(pos,(0,0))
        p = (s+Fraction(2*S+1,N+1))/(n+2)
        one = 1-p if prev else p
        issued.append(min(65024,max(512,int(65536*one+Fraction(1,2)))))
        v = bit^prev
        total[pos] = N+1,S+v
        m,f = visits.get((pos,j),(0,0))
        visits[pos,j] = m+1,f+v
        history = [v]+history[:15]
    return issued


def table(y):
    """Loop over closed outcomes and derive the signed matrix without prefix padding."""
    n = len(y)-40
    result = np.zeros((4,16,16),np.int64)
    for w in range(2,18):
        z = [2*(int(b)^int(y[t-w] if t>=w else 0))-1 for t,b in enumerate(y)]
        x = np.array([z[t-16:t][::-1] for t in range(33,len(y)-7)])
        a = np.array([z[t:t+8] for t in range(33,len(y)-7)])
        for k,target in enumerate((a,a[(np.arange(n)+n//2)%n],a[:,:1],a[:,1:])):
            c = n*x.T@target-np.outer(x.sum(axis=0),target.sum(axis=0))
            result[k] += c@c.T
    for row in result:
        trace = int(row.trace())
        if trace:
            for ix in np.ndindex(16,16):
                row[ix] = (Fraction((1<<24)*int(row[ix]),trace)+Fraction(1,2))//1
    return result


class Replay(unittest.TestCase):
    def test_delayed_statistics(self):
        self.assertFalse(d.train(stream(40)).any())
        self.assertFalse(d.train(stream(41)).any())
        for n in (77,128,1024):
            np.testing.assert_array_equal(d.train(stream(n)),table(stream(n)))

    def test_constant_and_axis(self):
        data = d.train(np.zeros(128,dtype=np.uint8))
        self.assertFalse(data.any())
        np.testing.assert_array_equal(d.fit(data),np.broadcast_to(d.axis(),data.shape))
        diag = np.diag(np.arange(16))
        np.testing.assert_array_equal(d.fit(diag),d.axis()[::-1,::-1])

    def test_negative_rounding_and_overflow(self):
        vals = np.array([10**7,-10**7]+[1]*14,dtype=np.int64)
        g = np.outer(vals,vals)
        n = int(g.trace())
        p = d._scale(g)
        for i,j in np.ndindex(16,16):
            expected = (Fraction(int(g[i,j])*(1<<24),n)+Fraction(1,2))//1
            self.assertEqual(int(p[i,j]),expected)

    def test_spectral_projection(self):
        stats = d.train(stream(192))
        p = d.fit(stats)
        self.assertEqual(p.dtype,np.int64)
        for g,b in zip(stats,p,strict=True):
            stable = g+np.diag(np.arange(16,0,-1))/1024
            v = np.linalg.eigh(stable)[1][:,-4:]
            np.testing.assert_array_equal(b,np.floor(4096*(v@v.T)+.5))
        a = 2*np.random.default_rng(89431).integers(0,2,(16,4))-1
        q = np.linalg.qr(a)[0]
        np.testing.assert_array_equal(d.random_map(),np.floor(4096*(q@q.T)+.5))

    def test_control_widths(self):
        y = stream(263)
        c = d.controls(y)
        self.assertEqual(c.shape,(len(y),5,16))
        self.assertEqual(c.dtype,np.int32)
        np.testing.assert_array_equal(c[:128,0],c[:128,1])
        for col,func in ((1,lambda h:(tuple(h[:4]),)*2),
                         (3,lambda h:(tuple(h),)*2),(4,lambda h:(0,1))):
            for w in (2,5,14,17):
                np.testing.assert_array_equal(c[:,col,w-2],reference(y,w,func))
        for n in (128,256):
            rule = d.fit(d.train(y[:n])[0])[None]
            standalone = d.members(y,rule)
            np.testing.assert_array_equal(c[n:n+128,0],standalone[n:n+128,0])

    def test_read_write(self):
        y = stream(152)
        row = d.random_map()
        def projected(h):
            return tuple(row[:4]@(2*np.asarray(h)-1)>0)
        for mode in ("read","write","horizon"):
            codes = d.members(y,row[None],mode)
            def key(h):
                identity = tuple(h[:4])
                r = projected(h)
                return identity if mode=="write" else r, identity if mode=="read" else r
            for w in (2,6,17):
                np.testing.assert_array_equal(codes[:,0,w-2],reference(y,w,key))

    def test_wake(self):
        y = stream(1024)
        p = np.stack((d.axis(),d.random_map()))
        for mode in ("read","write","horizon"):
            q = d.members(y,p,mode)
            for t in (15,33,648):
                np.testing.assert_array_equal(q,d.members(y,p,mode,wake=t))

    def test_suffix(self):
        y = stream(288)
        q = d.controls(y)
        for cut in (32,127,128,132,255,256):
            other = y.copy()
            other[cut:] ^= 1
            np.testing.assert_array_equal(q[:cut+1],d.controls(other)[:cut+1])

    def test_axes_and_ties(self):
        y = stream(128)
        a = d.addresses(y,np.stack([d.axis(),np.zeros((16,16),np.int64)]))
        self.assertFalse(a[:,1].any())
        for w in range(2,18):
            nibble = 0
            for t in range(len(y)):
                self.assertEqual(a[t,0,w-2],nibble)
                delta = int(y[t])^int(y[t-w] if t>=w else 0)
                nibble = delta*8+nibble//2

    def test_invalid(self):
        with self.assertRaises(ValueError):
            d.train([0,1,2])
        with self.assertRaises(ValueError):
            d.members(stream(),d.axis()[None],wake=256)
        with self.assertRaises(ValueError):
            d.fit(np.ones((16,4),int))
        with self.assertRaises(ValueError):
            d.members(stream(),d.axis()[None],"wrong")
