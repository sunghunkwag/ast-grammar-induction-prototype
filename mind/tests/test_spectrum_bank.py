"""Compare the batched population kernel with full small-alphabet enumeration."""
from collections import Counter
from fractions import Fraction
import unittest

import numpy as np

from judge import spectrum as sp
from interleave.mix import mixture


def exhaustive(y,w,foreign,local,seed):
    """All 12 integer forecasts, including exact uniform-in-class ratios."""
    history = []
    levels = []
    counters = [[0,0] for _ in range(162)]
    perm = np.random.Generator(np.random.PCG64(seed)).permutation(9).tolist()
    paths = []
    alphabet = range(1<<w)
    for offset in range(0,len(y),w):
        bits = y[offset:offset+w].tolist()
        t = len(history)
        freq = Counter(history)
        edges = Counter(zip(history,history[1:]))
        x = history[-1] if history else 0
        levels.append(Counter(freq[v] for v in alphabet))
        hist = levels[t]
        def cell(r):
            small = lambda h: 1+int(hist[r]>h[r])-int(hist[r]<h[r])
            p = int(hist[r]>1)+int(hist[r]>4)
            return (27*min(5,r.bit_length())+9*p+3*small(levels[max(0,t-8)])
                    +small(levels[max(0,t-32)]))
        def online(c):
            a,b = counters[c]
            return min(32768,max(128,(2048*4096*(a+2)+(b+8192)//2)//(b+8192)))
        tokens = [1<<20]
        for j in range(w-1,-1,-1):
            n = max(1,t)
            flips = sum(v for (i,k),v in edges.items() if (i^k)&(1<<j))
            num = 2*flips+1
            if (x>>j)&1:
                num = 2*n-num
            right = [(v*num+n)//(2*n) for v in tokens]
            tokens = [k for v,o in zip(tokens,right) for k in (v-o,o)]
        tables = foreign.tolist()
        plain,no_motion,no_population,no_long = tables
        rows = []
        mass = Counter()
        for v in alphabet:
            r = freq[v]
            c = cell(r)
            prior = tokens[v]+1
            base = prior + 4096*r + 16384*edges[x,v]
            mass[r] += base
            rows.append([r if r else Fraction(1,hist[0]),
                         online(c)*base,int(local[c])*base,base,
                         plain[c]*base,plain[9*(c//9)+perm[c%9]]*base,
                         no_motion[c]*base,no_population[c]*base,no_long[c]*base,
                         plain[c]*(prior+4096*r),
                         plain[c]*(base-prior+1+(1<<(20-w))),
                         Fraction((r+1)*(hist[r+1]+1),hist[r])])
        prefix = 0
        for j,bit in enumerate(bits):
            group = [v for v in alphabet if v>>(w-j)==prefix]
            def code(path):
                total = sum(rows[v][path] for v in group)
                one = sum(rows[v][path] for v in group if (v>>(w-1-j))&1)
                q = Fraction(65536*one,total) + Fraction(1,2)
                return min(65535,max(1,int(q)))
            paths.append([code(k) for k in range(12)])
            prefix = 2*prefix+bit
        if len(bits)==w:
            counters[cell(freq[prefix])][0] += 1
            total = sum(mass.values())
            alloc = {r:4096*a//total for r,a in mass.items()}
            ranking = sorted(mass,key=lambda r:(-(4096*mass[r]%total),r))
            for r in ranking[:4096-sum(alloc.values())]:
                alloc[r] += 1
            for r,num in alloc.items():
                counters[cell(r)][1] += num
            history.append(prefix)
    return np.array(paths),np.array(counters)


class Population(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(382)
        self.tables = self.rng.integers(128,32769,(5,16,162),dtype=np.uint16)

    def test_exhaustive(self):
        y = self.rng.integers(2,size=179)
        f = sp.features(y)
        counts = sp.counts(y)
        bank = sp.control_members(f,self.tables[:4],self.tables[4],7)
        for k,w in enumerate((2,3,4,5)):
            exact,expected = exhaustive(y,w,self.tables[:4,k],self.tables[4,k],7)
            np.testing.assert_array_equal(bank[:,:,k],exact)
            np.testing.assert_array_equal(counts[k],expected)

    def test_prefix_reset_and_cache(self):
        y = self.rng.integers(2,size=315)
        def run(seq):
            f = sp.features(seq)
            b = sp.control_members(f,self.tables[:4],self.tables[4],4)
            return b,sp.controls(f,self.tables[:4],self.tables[4],4,cache=sp.fixed(f))
        a,b = run(y)
        changed = y.copy()
        changed[153:] ^= 1
        c,d = run(changed)
        np.testing.assert_array_equal(a[:154],c[:154])
        np.testing.assert_array_equal(b[:154],d[:154])
        short,prices = run(y[:154])
        np.testing.assert_array_equal(a[:154],short)
        np.testing.assert_array_equal(b[:154],prices)
        np.testing.assert_array_equal(a,run(y)[0])
        for i,path in enumerate(a.transpose(1,0,2)):
            np.testing.assert_array_equal(mixture(y,path),b[:,i])

    def test_quantization_and_pooling(self):
        data = self.rng.integers(2**15,size=(2,162,2),dtype=np.uint32)
        for omit in (None,'movement','population','long'):
            actual = sp.normalize(data,volume=3,omit=omit)
            for i,c in np.ndindex(2,162):
                axes = {None:[], 'movement':[2,3], 'population':[1], 'long':[3]}[omit]
                def key(k):
                    return tuple(int(k)//3**(3-j)%([6,3,3,3][j]) for j in range(4) if j not in axes)
                h,e = map(int,data[i,[j for j in range(162) if key(j)==key(c)]].sum(axis=0))
                value = int(Fraction(2048*4096*(h+6),e+6*4096)+Fraction(1,2))
                self.assertEqual(actual[i,c],min(32768,max(128,value)))
        z = np.zeros((162,2),dtype=np.uint32)
        z[1,1],z[2,0] = 2**20,128
        np.testing.assert_array_equal(sp.normalize(z)[:3],[2048,128,32768])
        with self.assertRaises(ValueError):
            sp.normalize(z,omit='frequency')
        with self.assertRaises(ValueError):
            sp.normalize(z,volume=0)
        with self.assertRaises(ValueError):
            sp.normalize(z.astype(float))

    def test_relabeling_and_histograms(self):
        seq = self.rng.integers(0,16,size=200)
        def arrays(words):
            return sp._snapshot(((words[:,None]>>np.arange(3,-1,-1))&1).ravel(),4)[1]
        a,b = arrays(seq),arrays(self.rng.permutation(16)[seq])
        for idx in [7,8,9,10]:
            np.testing.assert_array_equal(a[idx],b[idx])
        r,size = a[7:9]
        np.testing.assert_array_equal((size*r).sum(axis=1),np.arange(len(seq)))
        np.testing.assert_array_equal(size.sum(axis=1),np.full(len(seq),16))

    def test_long_constant_and_tail(self):
        y = np.ones(1600,dtype=np.int64)
        counts = sp.counts(y)
        self.assertEqual(counts.dtype,np.uint32)
        np.testing.assert_array_equal(counts.sum(axis=1),(1600//np.arange(2,18))[:,None]*[1,4096])
        np.testing.assert_array_equal(counts[-1],sp.counts(y[:1598])[-1])
        f = sp.features(y)
        laws = np.full((2,16,162),32768,dtype=np.uint16)
        laws[1] = 128
        m = sp.members(f,laws)
        np.testing.assert_array_equal(m[:,0],m[:,1])
        np.testing.assert_array_equal(m[:,0],sp.fixed(f)[:,2])
        self.assertTrue(((m>=1)&(m<=65535)).all())
        laws[1,0,0] = 0
        with self.assertRaises(ValueError):
            sp.members(f,laws)
