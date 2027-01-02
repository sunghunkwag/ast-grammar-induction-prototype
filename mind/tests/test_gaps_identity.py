"""Compare the identity relaxation with direct enumeration of tiny alphabets."""
from math import log2
import unittest

import numpy as np

from gaps import identity


class Identity(unittest.TestCase):
    def test_all_scopes(self):
        stream = [2,1,0,2,1,1,2,3,2,3,0,0,1,1,3]
        w = 2
        bits = list(map(int,"".join(f"{v:02b}" for v in stream)+"0"))
        s,limit,hist = identity.measure(bits,w)
        expected = np.zeros((3,4))
        ideal,shifted = np.zeros((2,3))
        exact = np.zeros_like(hist)
        for i,v in enumerate(stream):
            seen = stream[:i]
            last = seen[-1] if seen else 0
            freq = [seen.count(x) for x in range(4)]
            prior = [1<<20]
            pairs = list(zip(seen,seen[1:]))
            for k in (2,1):
                flips = sum(bool((a^b)&k) for a,b in pairs)
                denom = 2*max(1,i)
                numer = 1+2*flips
                if last&k:
                    numer = denom-numer
                right = [(a*numer+denom//2)//denom for a in prior]
                prior = [n for a,b in zip(prior,right,strict=True) for n in [a-b,b]]
            weight = [a+1+4096*freq[j]+16384*pairs.count((last,j)) for j,a in enumerate(prior)]
            cls = sum(a for j,a in enumerate(weight) if freq[j]==freq[v])
            idx = 2-min(2,freq[v])
            tie = freq.count(freq[v])>1
            total = sum(weight)
            exact[freq[v]] += [1,int(tie)]
            expected[idx] += [1,tie,log2(total/cls),log2(cls/weight[v])]
            for j in range(3):
                p = (cls if j==idx else weight[v])/total
                ideal[j] -= log2(p)
                shifted[j] -= log2(p+1/65536)
        np.testing.assert_array_equal(hist,exact)
        np.testing.assert_array_equal(s[:,:2],expected[:,:2])
        np.testing.assert_allclose(s[:,2:]/identity.S,expected[:,2:],rtol=0,atol=1e-10)
        np.testing.assert_allclose(limit[:,0],ideal*1e6,rtol=0,atol=1.01)
        np.testing.assert_allclose(limit[:,1],(shifted-.037)*15e6/16-38000,rtol=0,atol=2.01)
        self.assertTrue((limit[:,0] <= ideal*1e6+1e-7).all())

    def test_no_ties_and_partial_tail(self):
        s,limit,hist = identity.measure([0]*1600,2)
        self.assertEqual(s[0,0],798)
        self.assertEqual(s[0,1],0)
        self.assertEqual(hist[799].tolist(),[1,0])
        np.testing.assert_array_equal(limit[0],limit[1])
        s,limit,hist = identity.measure([0]*16,17)
        self.assertFalse(any(x.any() for x in (s,limit,hist)))
