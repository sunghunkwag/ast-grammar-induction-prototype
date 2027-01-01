"""Public-audit corruption tests using generated inputs only."""
from hashlib import sha256
import unittest
from unittest.mock import patch

import numpy as np

from edges import screen, score, verify


def blank():
    v = (16,9,2)
    # A neutral code and a single cell at every tick make all choices tie.
    tag = sha256((32768).to_bytes(2,"little")*1600).hexdigest().encode()
    tags = lambda shape:np.full(shape,tag,dtype="S64")
    costs = lambda shape:np.broadcast_to([200.,800.,1600.],shape+(3,)).copy()
    training = np.zeros((9,8,48,5),dtype=object)
    training[:,:,25] = 32*1024*verify.UNIT
    prices = np.zeros((9,2,32,48,5),dtype=np.uint64)
    prices[:,:,:,25] = 1600*verify.UNIT
    usage = np.zeros(v+(4,5),dtype=np.uint32)
    usage[...,0] = 1600*32
    a = dict(costs=costs(v+(49,)),hashes=tags(v+(49,)),states=tags(v+(3,)),
             rules=np.zeros(v+(3,48),dtype=np.uint8),usage=usage,structure=np.zeros_like(usage),
             grown=costs((9,4)),grown_hashes=tags((9,4)),changes=np.zeros((9,3),dtype=np.int64),
             training=screen.pack(training),grid=np.full((9,2,32,8),1600*verify.UNIT,dtype=np.uint64),
             prices=prices,indices=np.tile(np.array([[0,0],[0,7]],dtype=np.uint8),(9,2,1,1)),
             removed=costs((9,9,8)),removed_hashes=tags((9,9,8)))
    hist = np.full((9,8,256),1024*verify.UNIT,dtype=np.uint64)
    return a,hist


class EdgeAudit(unittest.TestCase):
    def test_complete_panel_and_corrupt_inventory(self):
        a,hist = blank()
        self.assertFalse(verify.validate(a,hist).any())
        a["changes"] = a["changes"].astype(float)
        with self.assertRaises(ValueError):
            verify.validate(a,hist)

    def test_exact_grid_arithmetic_and_width_ties(self):
        a,_ = blank()
        verify.grid(a)
        for name,idx in (("grid",(3,1,19,7)),("prices",(1,1,14,25,2)),
                         ("indices",(8,0,1,0)),("costs",(15,8,0,47,2))):
            a[name][idx] += 1
            with self.assertRaises(ValueError):
                verify.grid(a)
            a[name][idx] -= 1

    def test_training_donors_and_restricted_prior(self):
        a,hist = blank()
        rng = np.random.default_rng(128)
        train = rng.integers(1,1<<58,(9,8,48,5)).astype(object)
        train[:,:,25] += 560*verify.UNIT
        train[:,:,24:,3] = train[:,:,24:,1]
        a["training"] = screen.pack(train)
        hist -= rng.integers(100*verify.UNIT,size=hist.shape,dtype=np.uint64)
        for i in range(16):
            for w in range(9):
                a["rules"][i,w] = screen.policies(train,w,i+1)
        growth = verify.provenance(a,hist)
        np.testing.assert_array_equal(growth[8],screen.growth(train,8))
        with patch.object(screen,"MEMORYLESS",tuple(reversed(screen.MEMORYLESS))):
            with self.assertRaises(ValueError):
                verify.provenance(a,hist)
        a["rules"][1,2,0,0,5] ^= 1
        with self.assertRaises(ValueError):
            verify.provenance(a,hist)

    def test_graph_activity_and_hash_consistency(self):
        a,_ = blank()
        grown = np.zeros((9,4,48),dtype=np.uint8)
        verify.structure(a)
        for name,idx in (("usage",(1,4,0,1,0)),("structure",(0,1,0,1,4))):
            a[name][idx] += 1
            with self.assertRaises(ValueError):
                verify.structure(a)
            a[name][idx] -= 1
        verify.equivalences(a,grown)
        for name,idx in (("removed",(1,2,3,2)),("removed_hashes",(0,4,6)),
                         ("hashes",(1,4,0,11)),("grown_hashes",(8,3))):
            old = a[name][idx]
            a[name][idx] = 1599 if name=="removed" else b"3"*64
            with self.assertRaises(ValueError):
                verify.equivalences(a,grown)
            a[name][idx] = old

    def test_hindsight_cannot_win_on_support(self):
        a,_ = blank()
        c,h = a["costs"],a["hashes"]
        c[:,:,0,43,2] = 1300
        c[:,:,0,47:,2] = 1100
        c[:,:,1,43,2] = 1550
        c[:,:,1,48,2] = 1200
        h[...,43],h[...,48] = b"1"*64,b"2"*64
        doc = score.summarize(c,h)
        self.assertEqual(doc["pooled"]["full_graph_selected"],144)
        self.assertEqual(doc["decision"],"implement")
        verify.bounds(doc,c,h)
        with patch.dict(score.MENUS,full=[*range(44),48]):
            with self.assertRaises(ValueError):
                verify.bounds(doc,c,h)
        doc["pooled"]["full_bpb200"] = 1200/200
        with self.assertRaises(ValueError):
            verify.bounds(doc,c,h)
        doc["decision"] = "omit"
        with self.assertRaisesRegex(ValueError,"threshold"):
            verify.bounds(doc,c,h)


if __name__=="__main__":
    unittest.main()
