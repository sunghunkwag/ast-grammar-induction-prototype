"""Small alphabet checks with explicit words and exact rational arithmetic."""
from collections import Counter
from fractions import Fraction
import unittest

import numpy as np

from interleave.mix import mixture
from judge import gaps


def factor(h, n, hits, trials, v):
    p = Fraction(hits+v, trials+4*v)
    value = 2048*(h+8*v*p)/((n+8*v)*p)
    return min(32768, max(128, int(value+Fraction(1, 2))))


def exhaustive(y, w, foreign, local):
    words = []
    times = {}
    credit = [[0,0] for _ in range(151)]
    plain, no_rel, no_spread, no_age = foreign.tolist()
    alphabet = range(1<<w)
    paths = []
    for offset in range(0,len(y),w):
        t = len(words)
        x = words[-1] if t else 0
        edges = Counter(zip(words,words[1:]))
        bits = y[offset:offset+w].tolist()
        tokens = [1<<20]
        for j in range(w-1,-1,-1):
            den = 2*max(1,t)
            changes = sum(1 for a,b in zip(words,words[1:]) if ((a^b)>>j)&1)
            num = 2*changes+1
            if (x>>j)&1:
                num = den-num
            right = [(v*num+den//2)//den for v in tokens]
            tokens = [k for v,o in zip(tokens,right) for k in (v-o,o)]

        def clock(v, rotate=False):
            r = len(times.get(v, []))
            if r < 2:
                return 150
            age = t-times[v][-1]
            peers = [k for k in times if len(times[k]) == r]
            donor = peers[peers.index(v)-1] if rotate else v
            seq = times[donor][-4:]
            waits = sorted(b-a for a,b in zip(seq,seq[1:]))
            g = waits[len(waits)//2]
            spread = 0 if waits[0] == waits[-1] else (1 if waits[-1] <= 2*waits[0] else 2)
            u = 0 if 2*age < g else 1 if age < g else 2 if age == g else 3 if age <= 2*g else 4
            return (75 if r >= 4 else 0) + 15*min(4,age.bit_length()-1) + 5*spread + u

        def online(c):
            if c == 150:
                return 2048
            pool = credit[15*(c//15):15*(c//15+1)]
            h,n = map(sum,zip(*pool))
            return factor(*credit[c],h,n,1)

        masses = []
        for v in alphabet:
            r = len(times.get(v, []))
            c = clock(v)
            base = tokens[v]+1 + 4096*r + 16384*edges[x,v]
            recent = 1024//(t-times[v][-1]) if r else 0
            masses.append([1+(1<<w)*recent, base*online(c), base*int(local[c]), base,
                           base*plain[c],base*plain[clock(v,True)],base*no_rel[c],
                           base*no_spread[c],base*no_age[c],plain[c]*(base-16384*edges[x,v]),
                           plain[c]*(base-tokens[v]+(1<<(20-w))),1+(1<<w)*r])
        prefix = 0
        for j,bit in enumerate(bits):
            group = [v for v in alphabet if v>>(w-j) == prefix]
            def code(k):
                total = sum(masses[v][k] for v in group)
                one = sum(masses[v][k] for v in group if (v>>(w-j-1))&1)
                return min(65535,max(1,int(Fraction(65536*one,total)+Fraction(1,2))))
            paths.append([code(k) for k in range(12)])
            prefix = 2*prefix + bit
        if len(bits) == w:
            for v in times:
                c = clock(v)
                if c != 150:
                    credit[c][1] += 1
                    credit[c][0] += int(prefix == v)
            words.append(prefix)
            times.setdefault(prefix,[]).append(t)
    return paths,credit


class ClockBank(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(891)
        self.tables = self.rng.integers(128,32769,(5,16,151),dtype=np.uint16)
        self.tables[...,150] = 2048

    def test_all_controls_and_rotated_clocks(self):
        y = self.rng.integers(2,size=277)
        f = gaps.features(y)
        counts = gaps.counts(y)
        bank = gaps.control_members(f,self.tables[:4],self.tables[4],17)
        self.assertTrue((bank[:,4] != bank[:,5]).any())
        for k,w in enumerate((2,3,4,5)):
            reference,credit = exhaustive(y,w,self.tables[:4,k],self.tables[4,k])
            np.testing.assert_array_equal(bank[:,:,k],reference)
            np.testing.assert_array_equal(counts[k],credit)
        laws = np.tile(self.tables,(28,1,1))
        a = gaps.members(f,laws)
        np.testing.assert_array_equal(a,np.tile(bank[:,[4,6,7,8,2]],(1,28,1)))

    def test_suffix_reset_and_mixture(self):
        y = self.rng.integers(2,size=255)
        def run(bits):
            f = gaps.features(bits)
            a = gaps.control_members(f,self.tables[:4],self.tables[4],9)
            b = gaps.controls(f,self.tables[:4],self.tables[4],194,cache=gaps.fixed(f))
            for k,path in enumerate(a.transpose(1,0,2)):
                np.testing.assert_array_equal(mixture(bits,path),b[:,k])
            return a,b
        a,b = run(y)
        changed = y.copy()
        changed[112:] ^= 1
        for seq in (changed,y[:113],y):
            n = 113 if seq is not y else len(y)
            c,d = run(seq)
            np.testing.assert_array_equal(a[:n],c[:n])
            np.testing.assert_array_equal(b[:n],d[:n])

    def test_censored_wait_and_relabeling(self):
        # After 0 appears twice, the last 3 complete words accrue exposure
        # for 0. The unfinished sixth word cannot update any clock.
        y = np.array([0,0,0,0,0,1,1,0,1,1,0])
        counts = gaps.counts(y)
        self.assertEqual(counts.dtype,np.uint32)
        np.testing.assert_array_equal(counts[0].sum(axis=0),[0,3])
        np.testing.assert_array_equal(counts[0],gaps.counts(y[:-1])[0])
        words = self.rng.integers(16,size=200)
        def credits(seq):
            bits = ((seq[:,None] >> np.arange(3,-1,-1)) & 1).ravel()
            return gaps.counts(bits)[2]
        np.testing.assert_array_equal(credits(words),credits(self.rng.permutation(16)[words]))
        all_one = np.ones(1600,dtype=np.uint8)
        expected = (1600//np.arange(2,18)-2)[:,None]*[1,1]
        np.testing.assert_array_equal(gaps.counts(all_one).sum(axis=1),expected)

    def test_projections_and_bounds(self):
        data = self.rng.integers(70,size=(2,151,2),dtype=np.uint32)
        data[...,1] += data[...,0]
        data[:,150] = 0
        indices = list(np.ndindex(2,5,3,5))
        for omit in (None,'age','spread','relative'):
            actual = gaps.normalize(data,volume=5,omit=omit)
            keep = [i for i,a in enumerate(('count','age','spread','relative')) if a != omit]
            for i,c in np.ndindex(2,150):
                def pooled(axes):
                    cells = [j for j,coord in enumerate(indices)
                             if all(coord[k] == indices[c][k] for k in axes)]
                    return tuple(map(int,data[i,cells].sum(axis=0)))
                ref = factor(*pooled(keep), *pooled([k for k in keep if k < 2]),5)
                self.assertEqual(actual[i,c],ref)
            self.assertTrue((actual[:,150] == 2048).all())
        z = np.zeros((151,2),dtype=np.uint64)
        z[0,1], z[1,:] = 64*800*113, 64*800
        np.testing.assert_array_equal(gaps.normalize(z,8)[:3],[128,32768,2048])
        for v in (0,1.5,9):
            with self.assertRaises(ValueError):
                gaps.normalize(z,volume=v)
        z[0,1] = 2**64-1
        with self.assertRaises(ValueError):
            gaps.normalize(z)
        self.tables[0,0,150] = 128
        with self.assertRaises(ValueError):
            gaps.members(gaps.features([1]),self.tables)
