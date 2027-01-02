"""Synthetic checks for the independent count and identity decomposition."""
from collections import Counter
from math import log2
import unittest

import numpy as np

from judge import spectrum
from spectrum import factors,replay


def brute(y,w,foreign,local,bank):
    """Price by enumerating each word, with an independent historical prefix fit."""
    result = np.zeros((2,9,3))
    past = []
    for end in range(w,len(y)+1,w):
        t = len(past)
        word = int(''.join(map(str,y[end-w:end].tolist())),2)
        prev = past[-1] if past else 0
        edges = Counter(zip(past,past[1:]))
        alphabet = range(1<<w)
        def hist(h):
            history = past[:max(0,t-h)]
            return Counter(history.count(v) for v in alphabet)
        pop,short,long = map(hist,(0,8,32))
        online = (spectrum.normalize(spectrum._snapshot(y[:end-w],w)[0].sum(axis=0))
                  if t else np.full(162,2048))
        tokens = [1<<20]
        for j in reversed(range(w)):
            n = max(t,1)
            change = sum(count for (x,z),count in edges.items() if (x^z)&(1<<j))
            p = 2*(n-1-change if prev&(1<<j) else change)+1
            right = [(v*p+n)//(2*n) for v in tokens]
            tokens = [b for v,k in zip(tokens,right) for b in (v-k,k)]
        weights = []
        for v in alphabet:
            r = past.count(v)
            b = sum(r>=i for i in (1,2,4,8,16))
            p = sum(pop[r]>=i for i in (2,5))
            s,l = [1+int(pop[r]>a[r])-int(pop[r]<a[r]) for a in (short,long)]
            c = b*27+9*p+3*s+l
            a = tokens[v]+1+4096*r
            d = 16384*edges[prev,v]
            f,m,p,l = foreign[:,w-2,c].tolist()
            table = np.array([f,online[c],int(local[w-2,c]),2048,m,p,l,f,f],dtype=np.int64)
            weights.append(table*([a+d]*7+[a,1+(1<<(20-w))+4096*r+d]))
        r = past.count(word)
        selected = sum(weights[v] for v in alphabet if past.count(v)==r)
        row = result[int(end>200)]
        row[:,0] += np.log2(sum(weights)/selected)
        row[:,1] += np.log2(selected/weights[word])
        for i in range(end-w,end):
            for j,k in enumerate((4,1,2,3,6,7,8,9,10)):
                code = int(bank[i,k])
                row[j,2] += 16-log2(code if y[i] else 65536-code)
        past.append(word)
    return result


class Factors(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(75019)
        cls.foreign = rng.integers(128,32769,size=(4,16,162),dtype=np.uint16)
        cls.local = rng.integers(128,32769,size=(16,162),dtype=np.uint16)

    def data(self,y,width):
        y = np.array(y,dtype=np.int64)
        group = replay.replay(y,self.foreign[:1])["groups"][width-2]
        bank = spectrum.control_members(spectrum.features(y),self.foreign,self.local,5)
        return y,width,self.foreign,self.local,group,bank[:,:,width-2]

    def test_all_paths_and_windows(self):
        text = ''.join(f"{v:03b}" for v in [2,0,1,2,3,0,5,4,6,7]*8)+'11'
        args = self.data(list(map(int,text)),3)
        result = factors.measure(*args)
        expected = brute(*args[:4],args[5])
        self.assertEqual(result.shape,(2,9,3))
        self.assertEqual(result.dtype,np.float64)
        np.testing.assert_allclose(result,expected,atol=1e-10,rtol=0)
        for i in range(1,7):
            np.testing.assert_array_equal(result[:,0,1],result[:,i,1])
        self.assertGreater(result[1,0,2],0)
        self.assertFalse(np.allclose(result[:,7:,1],result[:,0:1,1]))

    def test_tail_and_unseen(self):
        args = self.data([0]*5,17)
        np.testing.assert_array_equal(factors.measure(*args),np.zeros((2,9,3)))
        args = self.data([1]*17+[0]*16,17)
        res = factors.measure(*args)
        np.testing.assert_array_equal(res[0],[[0,17,17]]*9)
        np.testing.assert_array_equal(res[1],np.zeros((9,3)))

    def test_wire_and_mass_drift(self):
        args = self.data([0,1,1,1,0,0,0,1,1,1,0,1,0,0,1,1],2)
        args[-1][0,1] += 1
        with self.assertRaisesRegex(ValueError,"Wire"):
            factors.measure(*args)
        args[-1][0,1] -= 1
        args[4][3][1,0] += 1
        with self.assertRaisesRegex(ValueError,"class mass"):
            factors.measure(*args)
        args[4][3][1,0] -= 1
        args[4][1][2,0] += 1
        with self.assertRaisesRegex(ValueError,"population"):
            factors.measure(*args)
