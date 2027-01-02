"""Literal small-graph and complete-alphabet checks on synthetic bits."""
from collections import Counter
from fractions import Fraction
from itertools import product
import unittest

import numpy as np

from judge import links as l
from judge import novelty


def reference(values,w,rewire=False):
    size = 1 << w
    keys = range(size)
    x = values[-1] if values else 0
    prior = list(zip(values,values[1:]))
    offset = len(prior)//2 if rewire else 0
    edges = Counter((a,prior[(i+offset)%len(prior)][1]) for i,(a,_) in enumerate(prior))
    direct = [edges[x,y] for y in keys]
    reverse = [edges[y,x] for y in keys]
    peers = [sum(bool(edges[x,z] and edges[u,z] and edges[u,y])
                 for u,z in product(keys,repeat=2) if u!=x and y!=z) for y in keys]
    strength = sum(direct)
    repeated = len(prior)>1 and prior[-1] in prior[:-1]
    context = 4*sum(strength>=n for n in (1,2,5))+2*repeated+(sum(i>0 for i in reverse)>=2)
    tokens = [1<<20]
    for j in reversed(range(w)):
        a = 2*sum((((u^v^x)>>j)&1) for u,v in prior)+1
        den = 2*len(prior)+2
        mass = []
        for extra in tokens:
            one = (extra*a+den//2)//den
            mass.extend([extra-one,one])
        tokens = mass
    return np.array([[b+1,values.count(y),direct[y],reverse[y],peers[y]]
                     for y,b in enumerate(tokens)]),context


def replace(votes,omit):
    result = votes.copy()
    if omit==0:
        result[:,0] = 1
    if omit is not None and omit!=0:
        result[:,omit] = 0
    for j in range(1,5):
        if result[:,j].sum()==0:
            result[:,j] = result[:,int(j!=1)]
    return result


def unpack(values,w):
    return np.array([int(b) for x in values for b in f"{x:0{w}b}"])


class PrivateGraph(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(107)
        self.y = self.rng.integers(2,size=215)
        self.foreign,self.local = l.normalize(self.rng.integers(0,101,size=(2,16,16,5)))

    def test_votes_and_relabeling(self):
        histories = [[0,1,2,1,2,3,0],[0,1,1,2,1,2,0,3,0],[0]*16,
                     self.rng.integers(8,size=33).tolist()]
        for values in histories:
            labels = self.rng.permutation(8)
            for rewire in (False,True):
                expected,_ = reference(values,3,rewire)
                votes = l._votes(np.array(values),8,rewire)
                np.testing.assert_array_equal(np.stack(votes,axis=1),expected[:,2:])
                renamed = l._votes(labels[values],8,rewire)
                np.testing.assert_array_equal(np.stack(renamed,axis=1)[labels],expected[:,2:])
            # Evaluate all x by counting outgoing strengths and incoming strengths.
            actual = list(zip(values,values[1:]))
            rotated = np.roll(values[1:],-(len(actual)//2))
            shuffled = list(zip(values,rotated.tolist()))
            self.assertEqual([Counter(r) for r in zip(*actual)],[Counter(r) for r in zip(*shuffled)])
        peer = l._votes(np.array(histories[0]),8)[2]
        self.assertEqual(peer[3],1)

    def test_full_alphabet_prefixes_and_training(self):
        for w in (2,3,4):
            values = self.rng.integers(1<<w,size=37).tolist()
            values[:10] = [0,1,2,1,3,0,1,0,0,1]
            y = unpack(values,w)
            row = l._record(y,w)
            target = np.zeros((16,5),dtype=np.uint16)
            for t,word in enumerate(values):
                voted,ctx = reference(values[:t],w)
                self.assertEqual(row["context"][t],ctx)
                np.testing.assert_array_equal(row["online"][t],l.normalize(target[ctx]))
                configs = [(voted,None,row["standard"]),
                           (reference(values[:t],w,True)[0],None,row["rewired"])]
                configs.extend((voted,k,data) for k,data in enumerate(row["removals"]))
                for raw,omit,(mass,total) in configs:
                    votes = replace(raw,omit)
                    np.testing.assert_array_equal(total[t],votes.sum(axis=0))
                    for j in range(w):
                        active = [x for x in range(1<<w) if x>>(w-j)==word>>(w-j)]
                        left,right = np.array_split(active,2)
                        expected = np.stack([votes[a].sum(axis=0) for a in (left,right)])
                        np.testing.assert_array_equal(mass[:,t*w+j],expected)
                votes = replace(voted,None)
                p = [Fraction(int(v),int(c)) for v,c in zip(votes[word],votes.sum(axis=0))]
                target[ctx] += np.array([60//p.count(max(p)) if v==max(p) else 0
                                         for v in p],dtype=np.uint16)
                if t==len(values)-2:
                    partial = target.copy()
            np.testing.assert_array_equal(l.counts(y)[w-2],target)
            np.testing.assert_array_equal(l.counts(y[:-1])[w-2],partial)

    def test_credit_ties_and_tables(self):
        q = l.normalize(np.zeros(5,dtype=int))
        np.testing.assert_array_equal(q,[820,819,819,819,819])
        counts = self.rng.integers(10000,size=(16,16,5))
        result = l.normalize(counts)
        self.assertEqual(result.dtype,np.uint16)
        self.assertTrue(result.min()>0)
        self.assertTrue((result.sum(axis=-1)==4096).all())
        np.testing.assert_array_equal(result,l.normalize(8*counts,8))
        np.testing.assert_array_equal(l.counts([0,1])[0,0],np.full(5,12))
        for bad in (np.ones(4,int),np.full(5,-1),np.full(5,2**31),np.ones(5)):
            with self.assertRaises(ValueError):
                l.normalize(bad)
        with self.assertRaises(ValueError):
            l.normalize(counts,0)
        for bad in ([],[2],[0]*1601):
            with self.assertRaises(ValueError):
                l.features(bad)
        with self.assertRaises(ValueError):
            l.members(l.features([0]),np.zeros((1,16,16,5),np.uint16))

    def test_unseen_bits_direct_and_empty_graph(self):
        y = self.y
        f = l.features(y)
        q = l.fixed(f)
        prior = novelty.fixed(novelty.features(y))[:,0]
        for k,w in enumerate(range(2,18)):
            np.testing.assert_array_equal(q[:2*w,0,k],prior[:2*w,k])
            np.testing.assert_array_equal(q[:w,1:,k],32768)
        for tick in range(21):
            row = l._record(y,3)
            t,j = divmod(tick,3)
            words = (y[:3*t].reshape(-1,3)@[4,2,1]).tolist()
            votes,_ = reference(words,3)
            masses = votes[:,2]+votes[:,0]/votes[:,0].sum()
            values = unpack(range(8),3).reshape(8,3)
            active = np.all(values[:,:j]==y[3*t:tick],axis=1)
            p = masses[active & (values[:,j]==1)].sum()/masses[active].sum()
            self.assertEqual(row["direct"][tick],max(1,min(65535,int(p*65536+.5))))

    def test_ablations_and_mixing(self):
        f = l.features(self.y)
        cached = l.fixed(f)
        q = l.control_members(f,self.foreign,self.local,7,cache=cached)
        self.assertEqual(q.shape,(len(self.y),12,16))
        np.testing.assert_array_equal(q[:,[0,1,3]],cached)
        perm = np.random.default_rng(7).permutation(16)
        bank = l.members(f,np.stack([self.local,self.foreign,self.foreign[:,perm]]))
        np.testing.assert_array_equal(q[:,[2,4,11]],bank)
        expected = np.column_stack([l.mixture(self.y,m) for m in q.transpose(1,0,2)])
        np.testing.assert_array_equal(l.controls(f,self.foreign,self.local,7),expected)
        for j in range(12):
            if j!=4:
                self.assertTrue((q[:,j]!=q[:,4]).any())
        self.assertTrue(q.min()>=1 and q.max()<=65535)

    def test_suffix_invariance_and_reset(self):
        def sample(y):
            return l.control_members(l.features(y),self.foreign,self.local,7)
        original = sample(self.y)
        for pos in (0,1,6,61,188,214):
            changed = self.y.copy()
            changed[pos:] ^= 1
            np.testing.assert_array_equal(sample(changed)[:pos+1],original[:pos+1])
        np.testing.assert_array_equal(sample(self.y),original)
