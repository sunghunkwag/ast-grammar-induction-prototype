"""Synthetic causal, delayed-disclosure and restart checks for the primary judge."""
from fractions import Fraction
import unittest

import numpy as np

from judge import horizon as h


def bits(n,seed=8642):
    return np.random.default_rng(seed).integers(0,2,n,dtype=np.uint8)


def brute(y,w,read,write,position_only=False):
    """One width, using lists of disclosed observations and exact fractions."""
    previous,history,rows = list(map(int,y)),[],[]
    codes = []
    for t,bit in enumerate(previous):
        earlier = previous[t-w] if t>=w else 0
        z = bit ^ earlier
        raw = (history[::-1]+[0]*16)[:16]

        def key(p):
            if p is None:
                return tuple(raw)
            return tuple(sum(int(v)*(2*b-1) for v,b in zip(row,raw))>0 for row in p[:4])

        at = key(read)
        matched = [d for phase,context,d in rows if phase==t%w and at==context]
        all_bits = history[t%w::w]
        prior = Fraction(2*sum(all_bits)+1,2*len(all_bits)+2)
        prob = prior if position_only else (sum(matched)+2*prior)/(len(matched)+2)
        if earlier:
            prob = 1-prob
        codes.append(min(65024,max(512,int(65536*prob+Fraction(1,2)))))
        rows.append((t%w,key(write),z))
        history.append(z)
    return codes


