"""Exact small examples for the diagnostic on replacing a Bayesian prior."""
from fractions import Fraction
from itertools import product
from math import prod
import unittest

import numpy as np

from carry.prior import ceil_bits,certify,universal


def literal(y,q,priors):
    """Normalize rational weights explicitly at each disclosure."""
    paths = []
    for row in priors.tolist():
        weights = [Fraction(v) for v in row]
        emitted = []
        for bit,codes in zip(y.tolist(),q.tolist(),strict=True):
            mean = sum(w*p for w,p in zip(weights,codes,strict=True))/sum(weights)
            emitted.append(int(mean+Fraction(1,2)))
            posterior = [w*(p if bit else 65536-p) for w,p in zip(weights,codes,strict=True)]
            weights = [w/sum(posterior) for w in posterior]
        paths.append(emitted)
    return np.asarray(paths,dtype=np.int64).T.copy()


def realized(y,codes):
    return [int(p) if bit else 65536-int(p) for bit,p in zip(y,codes,strict=True)]


class PriorCertificate(unittest.TestCase):
    def ceiling(self,bits,ratio):
        self.assertGreaterEqual(Fraction(2)**int(bits),ratio)
        self.assertLess(Fraction(2)**(int(bits)-1),ratio)

    def test_exact_signed_ceiling(self):
        for n,d in product(range(1,41),repeat=2):
            self.ceiling(ceil_bits(n,d),Fraction(n,d))
        for k in (1,53,1024,24000):
            boundary = 1<<k
            self.assertEqual(ceil_bits(boundary,1),k)
            self.assertEqual(ceil_bits(1,boundary),-k)
            self.assertEqual(ceil_bits(boundary+1,1),k+1)
            self.assertEqual(ceil_bits(1,boundary+1),-k)
            self.assertEqual(ceil_bits(boundary+1,boundary),1)
            self.assertEqual(ceil_bits(boundary,boundary+1),0)

    def test_universal_both_clocks(self):
        for ticks,step,k in product((1,2,3,9,31,129,1600),(1,2),(25,256)):
            ratio = Fraction(k)
            for tick in range(ticks):
                m = 32768//(1+tick//step)
                ratio *= Fraction(m+1,m)**2
            self.ceiling(universal(ticks,step,k),ratio)

    def check_bank(self,y,q,w):
        output = literal(y,q,w)
        ceiling = certify(y,q,w,output)
        prices = [realized(y,col) for col in q.T]
        best = max(map(prod,prices))
        private = prod(realized(y,output[:,0]))
        ratio = Fraction(best,private)
        for row in zip(*prices,strict=True):
            m = min(row)
            ratio *= Fraction(m+1,m)
        self.ceiling(ceiling,ratio)
        for col in output.T:
            self.assertLessEqual(Fraction(prod(realized(y,col)),private),ratio)

    def test_exhaustive_two_ticks(self):
        priors = np.array([[.5,.5],[.25,.75],[.4,.6],[1.,0.],[0.,1.]])
        for bits in product((0,1),repeat=2):
            y = np.array(bits,dtype=np.uint8)
            for raw in product((1,32768,65535),repeat=4):
                self.check_bank(y,np.reshape(np.array(raw,dtype=np.int64),(2,2)),priors)

    def test_three_members_and_tiny_binary64_mass(self):
        w = np.array([[1/3]*3,[0.,.75,.25],[np.nextafter(0.,1.),1.,0.]])
        q = np.array([[1,65535,32768],[65535,1,7],[318,65273,4000],
                      [37820,113,1],[47350,263,838]],dtype=np.int64)
        for bits in product((0,1),repeat=5):
            self.check_bank(np.array(bits,dtype=np.uint8),q,w)

    def test_inclusive_tolerance_and_private_range(self):
        q = np.array([[10000,10002]],dtype=np.int64)
        w = np.array([[.5,.5],[1.,0.],[.25,.75]])
        y = np.array([1],dtype=np.uint8)
        # Private at a member endpoint, a degenerate prior one unit below
        # its mean, and nearest with a half-unit tie rounded upward.
        out = np.array([[10002,9999,10002]],dtype=np.int64)
        certify(y,q,w,out)
        for col,value in ((0,9999),(1,9998),(2,10000)):
            bad = out.copy()
            bad[0,col] = value
            with self.assertRaises(ValueError):
                certify(y,q,w,bad)
        # A one-unit deviation for Private must stay within the bank.
        with self.assertRaises(ValueError):
            certify(y,np.array([[10000,10000]]),w,np.array([[10001,10000,10000]]))

    def test_invalid_masses_and_denominators(self):
        for n,d in ((0,1),(1,0),(-1,1)):
            with self.assertRaises(ValueError):
                ceil_bits(n,d)
        y = np.array([1],dtype=np.uint8)
        q = np.array([[32768,32768]],dtype=np.int64)
        for w in (((.5,.5),(0.,0.)),((.5,.5),(-1.,2.)),
                  ((.75,.25),(.5,.5)),((.5,.5),(np.nan,1.))):
            with self.assertRaises(ValueError):
                certify(y,q,np.asarray(w),q)

    def test_reject_invalid_codes(self):
        y = np.array([0,1],dtype=np.uint8)
        w = np.array([[.5,.5],[1.,0.]])
        for value,edge in ((0,1),(65536,65535)):
            q = np.full((2,2),edge,dtype=np.int64)
            out = q.copy()
            # An invalid endpoint may otherwise fall within one wire unit.
            bad = q.copy()
            bad[1,1] = value
            with self.assertRaises(ValueError):
                certify(y,bad,w,out)
            with self.assertRaises(ValueError):
                certify(y,q,w,bad)


if __name__=="__main__":
    unittest.main()
