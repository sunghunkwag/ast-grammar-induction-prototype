"""Synthetic corruption checks for the independent span audit."""
from hashlib import sha256
import unittest
from unittest.mock import patch

import numpy as np

from span import score,screen,verify


def blank():
    v = (16,9,2)
    tag = sha256((32768).to_bytes(2,"little")*1600).hexdigest().encode()
    def tags(shape):
        return np.full(shape,tag,dtype="S64")
    def costs(shape):
        return np.broadcast_to([200.,800.,1600.],shape+(3,)).copy()
    pairs = 1024//np.arange(2,34)-1
    training = np.broadcast_to(pairs[:,None,None]/16,(9,8,2,32,4,4)).copy()
    a = dict(costs=costs(v+(59,)),hashes=tags(v+(59,)),states=tags(v+(3,)),
             matrices=np.full(v+(5,4,4),.25),training=training,
             grid=np.full(v+(10,32),1600*verify.UNIT,dtype=np.uint64),
             grown=costs((9,4)),grown_hashes=tags((9,4)),changes=np.zeros((9,3),dtype=np.int64))
    carry = np.full((9,8,256),1024*verify.UNIT,dtype=np.uint64)
    graph = np.zeros((9,8,48,5),dtype=object)
    graph[:,:,25] = 32*1024*verify.UNIT
    return a,carry,screen.previous.pack(graph)


class SpanVerification(unittest.TestCase):
    def test_complete_inventory_and_corruption(self):
        a,c,g = blank()
        self.assertTrue((verify.validate(a,c,g)==.25).all())
        a["changes"] = a["changes"].astype(float)
        with self.assertRaises(ValueError):
            verify.validate(a,c,g)

    def test_complete_group_counts_and_flow(self):
        a,_,_ = blank()
        training = a["training"]
        verify.counts(training)
        training[0,0,0,0,0,1] += 2.
        with self.assertRaisesRegex(ValueError,"complete"):
            verify.counts(training)
        training[0,0,0,0,0,0] -= 2.
        with self.assertRaisesRegex(ValueError,"endpoints"):
            verify.counts(training)

    def test_matrix_and_historical_panel_checks(self):
        a,carry,encoded = blank()
        rng = np.random.default_rng(134)
        # Disjoint synthetic raw fragments produce fractional memberships.
        train = a["training"]
        for i in range(3):
            y = rng.integers(2,size=1024)
            for j,layout in enumerate(("adaptive","random")):
                train[i,0,j] = screen.span.train(y,layout)
        carry -= rng.integers(100*verify.UNIT,size=carry.shape,dtype=np.uint64)
        graph = screen.previous.unpack(encoded)
        graph[:,:,25] -= rng.integers(1<<40,size=graph[:,:,25].shape)
        graph[:,:,25,3] = graph[:,:,25,1]
        encoded = screen.previous.pack(graph)
        for w in range(9):
            for i in range(16):
                a["matrices"][i,w] = screen.matrices(train,w,i+1)
        grown = verify.provenance(a,carry,encoded)
        np.testing.assert_array_equal(grown[4],screen.growth(train,4))
        with patch.object(screen,"MEMORYLESS",tuple(reversed(screen.MEMORYLESS))):
            with self.assertRaises(ValueError):
                verify.provenance(a,carry,encoded)
        for k in range(5):
            m = a["matrices"][0,0,1,k]
            m[:,[1,2]] = m[:,[2,1]]
            with self.assertRaisesRegex(ValueError,"donor"):
                verify.provenance(a,carry,encoded)
            m[:,[1,2]] = m[:,[2,1]]
        encoded[0,0,25,2,0] = 1<<60
        with self.assertRaises(ValueError):
            verify.provenance(a,carry,encoded)

    def test_minima_layout_and_digest(self):
        a,_,_ = blank()
        g = a["grid"]
        verify.grid(a)
        # Both choices are exact minima. The earlier method wins even
        # when only the later method has a minimum at the first width.
        g[:,0,0,0,0] += 256
        a["hashes"][1,0,0,57] = b"1"*64
        with self.assertRaisesRegex(ValueError,"digest"):
            verify.grid(a)
        a["hashes"][1,0,0,57] = a["hashes"][0,0,0,57]
        g[:,0,0,4,0] += 256
        with self.assertRaisesRegex(ValueError,"layout"):
            verify.grid(a)
        g[:,0,0,4,0] -= 256
        g[:,0,0,7,3] -= verify.UNIT
        with self.assertRaisesRegex(ValueError,"price"):
            verify.grid(a)
        a["costs"][:,0,0,58,2] -= 1.
        verify.grid(a)

    def test_equivalence_corruption(self):
        a,_,_ = blank()
        grown = np.full((9,4,4,4),.25)
        verify.equivalences(a,grown)
        for name,idx in (("hashes",(0,0,0,44)),("hashes",(0,0,0,51)),
                         ("grown_hashes",(1,2)),("grid",(3,0,0,8,7))):
            old = a[name][idx]
            a[name][idx] = 1 if name=="grid" else b"3"*64
            with self.assertRaises(ValueError):
                verify.equivalences(a,grown)
            a[name][idx] = old

    def test_support_excludes_strength_search(self):
        a,_,_ = blank()
        c,h = a["costs"],a["hashes"]
        c[:,:,0,50,2] = 1300.
        c[:,:,0,54:,2] = 1100.
        c[:,:,1,50,2] = 1550.
        c[:,:,1,56,2] = 1200.
        h[...,50],h[...,56] = b"1"*64,b"2"*64
        doc = score.summarize(c,h)
        self.assertEqual(doc["pooled"]["full_span_selected"],144)
        self.assertEqual(doc["decision"],"implement")
        verify.bounds(doc,c,h)
        with patch.dict(score.MENUS,full=[*range(51),54]):
            with self.assertRaises(ValueError):
                verify.bounds(doc,c,h)
        doc["pooled"]["full_bpb200"] = 1200/200
        with self.assertRaisesRegex(ValueError,"selection"):
            verify.bounds(doc,c,h)
        doc["decision"] = "omit"
        with self.assertRaisesRegex(ValueError,"threshold"):
            verify.bounds(doc,c,h)


if __name__=="__main__":
    unittest.main()
