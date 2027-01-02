"""Synthetic cross-checks for the independent transition graph reader."""
from copy import deepcopy
from fractions import Fraction
import unittest
from unittest.mock import patch

import numpy as np

from interleave.mix import mixture
from judge import links
from links import replay


def literal(w, history, prefix):
    """Enumerate the alphabet and all three-edge witnesses without sparse lookup."""
    extra = [1 << 20]
    for shift in reversed(range(w)):
        bits = [(v >> shift) & 1 for v in history]
        flips = sum(a != b for a,b in zip(bits,bits[1:]))
        m = max(0,len(bits)-1)
        a = 1 + 2*(m-flips if bits and bits[-1] else flips)
        tree = []
        for n in extra:
            q,r = divmod(n*a,2*m+2)
            one = q+(r>=m+1)
            tree.extend((n-one,one))
        extra = tree
    vertices = range(1 << w)
    x = history[-1] if history else None
    edges = list(zip(history,history[1:]))
    present = set(edges)
    votes = []
    for y in vertices:
        peers = sum(u != x and y != z and (x,z) in present and (u,z) in present and (u,y) in present
                    for u,z in present)
        votes.append([extra[y]+1, history.count(y), edges.count((x,y)), edges.count((y,x)), peers])
    valid = [f"{y:0{w}b}".startswith(prefix) for y in vertices]
    v = np.asarray(votes)
    a,b = v[valid].sum(axis=0),v.sum(axis=0)
    raw = a[4],b[4]
    for k in range(1,5):
        if b[k] == 0:
            a[k],b[k] = (a[0],b[0]) if k==1 else (a[1],b[1])
    degree = sum(u == x for u,z in edges)
    bucket = sum(degree >= threshold for threshold in (1,2,5))
    repeated = bool(edges and edges[-1] in edges[:-1])
    distinct = len({u for u,z in edges if z == x})
    return a,b,4*bucket + 2*repeated + (distinct>=2),raw


