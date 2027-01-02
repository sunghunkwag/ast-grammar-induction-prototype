"""Compare the bit-set audit with literal searches over lists of earlier changes."""
from copy import deepcopy
from math import log2
import unittest
from unittest.mock import patch

import numpy as np

from partial import replay


def reference(y,w,mode):
    """Enumerate matching full changes in ordinary bit strings."""
    raw = "".join(map(str,y.tolist()))
    n = len(raw)
    history = []
    previous = None
    stats = np.zeros((36,17),dtype=np.int64)
    codes = np.full((n,17),32768,dtype=np.int64)
    cells = np.zeros(n,dtype=int)
    online = np.full(n,32768,dtype=int)

    def estimate(words,j):
        k = sum(int(word[j]) for word in words)
        return int(65536*(k+.5)/(len(words)+1)+.5)

    for start in range(0,n,w):
        word = raw[start:start+w]
        if previous is None:
            previous = word
            continue
        a = previous
        if mode=="raw":
            a = "0"*w
        if mode=="displaced":
            a = a[1:]+a[0]
        change = "".join(str(int(a[i])^int(x)) for i,x in enumerate(word))
        old = stats.copy()
        for j,bit in enumerate(word):
            ends = []
            for depth in range(j,0,-1):
                if mode=="short" and depth>2 or mode=="exact" and depth!=j:
                    continue
                ends = [z for z in history if z[j-depth:j]==change[j-depth:j]]
                if ends:
                    break
            if not ends:
                ends,depth = history,0
            s,l = estimate(history,j),estimate(ends,j)
            d = 0 if depth<2 else 1 if depth<4 else 2 if depth<8 else 3
            c = 0 if len(ends)<2 else 1 if len(ends)<8 else 2
            b = 0 if abs(l-s)<4096 else 1 if abs(l-s)<16384 else 2
            cell = cells[start+j] = 9*d+3*c+b
            for k in range(17):
                p = int(((16-k)*s+k*l)/16+.5)
                q = codes[start+j,k] = p if a[j]=="0" else 65536-p
                if len(word)==w:
                    given = q if bit=="1" else 65536-q
                    stats[cell,k] += int(-log2(given/65536)*(1<<20)+.5)
            best = min(range(17),key=lambda k:old[cell,k]+16384*(8-k)**2)
            online[start+j] = codes[start+j,best]
        history.append(change)
        previous = word
    return codes,cells,stats,online


class IndependentReplay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(490211)
        cls.bits = rng.integers(2,size=1600)
        cls.laws = rng.integers(17,size=(9,16,36),dtype=np.uint8)

    def test_historical_costs(self):
        y = self.bits[:159]
        actual = replay.counts(y)
        self.assertEqual(actual.dtype,np.int64)
        for w in range(2,18):
            oracle = reference(y,w,"normal")
            np.testing.assert_array_equal(actual[w-2],oracle[2])
        # Every complete change contributes one price per bit for every k.
        costs = replay.counts(np.ones(24,dtype=int))
        self.assertEqual(costs[10,0].tolist(),[12*(1<<20)]*17)
        self.assertFalse(costs[11:].any())

    def test_forecasts_and_interventions(self):
        y = self.bits[:345]
        panel,local = self.laws[:4],self.laws[5]
        cache = replay.prepare(y)
        q = replay.controls(y,panel,local,cache)
        self.assertEqual(q.shape,(len(y),13,16))
        self.assertEqual(q.dtype,np.int32)
        self.assertTrue(np.all((q>0)&(q<65536)))
        for w in (2,3,5,8,14,17):
            t,i = np.arange(len(y)),w-2
            codes,cells,_,online = reference(y,w,"normal")
            paths = [codes[:,0],online,codes[t,local[i,cells]],codes[:,8],
                     codes[t,panel[0,i,cells]],None]
            paths.extend(codes[t,law[i,cells]] for law in panel[1:])
            paths.extend([None,None,None,codes[:,16]])
            for col,mode in ((5,"displaced"),(9,"short"),(10,"exact"),(11,"raw")):
                values,keys,_,_ = reference(y,w,mode)
                paths[col] = values[t,panel[0,i,keys]]
            np.testing.assert_array_equal(q[:,:,i],np.column_stack(paths))
        with self.assertRaises(ValueError):
            replay.controls(1-y,panel,local,cache)

    def test_suffix_invariance_and_reset(self):
        y = self.bits[:217]
        z = y.copy()
        z[121:] ^= 1
        def audit(bits):
            return replay.controls(bits,self.laws[:4],self.laws[4])
        original = audit(y)
        np.testing.assert_array_equal(original[:122],audit(z)[:122])
        np.testing.assert_array_equal(original[:122],audit(y[:122]))
        np.testing.assert_array_equal(original,audit(y))

    def test_posterior_and_feature_copy(self):
        r = replay.replay(self.bits,self.laws)
        for name in ("S","L","cell","anchor"):
            self.assertEqual(r[name].shape,(1600,16))
            self.assertEqual(r[name].dtype,np.int64)
        self.assertEqual(replay.posterior(self.bits,r["members"],r["codes"]),14400)
        r["codes"][0,0] += 1
        self.assertEqual(replay.posterior(self.bits,r["members"][:,:1],r["codes"][:,:1]),1600)
        r["codes"][0,0] += 1
        with self.assertRaises(ArithmeticError):
            replay.posterior(self.bits,r["members"],r["codes"])

    def test_checkpoint_disagreement(self):
        def damaged(reader):
            other = deepcopy(reader)
            other.n += 1
            return other
        with patch.object(replay,"deepcopy",side_effect=damaged):
            with self.assertRaises(ArithmeticError):
                replay.replay(self.bits[:649],self.laws[:1])

    def test_invalid_inputs(self):
        for bits in ([],[0,1,-1],[2],np.ones(1601),[[0]]):
            with self.assertRaises(ValueError):
                replay.counts(bits)
        for law in (self.laws[0],self.laws[:0],self.laws+17,self.laws.astype(float)):
            with self.assertRaises(ValueError):
                replay.replay(self.bits[:9],law)
        with self.assertRaises(ValueError):
            replay.controls(self.bits[:9],self.laws[:2],self.laws[1])
        with self.assertRaises(ValueError):
            replay.posterior([1],np.zeros((1,1,16),dtype=int),np.ones((1,1),dtype=int))
