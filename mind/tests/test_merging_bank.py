"""Independent chronological checks on synthetic streams for predictive-state merging."""
from itertools import combinations
from math import log2
import unittest
from unittest.mock import patch

import numpy as np

from judge import merging as m


def code(counts,tap):
    # Counts are split by outcome. Evaluate in half-wire units first.
    doubled = ((2*counts[1-tap]+1)*65536)//(sum(counts)+1)
    return min(65535,max(1,(doubled+1)//2))


def add(x,y):
    return [x[0]+y[0],x[1]+y[1]]


def cost(q,y):
    return int((16-log2(q if y else 65536-q))*(1<<49))


def literal(y,s,mask):
    """Issue each code before appending a change. Rebuild both halves from scratch."""
    raw = y.tolist()
    change,keys,taps = [],[],[]
    tables = [[[0,0] for _ in range(size)] for size in (1,s,4,4*s)]
    forecast,labels,shuffled = [],[],[]
    stats = np.zeros((8,5),dtype=np.int64)
    work = np.zeros(6,dtype=np.int64)
    gain = [0]*8
    pairs,permuted,loss,uses = {},{},{},{}
    changed = 0

    def finish():
        for i,(j,cell) in pairs.items():
            if i<j:
                delta = loss[i]
                stats[cell] += (1,uses[i]>0,delta<0,delta>0,uses[i])
                gain[cell] += delta

    for t,bit in enumerate(raw):
        if t and t%256==0:
            finish()
            half = t//2
            hist = [[0]*8 for _ in range(4*s)]
            fresh = [[0,0] for _ in range(4*s)]
            for k in range(half-2):
                triple = sum(change[k+j]<<(2-j) for j in range(3))
                hist[keys[k]][triple] += 1
                fresh[keys[k]][change[k]] += 1
            n = [sum(row) for row in hist]
            available = {i for i,x in enumerate(n) if x>=2}
            scores = []
            for i,j in combinations(sorted(available),2):
                # Smoothed probabilities (v+1/2)/(n+4).
                distance = sum(abs((2*x+1)*(n[j]+4)-(2*z+1)*(n[i]+4))
                               for x,z in zip(hist[i],hist[j],strict=True))
                scores.append((distance/(4*(n[i]+4)*(n[j]+4)),i,j))
            work += (half-2,len(scores),t-half-s-2,0,0,min(256,len(y)-t))
            pairs,permuted,loss,uses = {},{},{},{}
            selected = []
            for distance,i,j in sorted(scores):
                if i not in available or j not in available:
                    continue
                available.difference_update((i,j))
                advantage = 0
                for k in range(half+s+2,t):
                    u = keys[k]
                    if u in (i,j):
                        advantage += cost(code(fresh[u],taps[k]),raw[k])
                        advantage -= cost(code(add(fresh[i],fresh[j]),taps[k]),raw[k])
                        fresh[u][change[k]] += 1
                        work[3] += 1
                cell = 4*(min(n[i],n[j])>=8)+2*(distance<=.25)+(advantage>0)
                pairs[i],pairs[j] = (j,cell),(i,cell)
                loss[i],uses[i] = 0,0
                work[4] += 1
                if (mask>>cell)&1:
                    selected.extend((i,j))
            rng = np.random.default_rng(91000+s*256+t//256)
            order = rng.permutation(selected).tolist()
            for u,v in zip(order[::2],order[1::2],strict=True):
                permuted[u],permuted[v] = v,u
                if pairs[u][0]!=v:
                    changed += 1

        tap = raw[t-s] if t>=s else 0
        suffix = (2*change[-2] if t>=2 else 0)+(change[-1] if t else 0)
        u = 4*(t%s)+suffix
        history = [row[k] for row,k in zip(tables,(0,t%s,suffix,u),strict=True)]
        codes = [code(counts,tap) for counts in history]
        label = 8
        if u in pairs:
            v,label = pairs[u]
            codes.append(code(add(history[-1],tables[-1][v]),tap))
            loss[min(u,v)] += cost(codes[3],bit)-cost(codes[4],bit)
            uses[min(u,v)] += 1
        else:
            codes.append(codes[3])
        candidate = add(history[-1],tables[-1][permuted[u]]) if u in permuted else history[-1]
        shuffled.append(code(candidate,tap))
        forecast.append(codes)
        labels.append(label)
        change.append(tap^bit)
        taps.append(tap)
        keys.append(u)
        for counts in history:
            counts[change[-1]] += 1
    finish()
    return forecast,labels,shuffled,changed,stats,gain,work


class MergeBank(unittest.TestCase):
    def test_all_widths_literal(self):
        y = np.random.default_rng(7114).integers(2,size=777)
        row = m.bank(y)
        mask = 173
        q,changed = m.random(y,row,np.uint8(mask))
        stats = np.zeros((8,5),dtype=np.int64)
        work = np.zeros(6,dtype=np.int64)
        gains = [0]*8
        actual = 0
        for i,s in enumerate(range(2,34)):
            codes,cells,random,k,h,g,w = literal(y,s,mask)
            np.testing.assert_array_equal(row["codes"][:,i],codes)
            np.testing.assert_array_equal(row["cells"][:,i],cells)
            np.testing.assert_array_equal(q[:,i],random)
            actual += k
            stats += h
            work += w
            gains = [u+v for u,v in zip(gains,g,strict=True)]
        self.assertGreater(actual,0)
        self.assertEqual(actual,changed)
        np.testing.assert_array_equal(row["work"],work)
        np.testing.assert_array_equal(row["stats"],stats)
        np.testing.assert_array_equal(row["gains"],[g/(1<<49) for g in gains])
        for name,dtype in (("codes",np.int32),("cells",np.int8),("work",np.int64),
                           ("stats",np.int64),("gains",np.float64)):
            self.assertEqual(row[name].dtype,dtype)

    def test_no_lookahead(self):
        y = np.random.default_rng(3141).integers(2,size=541)
        a = m.bank(y)
        q,_ = m.random(y,a,255)
        for t in (127,255,256,300,512):
            z = y.copy()
            z[t:] ^= 1
            b = m.bank(z)
            r,_ = m.random(z,b,255)
            for field in ("codes","cells"):
                np.testing.assert_array_equal(a[field][:t+1],b[field][:t+1])
            np.testing.assert_array_equal(q[:t+1],r[:t+1])
        self.assertTrue(np.any(a["codes"][513:]!=b["codes"][513:]))

    def test_validation_does_not_use_gap_observations(self):
        y = np.random.default_rng(480).integers(2,size=256)
        s = 5
        pairs = np.arange(4*s).reshape(-1,2)
        ids = m._pair_ids(4*s,pairs)
        def validation(raw):
            tap = np.r_[np.zeros(s,dtype=int),raw[:-s]]
            d = raw^tap
            suffix = np.r_[0,d[:-1]]+np.r_[0,0,2*d[:-2]]
            k = 4*(np.arange(256)%s)+suffix
            counts = m._counts(k,d,4*s)
            with patch.object(m,"_gain",wraps=m._gain) as capture:
                _,n,count = m._validate(raw,s,256,k,tap,counts,pairs,ids)
            self.assertEqual((n,count),(121,121))
            return capture.call_args.args
        z = y.copy()
        z[126:128] ^= 1
        for a,b in zip(validation(y),validation(z),strict=True):
            np.testing.assert_array_equal(a,b)

    def test_exact_threshold_and_distance_ties(self):
        keys = np.repeat((0,1),4)
        d = np.zeros(10,dtype=int)
        d[8] = 1
        pairs,flags,k = m._propose(keys,d,2,10)
        np.testing.assert_array_equal(pairs,[[0,1]])
        self.assertEqual(k,1)
        self.assertEqual(flags[0],2)  # total variation exactly 1/4
        d[7] = 1
        self.assertEqual(m._propose(keys,d,2,10)[1][0],0)
        keys = np.repeat([1,3,4,6,7],8)
        p,f,k = m._propose(keys,np.zeros(42,dtype=int),8,42)
        np.testing.assert_array_equal(p,[[1,3],[4,6]])
        np.testing.assert_array_equal(f,[6,6])
        self.assertEqual(k,10)

    def test_zero_evidence_and_half_ties(self):
        # A half-wire tie requires a denominator larger than the actual horizon.
        q = m._code(np.array([[65535,1],[65535,2],[65535,0]]),np.zeros(3,dtype=int))
        np.testing.assert_array_equal(q,[2,3,1])
        y = np.zeros(256,dtype=int)
        k = np.zeros_like(y)
        pairs = np.array([[1,2]])
        accepted,total,n = m._validate(y,2,256,k,y,m._counts(k,y,8),pairs,m._pair_ids(8,pairs))
        self.assertFalse(accepted.any())
        self.assertEqual((total,n),(124,0))
        q = np.array([32768,32768])
        np.testing.assert_array_equal(m._gain(y[:2],q,q,k[:2],1),[0])

    def test_empty_and_extreme_masks(self):
        for n in (1,256,257,1600):
            y = np.zeros(n,dtype=np.uint8)
            row = m.bank(y)
            private,changed = m.random(y,row,0)
            np.testing.assert_array_equal(private,row["codes"][:,:,3])
            self.assertEqual(changed,0)
            np.testing.assert_array_equal(row["cells"][:256],8)
            self.assertEqual(row["work"][5],max(0,n-256)*32)
            self.assertEqual(row["stats"][:,4].sum(),np.count_nonzero(row["cells"]!=8))
            if n>256:
                q,k = m.random(y,row,255)
                self.assertGreater(k,0)
                np.testing.assert_array_equal(q[row["cells"]==8],private[row["cells"]==8])

    def test_invalid(self):
        for y in ([],[2.],[1,None],[[0]],np.zeros(1601)):
            with self.assertRaises(ValueError):
                m.bank(y)
        row = m.bank([1])
        for y,mask in (([1],256),([1],-1),([0],0)):
            with self.assertRaises(ValueError):
                m.random(y,row,mask)
