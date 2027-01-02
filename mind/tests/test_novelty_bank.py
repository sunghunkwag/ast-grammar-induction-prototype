"""Synthetic exhaustive token checks and independent sequential event pricing."""
from collections import Counter
import unittest

import numpy as np

from interleave.mix import mixture
from judge import novelty as n


def bits(words, w):
    return np.array([int(b) for x in words for b in format(x, f"0{w}b")])


def branch(labels, code):
    """Walk the binary tree using only the list of legal event leaves."""
    p = [0.]*5

    def descend(leaves, weight):
        if len(leaves) == 1:
            p[leaves[0]] = weight
            return
        node, split = {(0,1,2,3,4):(0,1), (1,2,3,4):(1,2), (1,2):(2,1), (3,4):(3,1)}[leaves]
        left, right = leaves[:split], leaves[split:]
        if not labels.intersection(left):
            descend(right, weight)
        elif not labels.intersection(right):
            descend(left, weight)
        else:
            descend(left, weight*int(code[node])/256)
            descend(right, weight*(256-int(code[node]))/256)

    descend((0,1,2,3,4), 1.)
    return p


def literal(history, w):
    """Enumerate every value and allocate tokens along the entire binary tree."""
    seen = Counter(history)
    age = {x:history[::-1].index(x)+1 for x in seen}
    labels = []
    for x in range(1 << w):
        if x not in seen:
            labels.append(0)
        elif age[x] <= 4:
            labels.append(1 if age[x] == 1 else 2)
        else:
            labels.append(3 if seen[x] > 1 else 4)
    mass = [1 << 20]
    for pos in reversed(range(w)):
        one = sum(((u ^ v) >> pos) & 1 for u,v in zip(history,history[1:]))
        den = 2*max(1,len(history))
        num = 2*one+1
        if history and (history[-1] >> pos) & 1:
            num = den-num
        new = []
        for total in mass:
            r = (2*num*total+den)//(2*den)
            new.extend((total-r,r))
        mass = new
    return labels, [v+1 for v in mass]


