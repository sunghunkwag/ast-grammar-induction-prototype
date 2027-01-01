"""Synthetic checks against a literal independent implementation of lag contexts."""
from collections import Counter
from fractions import Fraction
import unittest

import numpy as np

from judge.phrases import _suffixes
from judge.pooling import wire
from judge.roles import bank,_choose


def _chi(history,lag):
    table = Counter((history[i-lag] if i>=lag else 0,bit)
                    for i,bit in enumerate(history))
    a,b,c,d = (table[x,y] for x in (0,1) for y in (0,1))
    den = (a+b)*(c+d)*(a+c)*(b+d)
    return Fraction(len(history)*(a*d-b*c)**2,den) if den else Fraction(0)


def _literal(y):
    runs,roles,cells = [],[],[]
    for t in range(0,len(y),128):
        values = {d:_chi(y[:t],d) for d in range(1,65)}
        order = sorted(values,key=lambda d:(-values[d],d))
        choices = [order[:6],[1,2,4,8,16,32],order[:6] if t<=128 else roles[1][0],
                   [d for d in order if d%8][:6]]
        def cell(lags):
            top,second = values[lags[0]],values[lags[1]]
            z = 0 if top<4 else 4 if top<16 else 8 if top<64 else 12
            return z+2*(second>=top/2)+(t>=512)
        roles.append(choices)
        cells.append([cell(choices[0])]*3+[cell(choices[3])])
        block = np.empty((4,min(128,len(y)-t),64),dtype=np.int64)
        for k,selection in enumerate(choices):
            for mask in range(64):
                subset = [lag for rank,lag in enumerate(selection) if mask & (1<<rank)]
                counter = {}
                for i in range(t+block.shape[1]):
                    key = tuple(y[i-lag] if i>=lag else 0 for lag in subset)
                    count,ones = counter.get(key,(0,0))
                    if i>=t:
                        numerator = 65536*(2*ones+1)
                        block[k,i-t,mask] = (numerator+count+1)//(2*count+2)
                    counter[key] = count+1,ones+y[i]
        runs.append(block)
    return np.concatenate(runs,axis=1),np.array(cells).T,np.swapaxes(roles,0,1)


class RoleBank(unittest.TestCase):
    def test_literal_three_blocks(self):
        bits = np.random.default_rng(202).integers(2,size=301).tolist()
        q,cells,lags,suffix = bank(bits)
        for actual,reference in zip((q,cells,lags),_literal(bits),strict=True):
            np.testing.assert_array_equal(actual,reference)
            self.assertEqual(actual.dtype,np.int64)
        np.testing.assert_array_equal(suffix,wire(_suffixes(bits)[0]))
        self.assertFalse(np.array_equal(lags[0,1],lags[0,2]))
        self.assertFalse(np.array_equal(q[0,256:],q[2,256:]))
        np.testing.assert_array_equal(q[0,:,:1],q[3,:,:1])

    def test_ties_zeroth_block_and_unconditional(self):
        q,cells,lags,suffix = bank(np.zeros(1600,dtype=np.uint8))
        self.assertEqual(q.shape,(4,1600,64))
        self.assertEqual(lags.shape,(4,13,6))
        self.assertEqual(suffix.shape,(1600,4))
        np.testing.assert_array_equal(cells,np.tile([2]*4+[3]*9,(4,1)))
        for k in range(4):
            order = [1,2,4,8,16,32] if k==1 else [1,2,3,4,5,6]
            np.testing.assert_array_equal(lags[k],np.tile(order,(13,1)))
        expected = wire(.5/(1+np.arange(1600)))
        np.testing.assert_array_equal(q,np.broadcast_to(expected[:,None],q.shape))

    def test_cell_endpoints_and_order(self):
        for boundary,bin_id in ((4,1),(16,2),(64,3)):
            strengths = [Fraction(0)]*64
            strengths[7] = Fraction(boundary)
            strengths[2] = strengths[4] = Fraction(boundary,2)
            for t in (511,512):
                selected,cell = _choose(strengths,t)
                self.assertEqual(selected,[8,3,5,1,2,4])
                self.assertEqual(cell,4*bin_id+2+(t==512))
                reduced,other = _choose(strengths,t,exclude=True)
                self.assertEqual(reduced,[3,5,1,2,4,6])
                self.assertEqual(other,4*(bin_id-1)+2+(t==512))

    def test_excluded_and_moving_lags(self):
        y = np.tile([1,0,0,0,1,1,0,1],70)
        q,cells,lags,_ = bank(y)
        self.assertEqual(lags[0,1,0],8)
        self.assertTrue((lags[3]%8!=0).all())
        np.testing.assert_array_equal(lags[2,1:],np.tile(lags[0,1],(4,1)))
        np.testing.assert_array_equal(cells[0],cells[2])
        self.assertFalse(np.array_equal(q[0],q[3]))

    def test_current_and_future_bits_are_hidden(self):
        y = np.random.default_rng(321).integers(2,size=397)
        q,cells,lags,suffix = bank(y)
        for t in (0,127,128,255,256,396):
            changed = y.copy()
            changed[t:] ^= 1
            a,b,c,d = bank(changed)
            np.testing.assert_array_equal(q[:,:t+1],a[:,:t+1])
            np.testing.assert_array_equal(cells[:,:1+t//128],b[:,:1+t//128])
            np.testing.assert_array_equal(lags[:,:1+t//128],c[:,:1+t//128])
            np.testing.assert_array_equal(suffix[:t+1],d[:t+1])

    def test_minimum_and_invalid(self):
        np.testing.assert_array_equal(bank([1])[0],32768)
        for bad in ([],np.zeros(1601),[3],[.5],["0"],[[0]],[np.nan],0):
            with self.assertRaises(ValueError):
                bank(bad)