class GraphReplay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(9281)
        cls.y = rng.integers(2,size=1600)
        cls.laws = rng.multinomial(4091,[.2]*5,size=(9,16,16)).astype(np.uint16)+1

    def test_alphabet_and_peer_paths(self):
        for w in (2,3,4):
            for history in ([], [0], [0,1,0,0,1,2,3,2,0,1,0,0], [1,2,3,2,3,2,1,1,2,1,1,1,1]):
                origin = replay._Reader(w)
                for y in history:
                    for b in map(int,f"{y:0{w}b}"):
                        origin.disclose(b,origin.choices()[b])
                for y in range(1 << w):
                    reader = deepcopy(origin)
                    prefix = ""
                    for c in f"{y:0{w}b}":
                        choices = reader.choices()
                        for b in (0,1):
                            a,t,ctx,raw = literal(w,history,prefix+str(b))
                            self.assertEqual(choices[b],a.tolist())
                            self.assertEqual(reader.total,t.tolist())
                            self.assertEqual(reader.context,ctx)
                            self.assertEqual(reader.peer_total,raw[1])
                        prefix += c
                        reader.disclose(int(c),choices[int(c)])

    def test_events_credits_and_partial_group(self):
        words = [0,1,2,1,0,3,2,1,2,1,3,2,3,1,2,3,2,0,1,2,2,2,2,2,2,2]
        stream = ''.join(f"{word:03b}" for word in words)+"01"
        y = list(map(int,stream))
        out = replay.replay(y,self.laws[:2])
        events,mass,total,ctx,peers = out["groups"][1]
        credits = np.zeros((16,5),dtype=int)
        for i,event in enumerate(events):
            prefix = stream[3*i:3*i+3]
            hist = words[:i]
            a,b,c,raw = literal(3,hist,prefix)
            self.assertEqual((peers[i],out["peer_totals"][1][i]),raw)
            self.assertEqual(c,ctx[i])
            np.testing.assert_array_equal(mass[i],a)
            np.testing.assert_array_equal(total[i],b)
            if i == len(words):
                self.assertEqual(event,-1)
                continue
            expected = int(words[i] in hist)
            if i and (hist[-1],words[i]) in set(zip(hist,hist[1:])):
                expected = 2
            self.assertEqual(event,expected)
            p = [Fraction(int(t),int(s)) for t,s in zip(a,b,strict=True)]
            for k in range(5):
                if p[k] == max(p):
                    credits[c,k] += 60//p.count(max(p))
        np.testing.assert_array_equal(out["counts"][1],credits)
        np.testing.assert_array_equal(out["counts"][1],replay.counts(y[:-2])[1])
        self.assertTrue(peers.any())
        self.assertEqual(set(events),{-1,0,1,2})

    def test_relabeling(self):
        rng = np.random.default_rng(1801)
        perm = rng.permutation(16).tolist()
        a,b = replay._Reader(4),replay._Reader(4)
        for y in rng.integers(16,size=170).tolist():
            a.begin()
            b.begin()
            self.assertEqual(a.context,b.context)
            self.assertEqual(a.total,b.total)
            for word in range(16):
                self.assertEqual(a.votes(word,1)[1:],b.votes(perm[word],1)[1:])
            self.assertEqual(a.finish(y,a.votes(y,1)),b.finish(perm[y],b.votes(perm[y],1)))

    def test_cross_kernel_agreement(self):
        for y in (self.y,np.zeros(51,dtype=int),np.arange(124)%2,[1]):
            out = replay.replay(y,self.laws)
            c = out["counts"]
            self.assertEqual(c.dtype,np.uint16)
            np.testing.assert_array_equal(c.sum(axis=(1,2)),60*(len(y)//np.arange(2,18)))
            np.testing.assert_array_equal(c,replay.counts(y))
            np.testing.assert_array_equal(c,links.counts(y))
            bank = links.members(links.features(y),self.laws)
            codes = np.column_stack([mixture(y,q) for q in bank.transpose(1,0,2)])
            for name,want in (("members",bank),("codes",codes)):
                self.assertEqual(out[name].dtype,np.int32)
                np.testing.assert_array_equal(out[name],want)
            for w,(events,match,total,ctx,peers) in enumerate(out["groups"],2):
                n = (len(y)+w-1)//w
                self.assertEqual(events.shape,(n,))
                self.assertEqual(ctx.shape,(n,))
                self.assertEqual(total.shape,(n,5))
                self.assertTrue(np.all(match <= total))
                self.assertTrue(np.all(total[:,0] == (1<<20)+(1<<w)))
                self.assertTrue(np.all(peers <= out["peer_totals"][w-2]))
                self.assertEqual(events[-1] == -1,len(y)%w != 0)

    def test_suffix_and_wake(self):
        y = self.y[:649]
        changed = y.copy()
        changed[-1] ^= 1
        a,b = (replay.replay(z,self.laws[:2]) for z in (y,changed))
        for name in ("members","codes"):
            np.testing.assert_array_equal(a[name],b[name])
        def corrupt(state):
            self.assertEqual(state.t,648)
            restored = deepcopy(state)
            restored.readers[0].credits[0][0] += 1
            return restored
        with patch("links.replay.deepcopy",side_effect=corrupt):
            with self.assertRaisesRegex(ArithmeticError,"Wake changed final state"):
                replay.replay(y,self.laws[:1])

    def test_invalid_inputs(self):
        for bits in ([],[1,-1],[0,.5],[[1]],np.zeros(1601)):
            with self.assertRaises(ValueError):
                replay.counts(bits)
            with self.assertRaises(ValueError):
                replay.replay(bits,self.laws)
        bad = self.laws[:1].copy()
        bad[0,0,0,0] = 0
        for tables in (bad,self.laws[0],self.laws[:0],self.laws.astype(int),self.laws+1):
            with self.assertRaises(ValueError):
                replay.replay([0,1],tables)
