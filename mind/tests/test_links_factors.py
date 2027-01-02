"""Compare graph loss attribution against exhaustive small-alphabet pricing."""
from collections import Counter
from fractions import Fraction
from math import log2
import unittest

import numpy as np

from links import factors, replay


def exhaustive(words, width, weights):
    """Rebuild the entire next-word distribution from each observed prefix."""
    alphabet = range(1 << width)
    costs = np.zeros((weights.shape[1],3,3))
    for t,word in enumerate(words):
        past = words[:t]
        x = past[-1] if t else 0
        edges = Counter(zip(past,past[1:]))
        count = Counter(past)
        # Expand both children at every node, including never observed leaves.
        tokens = [1 << 20]
        den = 2*max(t,1)
        for j in reversed(range(width)):
            changes = sum(n for (a,b),n in edges.items() if (a ^ b) & (1 << j))
            num = 2*changes+1
            if x & (1 << j):
                num = den-num
            ones = [(v*num+den//2)//den for v in tokens]
            tokens = [q for v,k in zip(tokens,ones) for q in (v-k,k)]
        base = [v+1 for v in tokens]
        freq = [count[y] for y in alphabet] if t else base
        direct = [edges[x,y] for y in alphabet]
        reverse = [edges[y,x] for y in alphabet]
        peers = [sum(1 for u in alphabet for z in alphabet if u!=x and z!=y
                     and (x,z) in edges and (u,z) in edges and (u,y) in edges)
                 for y in alphabet]
        ballots = [base,freq]+[row if any(row) else freq for row in (direct,reverse,peers)]
        event = [0 if not count[y] else 1+int((x,y) in edges) for y in alphabet]
        for k,law in enumerate(weights[t].tolist()):
            p = [sum(Fraction(w*row[y],4096*sum(row)) for row,w in zip(ballots,law))
                 for y in alphabet]
            assert sum(p)==1
            ids = [y for y in alphabet if event[y]==event[word]]
            a = sum(p[y] for y in ids)
            b = sum(p[y] for y in ids if count[y]==count[word])
            costs[k,event[word]] += [-log2(a),-log2(b/a),-log2(p[word]/b)]
    return costs


class FactorPrices(unittest.TestCase):
    def example(self,words,width,tail=""):
        bits = "".join(f"{x:0{width}b}" for x in words)+tail
        y = np.array(list(map(int,bits)))
        table = np.empty((1,16,16,5),dtype=np.uint16)
        table[:] = [512,512,1024,1024,1024]
        group = replay.replay(y,table)["groups"][width-2]
        rng = np.random.default_rng(518)
        weights = (1+rng.multinomial(4091,[.1,.2,.25,.15,.3],size=(len(words),3))).astype(np.uint16)
        return y,width,weights,group

    def test_all_factors(self):
        # A shared neighbor, a self-loop and several groups with tied counts.
        for width,words in [(2,[0,1,2,3,2,0,1,2,0,0,0,3,2]),
                            (3,[4,0,1,2,1,2,3,0,3,0,4,1,3,4,0,1])]:
            args = self.example(words,width)
            out = factors.price(*args)
            self.assertEqual(out.shape,(3,3,3))
            self.assertEqual(out.dtype,np.float64)
            np.testing.assert_allclose(out,exhaustive(words,width,args[2]),atol=1e-11,rtol=0)

    def test_empty_events_and_first_word(self):
        out = factors.price(*self.example([6],3))
        np.testing.assert_allclose(out[:,0],[[0,0,3]]*3,atol=1e-12)
        np.testing.assert_array_equal(out[:,1:],np.zeros((3,2,3)))

    def test_partial_tail_has_no_cost(self):
        words = [6,2,7,6,2,2,2,0]
        complete = factors.price(*self.example(words,3))
        for suffix in ("0","11"):
            args = self.example(words,3,suffix)
            self.assertEqual(args[-1][0][-1],-1)
            np.testing.assert_array_equal(factors.price(*args),complete)

    def test_disagreement_with_realized_word(self):
        args = self.example([4,0,1,2,1,2,3,0,3],3)
        args[-1][1][-1,0] += 1
        with self.assertRaises(ValueError):
            factors.price(*args)

    def test_mixed_widths_and_report(self):
        rng = np.random.default_rng(13193)
        y = rng.integers(2,size=224)
        widths = np.array([2,2,4,8,8,8,16,16])
        laws = factors.links.normalize(rng.integers(100,size=(140,16,16,5)))
        p = factors.sample(y,laws,widths)
        self.assertEqual(p.shape,(8,3,3,3))
        groups = replay.replay(y,laws[:1])["groups"]
        counts = np.stack([np.bincount(groups[w-2][0],minlength=3) for w in widths])
        x = dict(counts=np.stack([counts]*9),prices=np.ones((9,8,3,11)),
                 widths=np.tile(widths,(9,1)),nodes=np.zeros((9,8,8)))
        x["nodes"][...,5] = p[:,0,1].sum(axis=-1)
        pp = np.stack([p]*9)
        d = dict(result=factors.analyze(x,pp),cpu_s=1.,elapsed_s=1.)
        self.assertIn("Class minus rest",factors.render(d,x,pp))
        x["nodes"][3,4,5] += .001
        with self.assertRaisesRegex(ValueError,"Independent"):
            factors.analyze(x,pp)
