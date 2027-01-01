"""Synthetic recovery and corruption tests for the cause-birth audit."""
from hashlib import sha256
import unittest
from unittest.mock import patch

import numpy as np

from causes import score,screen,verify


def blank():
    v = (16,9,2)
    tag = sha256((32768).to_bytes(2,"little")*1600).hexdigest().encode()
    def tags(shape):
        return np.full(shape,tag,dtype="S64")
    def costs(shape):
        return np.broadcast_to([200.,800.,1600.],shape+(3,)).copy()
    def bins(n,segments):
        b = np.where(np.arange(2,34)[:,None]*[8,16,32,64]>=n,3,0).astype(np.int8)
        return np.broadcast_to(b,(9,segments,32,4)).copy()
    stats = np.zeros((9,2,32,4,3),dtype=np.int32)
    stats[...,0] = 2*(bins(1600,2)!=3)
    a = dict(costs=costs(v+(64,)),hashes=tags(v+(64,)),states=tags(v+(3,)),
             rules=np.zeros(v+(3,12),dtype=np.uint8),choices=np.zeros(v+(3,32),dtype=np.uint8),
             training=np.full((9,8,32,5),1024*verify.UNIT,dtype=np.uint64),train_bins=bins(1024,8),
             grid=np.full((9,2,9,32),1600*verify.UNIT,dtype=np.uint64),bins=bins(1600,2),stats=stats,
             search=np.tile(np.array([0,5,1],dtype=np.int64),(9,2,1)),
             grown=costs((9,4)),grown_hashes=tags((9,4)),changes=np.zeros((9,3),dtype=np.int64),
             grown_choices=np.zeros((9,4,32),dtype=np.uint8))
    pairs = 1024//np.arange(2,34)-1
    spans = np.broadcast_to(pairs[:,None,None]/16,(9,8,32,4,4)).copy()
    carry = np.full((9,8,256),1024*verify.UNIT,dtype=np.uint64)
    graph = np.zeros((9,8,48,5),dtype=object)
    graph[:,:,25] = 32*1024*verify.UNIT
    return a,spans,carry,screen.earlier.previous.pack(graph)


class CauseVerification(unittest.TestCase):
    def test_complete_archive_and_layout(self):
        a,*old = blank()
        self.assertFalse(verify.validate(a,*old).any())
        a["stats"] = a["stats"].astype(np.int64)
        with self.assertRaisesRegex(ValueError,"stats"):
            verify.validate(a,*old)

    def test_backward_strict_and_wide(self):
        a,*_ = blank()
        b,p = a["train_bins"][0],a["training"][0]
        # More than 2^64 units per cell, one unit of gain, and tied earlier stops.
        p[0,0,1:] -= 1
        expected = np.zeros(12,dtype=np.uint8)
        expected[9] = 1
        np.testing.assert_array_equal(verify.backward(b,p),expected)
        np.testing.assert_array_equal(screen.policies.fit(b,p),expected)
        b = a["bins"][0,0]
        ids = verify.schedules(b)
        np.testing.assert_array_equal(ids[512],np.where(np.arange(2,34)<25,4,0))
        np.testing.assert_array_equal(ids[513],1)

    def test_historical_exclusion_permutation_and_growth(self):
        a,spans,carry,encoded = blank()
        b,p = a["train_bins"],a["training"]
        rng = np.random.default_rng(202608)
        b[:] = np.where(b==3,3,rng.integers(3,size=b.shape))
        p[...,1:] -= np.where(b==3,0,rng.integers(100,size=b.shape)).astype(np.uint64)
        carry -= rng.integers(1<<48,size=carry.shape,dtype=np.uint64)
        graph = screen.earlier.previous.unpack(encoded)
        data = ((b,p),None,(spans,carry,graph))
        for i in range(16):
            for w in range(9):
                a["rules"][i,w] = screen.fit(data,w,i+1)[0]
        rules = verify.provenance(a,spans,carry,encoded)
        np.testing.assert_array_equal(rules[2],screen.growth((b,p),2))
        for r in range(3):
            a["rules"][0,0,1,r,3] ^= 1
            with self.assertRaisesRegex(ValueError,"Donor"):
                verify.provenance(a,spans,carry,encoded)
            a["rules"][0,0,1,r,3] ^= 1
        encoded[0,0,25,0,0] = 1<<60
        with self.assertRaises(ValueError):
            verify.provenance(a,spans,carry,encoded)

    def test_width_grid_and_stats(self):
        a,*_ = blank()
        for name,index,value in (("stats",(0,0,0,0,1),3),("bins",(0,0,23,3),0),
                                 ("train_bins",(0,0,14,3),0),("training",(0,0,14,4),1),
                                 ("grid",(0,0,3,0),1),("grid",(0,0,6,2),1)):
            saved = a[name][index]
            a[name][index] = value
            with self.assertRaises(ValueError):
                verify.grid(a)
            a[name][index] = saved
        a["grid"][0,0,0] += 1
        a["hashes"][0,0,0,62] = b"1"*64
        with self.assertRaisesRegex(ValueError,"digest"):
            verify.grid(a)

    def test_changed_masks_and_schedule_aliases(self):
        a,*_ = blank()
        growing = np.zeros((9,4,12),dtype=np.uint8)
        for name,index,value in (("search",(0,0,0),2),("search",(0,0,1),4),("search",(0,0,2),6),
                                 ("choices",(0,0,0,1,0),2),("grown_choices",(0,0,0),1),
                                 ("hashes",(0,0,0,56),b"0"*64),("hashes",(0,0,0,60),b"1"*64),
                                 ("costs",(0,0,0,63,2),1601.)):
            saved = a[name][index]
            a[name][index] = value
            with self.assertRaises(ValueError):
                verify.equivalences(a,growing)
            a[name][index] = saved

    def test_exact_gate_and_support_exclusion(self):
        a,*_ = blank()
        c,h = a["costs"],a["hashes"]
        c[:,:,0,55,2] = 1300.
        c[:,:,0,61:,2] = 1100.
        c[:,:,1,55,2] = 1550.
        c[:,:,1,63,2] = 1200.
        h[...,55],h[...,63] = b"1"*64,b"2"*64
        doc = score.summarize(c,h)
        self.assertEqual(doc["pooled"]["full_growth_selected"],144)
        self.assertEqual(doc["decision"],"implement")
        verify.bounds(doc,c,h)
        with patch.dict(score.MENUS,full=[*range(56),63]):
            with self.assertRaises(ValueError):
                verify.bounds(doc,c,h)
        doc["pooled"]["full_bpb200"] = 6.
        with self.assertRaisesRegex(ValueError,"selection"):
            verify.bounds(doc,c,h)
        doc["decision"] = "omit"
        with self.assertRaisesRegex(ValueError,"threshold"):
            verify.bounds(doc,c,h)


if __name__=="__main__":
    unittest.main()
