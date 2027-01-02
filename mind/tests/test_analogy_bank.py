"""Independent complete-alphabet pricing and data isolation for transformation reuse."""
from collections import Counter,defaultdict
from fractions import Fraction
import unittest

import numpy as np

from interleave.mix import mixture
from judge import analogy


def rounded(n,d,lo,hi):
    return min(hi,max(lo,int(Fraction(n,d)+Fraction(1,2))))


def estimate(h,e,u=1):
    return rounded(2048*65536*(2*h+u),2*e+65536*u,128,32768)


def exhaustive(y,w,foreign,local):
    """Enumerate each word even if it has never occurred or been proposed."""
    laws = foreign.tolist()
    local = local.tolist()
    history = []
    paths = []
    stats = [[0,0] for _ in range(109)]
    alphabet = range(1<<w)
    for offset in range(0,len(y),w):
        t = len(history)
        prev = history[-1] if history else 0
        pairs = list(zip(history,history[1:]))
        edges = Counter(pairs)
        recent = pairs[-128:]
        freq = Counter(history)
        dest = Counter(b for a,b in recent)
        tree = [1<<20]
        for j in reversed(range(w)):
            flips = sum(((a^b)>>j)&1 for a,b in pairs)
            den = 2*max(1,t)
            num = 2*flips+1
            if (prev>>j)&1:
                num = den-num
            one = [(x*num+den//2)//den for x in tree]
            tree = [x for a,b in zip(tree,one,strict=True) for x in (a-b,b)]
        tree = [x+1 for x in tree]
        base = [tree[v]+4096*freq[v]+16384*edges[prev,v] for v in alphabet]

        def transform(mode):
            proposals = defaultdict(list)
            x = history[-2] if mode=='displaced' and recent else prev
            for i,(a,b) in enumerate(recent):
                origin = recent[i-1][0] if mode=='rotated' else a
                if mode!='add':
                    proposals[x^a^b].append((0,origin))
                if mode!='xor':
                    proposals[(x+b-a)%len(alphabet)].append((1,origin))
            labels = {}
            for v,items in proposals.items():
                ops = {k for k,a in items}
                op = 2 if len(ops)==2 else next(iter(ops))
                count = len(items)
                votes = 0 if count==1 else 1 if count<=3 else 2
                dist = min(bin(a^x).count("1") for k,a in items)
                match = 0 if dist==0 else 1 if dist<=w//4 else 2
                support = tree[v]*len(alphabet) >= 2**20+len(alphabet)
                labels[v] = ((((int(v in freq)*3+op)*3+votes)*3+match)*2+support)
            return labels

        full,displaced,xor,add,rotated = map(transform,('full','displaced','xor','add','rotated'))
        masses = []
        exposure = [0]*109
        for v in alphabet:
            b = base[v]
            c = full.get(v,108)
            exposure[c] += b
            def apply(labels):
                return b*laws[0][labels.get(v,108)]
            masses.append([b*max(1,len(full))+int(v in full)*sum(base),
                           b*estimate(*stats[c]), b*local[c],
                           b*max(1,len(recent))+dest[v]*sum(base),
                           apply(full),apply(displaced),
                           *(b*law[c] for law in laws[1:]),
                           apply(xor),apply(add),apply(rotated),tree[v]])
        prefix = 0
        for j,bit in enumerate(y[offset:offset+w].tolist()):
            possible = [v for v in alphabet if v>>(w-j)==prefix]
            upper = [v for v in possible if (v>>(w-j-1))&1]
            paths.append([rounded(65536*sum(masses[v][k] for v in upper),
                                  sum(masses[v][k] for v in possible),1,65535)
                          for k in range(13)])
            prefix = 2*prefix+bit
        if offset+w<=len(y):
            stats[full.get(prefix,108)][0] += 1
            raw = [Fraction(e*65536,sum(base)) for e in exposure]
            left = 65536-sum(map(int,raw))
            priority = sorted(range(109),key=lambda i:(int(raw[i])-raw[i],i))
            for rank,i in enumerate(priority):
                stats[i][1] += int(raw[i])+(rank<left)
            history.append(prefix)
    return paths,stats


class AnalogyBank(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(3126)
        self.laws = self.rng.integers(128,32769,(5,16,109),dtype=np.uint16)

    def test_small_alphabets_all_interventions(self):
        y = self.rng.integers(2,size=277)
        f = analogy.features(y)
        bank = analogy.control_members(f,self.laws[:4],self.laws[4],1)
        counts = analogy.counts(y)
        for k,w in enumerate(range(2,6)):
            expected,credit = exhaustive(y,w,self.laws[:4,k],self.laws[4,k])
            np.testing.assert_array_equal(bank[:,:,k],expected)
            np.testing.assert_array_equal(counts[k],credit)
        self.assertEqual(counts.dtype,np.uint32)
        self.assertEqual(bank.dtype,np.int32)
        for j in (5,9,10,11):
            self.assertTrue((bank[:,4]!=bank[:,j]).any())
        large = np.tile(self.laws,(28,1,1))
        np.testing.assert_array_equal(analogy.members(f,large),
                                      np.tile(bank[:,[4,6,7,8,2]],(1,28,1)))

    def test_eviction_and_coincident_votes(self):
        # At t=129 the earliest edge is still present, at t=130 it is gone.
        words = np.arange(132)
        t,a,b,rotated = analogy._buffer(words)
        for j in (0,1,2,3,129,130,131):
            starts = np.arange(max(0,j-129),max(0,j-1))
            np.testing.assert_array_equal(a[t==j],starts)
            np.testing.assert_array_equal(b[t==j],starts+1)
            np.testing.assert_array_equal(rotated[t==j],np.roll(starts,1))
        # At t=2, x=a=b=0. Both operations vote for the same known word.
        # The 2–3 votes cell becomes 4+ after the next complete word.
        credit = analogy.counts([0]*8)[0]
        self.assertEqual(credit[108,0],2)
        self.assertEqual(credit[54+36+6+1,0],1)
        self.assertEqual(credit[54+36+12+1,0],1)
        # An exactly equal remainder is awarded to the lower cell number.
        test = analogy._credit(np.array([0]),np.array([3]),
                               (np.array([0,0]),np.array([0,1]),np.array([1,1]),np.array([7,3])),False)
        np.testing.assert_array_equal(test[0,[3,7,108],1],[21846,21845,21845])

    def test_reset_and_strict_prefix_causality(self):
        y = self.rng.integers(2,size=337)
        def run(z):
            f = analogy.features(z)
            q = analogy.control_members(f,self.laws[:4],self.laws[4],1)
            r = analogy.controls(f,self.laws[:4],self.laws[4],16,cache=analogy.fixed(f))
            for j,path in enumerate(q.transpose(1,0,2)):
                np.testing.assert_array_equal(mixture(z,path),r[:,j])
            return q,r
        a,b = run(y)
        changed = y.copy()
        changed[271:] ^= 1
        for z in (changed,y[:272],y):
            n = len(y) if z is y else 272
            c,d = run(z)
            np.testing.assert_array_equal(a[:n],c[:n])
            np.testing.assert_array_equal(b[:n],d[:n])
        short = analogy.counts(y[:-1])
        np.testing.assert_array_equal(short[0],analogy.counts(y)[0])
        np.testing.assert_array_equal(short.sum(axis=1),
                                      (336//np.arange(2,18))[:,None]*[1,65536])

    def test_projection_rounding_and_budget(self):
        x = self.rng.integers(41,size=(2,109,2),dtype=np.uint32)
        x[...,1] *= 65536
        labels = list(np.ndindex(2,3,3,3,2))
        for removal in (None,'match','votes','support'):
            z = analogy.normalize(x,volume=5,omit=removal)
            keep = [i for i,f in enumerate(('known','op','votes','match','support')) if f!=removal]
            for i,c in np.ndindex(2,109):
                source = [108] if c==108 else [j for j,r in enumerate(labels)
                                                if all(r[k]==labels[c][k] for k in keep)]
                h,e = map(int,x[i,source].sum(axis=0))
                self.assertEqual(z[i,c],estimate(h,e,5))
            self.assertEqual(z.dtype,np.uint16)
        x = np.zeros((109,2),dtype=np.uint64)
        x[0,1] = 64*800*65536
        x[1,0] = 64*800
        np.testing.assert_array_equal(analogy.normalize(x,8)[:3],[128,32768,2048])
        for u in (0,1.5,9):
            with self.assertRaises(ValueError):
                analogy.normalize(x,volume=u)
        x[0,1] = 2**64-1
        with self.assertRaises(ValueError):
            analogy.normalize(x)
        self.laws[0,0,108] = 0
        with self.assertRaises(ValueError):
            analogy.members(analogy.features([0]),self.laws)
