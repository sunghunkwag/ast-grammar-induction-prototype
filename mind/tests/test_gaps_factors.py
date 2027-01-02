"""Check return-clock pricing against exhaustive small alphabets."""
from collections import Counter
from math import log2
from statistics import median_high
import unittest

import numpy as np

from gaps import factors,replay
from judge import gaps


def brute(y,w,foreign,local,bank):
    result = np.zeros((2,12,3))
    coverage = np.zeros((2,4),dtype=np.int64)
    past = []
    for end in range(w,len(y)+1,w):
        t = len(past)
        word = int(''.join(map(str,y[end-w:end].tolist())),2)
        prev = past[-1] if past else 0
        edges = Counter(zip(past,past[1:]))
        alphabet = range(1<<w)
        seen = list(dict.fromkeys(past))
        def label(v,rotate):
            r = past.count(v)
            if r<2:
                return 150
            age = past[::-1].index(v)+1
            if rotate:
                peers = [x for x in seen if past.count(x)==r]
                v = peers[peers.index(v)-1]
            positions = [j for j,x in enumerate(past) if x==v]
            intervals = np.diff(positions)[-3:].tolist()
            g = median_high(intervals)
            d = min(4,age.bit_length()-1)
            s = int(max(intervals)>min(intervals))+int(max(intervals)>2*min(intervals))
            u = (2*age>=g)+(age>=g)+(age>g)+(age>2*g)
            return 75*(r>=4)+15*d+5*s+u
        online = (gaps.normalize(gaps._snapshot(y[:end-w],w,True).sum(axis=0))
                  if t else np.full(151,2048))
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
            c = label(v,False)
            a = tokens[v]+1+4096*r
            d = 16384*edges[prev,v]
            f,u,s,h = foreign[:,w-2,c].tolist()
            rotated = foreign[0,w-2,label(v,True)]
            table = np.array([f,online[c],local[w-2,c],2048,rotated,u,s,h,f,f],dtype=np.int64)
            mass = table*([a+d]*8+[a,1+(1<<(20-w))+4096*r+d])
            recency = 1024//(past[::-1].index(v)+1) if r else 0
            weights.append(np.r_[mass,1+len(alphabet)*recency,1+len(alphabet)*r])
        r = past.count(word)
        tied = [v for v in alphabet if past.count(v)==r]
        selected = sum(weights[v] for v in tied)
        window = int(end>200)
        coverage[window] += (1,r>0,r>=2,r>=2 and len(tied)>1)
        row = result[window]
        row[:,0] += np.log2(sum(weights)/selected)
        row[:,1] += np.log2(selected/weights[word])
        for i in range(end-w,end):
            for j,k in enumerate((4,1,2,3,5,6,7,8,9,10,0,11)):
                code = int(bank[i,k])
                row[j,2] += 16-log2(code if y[i] else 65536-code)
        past.append(word)
    return result,coverage


class Factors(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(74512)
        cls.foreign = rng.integers(128,32769,size=(4,16,151),dtype=np.uint16)
        cls.local = rng.integers(128,32769,size=(16,151),dtype=np.uint16)
        cls.foreign[...,150] = 2048
        cls.local[...,150] = 2048

    def data(self,y,width):
        y = np.array(y,dtype=np.int64)
        group = replay.replay(y,self.foreign[:1])["groups"][width-2]
        bank = gaps.control_members(gaps.features(y),self.foreign,self.local,5)
        return y,width,self.foreign,self.local,group,bank[:,:,width-2]

    def test_all_paths_and_windows(self):
        words = [2,0,1,2,3,0,5,4,6,7,1,3,4,6,5,7]*6
        text = ''.join(f"{v:03b}" for v in words)+'11'
        args = self.data(list(map(int,text)),3)
        result,coverage = factors.measure(*args)
        expected,counts = brute(*args[:4],args[5])
        self.assertEqual(result.shape,(2,12,3))
        self.assertEqual(result.dtype,np.float64)
        self.assertEqual(coverage.dtype,np.int64)
        np.testing.assert_allclose(result,expected,atol=1e-10,rtol=0)
        np.testing.assert_array_equal(coverage,counts)
        np.testing.assert_array_equal(coverage[:,0],[66,30])
        self.assertTrue((coverage[:,3]>0).all())
        self.assertFalse(np.allclose(result[:,4,1],result[:,0,1]))

    def test_tail_and_unseen(self):
        args = self.data([0]*5,17)
        result,coverage = factors.measure(*args)
        np.testing.assert_array_equal(result,np.zeros((2,12,3)))
        np.testing.assert_array_equal(coverage,np.zeros((2,4)))
        args = self.data([1]*17+[0]*16,17)
        result,coverage = factors.measure(*args)
        np.testing.assert_array_equal(result[0],[[0,17,17]]*12)
        np.testing.assert_array_equal(result[1],np.zeros((12,3)))
        np.testing.assert_array_equal(coverage,[[1,0,0,0],[0,0,0,0]])

    def test_wire_and_mass_drift(self):
        args = self.data([0,1,1,1,0,0,0,1,1,1,0,1,0,0,1,1,0],2)
        for tick in (0,-1):
            args[-1][tick,1] ^= 1
            with self.assertRaisesRegex(ValueError,"Wire"):
                factors.measure(*args)
            args[-1][tick,1] ^= 1
        for col in (0,1,2,3,5):
            row = args[4][col][1:2]
            row.flat[0] += 1
            with self.assertRaisesRegex(ValueError,"class mass"):
                factors.measure(*args)
            row.flat[0] -= 1