class DelayedHistory(unittest.TestCase):
    def test_pending_restore(self):
        x = bits(1024)
        q = h.WindowQueue()
        q.push(x[:648])
        self.assertEqual(q.pending,tuple(range(641,648)))
        a,b = q.examples()
        self.assertEqual(a.shape,(16,608,16))
        self.assertEqual(b.shape,(16,608,8))
        change = x[17:648]^x[:631]
        np.testing.assert_array_equal(b[15,-1],change[-8:].astype(int)*2-1)
        np.testing.assert_array_equal(a[15,-1],change[-24:-8][::-1].astype(int)*2-1)
        restored = h.WindowQueue.restore(q.save())
        self.assertEqual(restored.pending,q.pending)
        q.push(x[648:])
        for i in range(648,1024,5):
            restored.push(x[i:i+5])
        self.assertEqual(q.save(),restored.save())
        for wake in (1,33,34,40,41,648,1023):
            np.testing.assert_array_equal(h.train(x,wake),h.train(x))

    def test_never_price_open_targets(self):
        x = bits(160)
        q = h.WindowQueue()
        q.push(x[:40])
        self.assertFalse(h.train(x[:40]).any())
        self.assertEqual(q.pending,tuple(range(33,40)))
        with self.assertRaises(ValueError):
            q.examples()
        q.push(x[40:41])
        self.assertEqual(q.examples()[1].shape,(16,1,8))
        a,b = q.examples()
        # Changing an open window can only affect rows admitted later.
        saved = h.WindowQueue.restore(q.save())
        q.push(x[41:])
        saved.push(1-x[41:])
        for obj,expected in enumerate((a,b)):
            np.testing.assert_array_equal(q.examples()[obj][:,:1],expected)
            np.testing.assert_array_equal(saved.examples()[obj][:,:1],expected)

    def test_train_direct_statistics(self):
        # Odd example count distinguishes direction and rounding of permutation.
        y = list(map(int,bits(95)))
        n = len(y)-40
        sums = np.zeros((4,16,16),dtype=object)
        for w in range(2,18):
            delta = [2*(v ^ (y[t-w] if t>=w else 0))-1 for t,v in enumerate(y)]
            x = np.array([delta[t-16:t][::-1] for t in range(33,len(y)-7)],dtype=object)
            target = np.array([delta[t:t+8] for t in range(33,len(y)-7)],dtype=object)
            cases = (target,target[(np.arange(n)+n//2)%n],target[:,:1],target[:,1:])
            for i,z in enumerate(cases):
                matrix = (n*x-x.sum(axis=0)).T@z
                sums[i] += matrix@matrix.T
        expected = np.stack([np.array([int((Fraction(2**24*v,a.trace())+Fraction(1,2))//1)
                                       for v in a.flat]).reshape(16,16) for a in sums])
        np.testing.assert_array_equal(h.train(y),expected)
        np.testing.assert_array_equal(h.train(np.zeros(128,int)),np.zeros_like(expected))

    def test_guard_and_gap(self):
        q = h.WindowQueue()
        q.push(bits(1600))
        with self.assertRaises(ValueError):
            q.push([1])
        with self.assertRaises(ValueError):
            h.WindowQueue.restore(b'\x00'*12)
        with self.assertRaises(ValueError):
            h.train([0,1,2])
        with self.assertRaises(ValueError):
            h.fit(np.eye(15,dtype=int))
        # Cancelling the prescribed separation is impossible with valid
        # integer diagonal entries. Asymmetry must also be rejected.
        bad = np.zeros((16,16),int)
        bad[1,0] = 1
        with self.assertRaises(ValueError):
            h.fit(bad)

    def test_projection(self):
        np.testing.assert_array_equal(h.fit(np.zeros((16,16),int)),h.axis())
        stats = np.stack([h.train(bits(1024,s)) for s in (3,4,5)])
        for p in (*h.fit(stats.sum(axis=0)),h.random_map(),h.axis()):
            np.testing.assert_array_equal(p,p.T)
            u = p/4096
            self.assertLess(np.max(abs(u@u-u)),.002)
            self.assertLess(abs(u.trace()-4),.002)
        np.testing.assert_array_equal(h.fit(stats)[0],h.fit(stats[0]))


class Disclosure(unittest.TestCase):
    def test_history_keys(self):
        y = bits(81)
        axis = h.axis()
        maps = np.stack([axis,np.zeros_like(axis)])
        addr = h.addresses(y,maps)
        self.assertEqual(addr.shape,(81,2,16))
        self.assertFalse(addr[:,1].any())
        for j,w in enumerate(range(2,18)):
            expected,code = [],0
            for i,b in enumerate(y):
                expected.append(code)
                code = (code>>1)+8*(int(b) ^ (int(y[i-w]) if i>=w else 0))
            np.testing.assert_array_equal(addr[:,0,j],expected)

    def test_exact_rates_and_crossed_maps(self):
        y = bits(167)
        maps = h.fit(h.train(bits(1024,37)))
        for mode in ("horizon","read","write"):
            q = h.members(y,maps,mode)
            self.assertEqual(q.dtype,np.int32)
            for j,w in enumerate((2,3,11,17)):
                read = h.axis() if mode=="write" else maps[j]
                write = h.axis() if mode=="read" else maps[j]
                np.testing.assert_array_equal(q[:,j,w-2],brute(y,w,read,write))

    def test_replay_and_controls(self):
        y = bits(303)
        paths = h.controls(y)
        np.testing.assert_array_equal(paths[:128,0],paths[:128,1])
        for t in (128,256):
            p = h.fit(h.train(y[:t])[0])
            expected = h.members(y,p[None])
            np.testing.assert_array_equal(paths[t:t+128,0],expected[t:t+128,0])
        for w in (2,9,17):
            for i,p in enumerate((h.axis(),h.random_map(),None,None),1):
                np.testing.assert_array_equal(paths[:,i,w-2],brute(y,w,p,p,i==4))

    def test_suffixes_and_wake(self):
        y = bits(800)
        maps = h.fit(h.train(bits(500,25)))
        for mode in ("horizon","read","write"):
            q = h.members(y,maps,mode)
            np.testing.assert_array_equal(q,h.members(y,maps,mode,wake=648))
            for t in (1,33,124,365,650,799):
                changed = y.copy()
                changed[t:] ^= 1
                np.testing.assert_array_equal(q[:t+1],h.members(changed[:t+1],maps,mode))
        base = h.controls(y[:163])
        for t in (121,127,128,129,155):
            changed = y[:163].copy()
            changed[t:] ^= 1
            np.testing.assert_array_equal(base[:t+1],h.controls(changed)[:t+1])

    def test_saturated_counts(self):
        x = np.zeros(1600,int)
        p = h.axis()[None]
        codes = h.members(x,p)
        self.assertTrue((codes[0]==32768).all())
        self.assertTrue((codes[-1]==512).all())
        with self.assertRaises(ValueError):
            h.members(x,p,mode="unknown")