def literal_mass(labels, tokens, w, x, j):
    nvalues = 1 << (w-j-1)
    first = x//(2*nvalues)*(2*nvalues)
    pair = [[0]*5 for _ in range(2)]
    for val in range(first,first+2*nvalues):
        pair[(val-first)//nvalues][labels[val]] += tokens[val]
    return pair


def price(pair, totals, prob):
    a,b = [sum(prob[k]*v/total for k,(v,total) in enumerate(zip(c,totals)) if total)
           for c in pair]
    return min(65535,max(1,int(b/(a+b)*65536+.5)))


class NoveltyBank(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(8471)
        cls.y = rng.integers(2, size=309)
        cls.foreign, cls.local = rng.integers(1,256,size=(2,16,32,4),dtype=np.uint8)
        cls.f = n.features(cls.y)

    def test_exhaustive_alphabets_and_prefixes(self):
        for w in range(2,6):
            size = 1 << w
            history = [0,1,0,3,2,2,1,1]
            words = np.vstack([bits([x],w) for x in range(size)])
            labels, mass = literal(history,w)
            table = self.foreign[w-2]
            for x,word in enumerate(words):
                y = np.r_[bits(history,w),word]
                row = n._record(y,w)
                choices = table[row["context"]]
                prob = branch(set(labels),choices[-1])
                for flat in (0,1):
                    weights = [1]*size if flat else mass
                    totals = [sum(v for k,v in zip(labels,weights) if k == i) for i in range(5)]
                    codes = n._predict(row,choices[:,None],flat=flat)
                    for j in range(w):
                        pair = literal_mass(labels,weights,w,x,j)
                        np.testing.assert_array_equal(row["mass"][flat,:,j-w],pair)
                        np.testing.assert_array_equal(row["total"][flat,j-w],totals)
                        self.assertEqual(codes[j-w,0],price(pair,totals,prob))

    def test_counts_context_and_online_likelihood(self):
        # Repeats at all four return types, novelty bursts and full occupancy.
        w = 4
        words = [1, 1, 0, 1, 3, 4, 5, 6, 0, 6, 4, 1, 1, *range(16), 10, 0, 9, 0, 8]
        y = np.r_[bits(words,w), [0,1,1]]
        row = n._record(y,w)
        desired = np.zeros((32,4,2),dtype=int)
        prior = []
        for i,x in enumerate(words):
            labels,_ = literal(words[:i],w)
            novel = prior[-8:].count(0)
            recent = min(3,prior[-1]) if prior else 0
            hist = Counter(words[:i])
            half = bool(hist) and sum(v>1 for v in hist.values())*2 >= len(hist)
            ctx = sum(novel >= z for z in (1,2,4))*8 + recent*2 + half
            self.assertEqual(row["context"][i],ctx)
            expected = [min(255,max(1,int((l+1)*256/(l+r+2)+.5))) for l,r in desired[ctx]]
            np.testing.assert_array_equal(row["online"][i],expected)
            leaf = labels[x]
            for node,(left,right) in enumerate([({0},{1,2,3,4}),({1,2},{3,4}),({1},{2}),({3},{4})]):
                if left.intersection(labels) and right.intersection(labels) and leaf in left | right:
                    desired[ctx,node,int(leaf in right)] += 1
            prior.append(leaf)
        self.assertEqual(set(prior),set(range(5)))
        np.testing.assert_array_equal(n.counts(y)[w-2],desired)
        np.testing.assert_array_equal(n.counts(y[:-3])[w-2],desired)

    def test_forced_paths(self):
        for y in ([0,0,1,0], [0]*57, bits([0,1,2,3,1,1,1,1,2],2)):
            row = n._record(n._bits(y),2)
            tables = np.stack([np.full_like(row["online"],v) for v in [1,128,255]],axis=1)
            p = np.stack(n._leaves(row,tables),axis=2)
            for g in range(len(p)):
                labels = set(row["total"][0,2*g].nonzero()[0])
                for i,code in enumerate(tables[g]):
                    np.testing.assert_array_equal(p[g,i],branch(labels,code))
        self.assertTrue((p[-1,:,0] == 0).all())
        self.assertTrue((p[0,:,0] == 1).all())

    def test_controls_cache_permutation_and_substitutions(self):
        cache = n.fixed(self.f)
        q = n.control_members(self.f,self.foreign,self.local,14,cache=cache)
        self.assertEqual(q.shape,(len(self.y),10,16))
        perm = np.random.default_rng(14).permutation(32)
        laws = np.stack([self.local,self.foreign,self.foreign[:,perm],np.full_like(self.local,128)])
        np.testing.assert_array_equal(q[:,[2,4,5,9]],n.members(self.f,laws))
        np.testing.assert_array_equal(q[:,[0,1,3,9]],cache)
        mixed = np.column_stack([mixture(self.y,np.ascontiguousarray(a)) for a in q.transpose(1,0,2)])
        np.testing.assert_array_equal(mixed,n.controls(self.f,self.foreign,self.local,14))
        self.assertTrue(all(np.any(col != mixed[:,4]) for col in np.delete(mixed,4,axis=1).T))
        for k,row in enumerate(self.f["rows"]):
            law = self.foreign[k,row["context"]]
            for column,subset in [(6,slice(0,1)), (7,slice(1,None))]:
                blend = law.copy()
                blend[:,subset] = row["online"][:,subset]
                np.testing.assert_array_equal(q[:,column,k],n._predict(row,blend[:,None])[:,0])
            np.testing.assert_array_equal(q[:,8,k],n._predict(row,law[:,None],flat=True)[:,0])

    def test_changed_suffix_and_reset(self):
        def run(y):
            return n.control_members(n.features(y),self.foreign,self.local,5)
        original = run(self.y)
        for k in (0, 9, 71, 234, 307):
            changed = self.y.copy()
            changed[k:] ^= 1
            np.testing.assert_array_equal(run(changed)[:k+1],original[:k+1])
        np.testing.assert_array_equal(run(self.y),original)
        self.assertTrue((original[0] == 32768).all())

    def test_quantization_and_limits(self):
        c = np.array([[0,510],[510,0],[300,210],[0,0]])
        # Exact ties round up, with extreme branches clipped to the open grid.
        np.testing.assert_array_equal(n.normalize(c),[1,255,151,128])
        np.testing.assert_array_equal(n.normalize(c*8,8),n.normalize(c))
        for bad in ([],[-1],[0,2],[1]*1601,[[1,0]]):
            with self.assertRaises(ValueError):
                n.features(bad)
        for v in (0,9,-1,.24):
            with self.assertRaises(ValueError):
                n.normalize(c,v)
        for bad in (np.zeros((1,16,32,4),np.uint8),self.foreign,self.foreign[None].astype(int)):
            with self.assertRaises(ValueError):
                n.members(self.f,bad)
        y = np.ones(1600,dtype=int)
        q = n.members(n.features(y),self.foreign[None])
        self.assertTrue(((q >= 1) & (q <= 65535)).all())


if __name__ == "__main__":
    unittest.main()
