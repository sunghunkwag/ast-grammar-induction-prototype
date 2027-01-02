"""Synthetic checks for the branching_memory audit, without observations or receipts."""
from hashlib import sha256
import json
import unittest
from unittest.mock import patch

import numpy as np

from branching_memory import score,screen,verify
from judge import branching_memory,extended
from worlds import continuation


def blank():
    tag = sha256((32768).to_bytes(2,"little")*1600).hexdigest().encode()
    def tags(shape):
        return np.full(shape,tag,dtype="S64")
    def costs(shape):
        return np.broadcast_to([200.,800.,1600.],shape+(3,)).copy()
    v = (16,9,2)
    a = dict(costs=costs(v+(126,)),hashes=tags(v+(126,)),states=tags(v+(3,)),
             masks=np.zeros(v+(7,),dtype=np.uint8),
             training=np.full((9,8,16),1024*verify.UNIT,dtype=np.uint64),
             grid=np.full((9,2,16),1600*verify.UNIT,dtype=np.uint64),
             trace=costs((9,2,16)),tags=tags((9,2,16)),train_unique=np.ones((9,8),dtype=np.int64),
             grown_masks=np.zeros((9,4),dtype=np.uint8),changes=np.zeros((9,3),dtype=np.int64))
    for prefix,m,n in (("",2,1600),("train_",8,1024)):
        groups = n//np.arange(2,34)-1
        stats = np.zeros((9,m,32,16,12),dtype=np.int64)
        cells = np.zeros((9,m,32,16,5),dtype=np.int64)
        g = groups[:,None]
        stats[...,0] = g
        stats[...,1] = 2*g
        stats[...,2] = 2*g-1
        stats[...,3] = 1
        stats[...,4] = g-1
        stats[...,6] = (g-1)*(np.arange(16)&1)
        stats[...,10] = 4*g
        stats[...,11] = 1
        cells[...,4] = 1
        cells[...,0] = g-1
        a[prefix+"stats"] = stats
        a[prefix+"cells"] = cells
    return a


class BranchVerify(unittest.TestCase):
    def test_layout_and_work(self):
        a = blank()
        verify.validate(a)
        a["cells"][0,0,8,8,4] -= 1
        with self.assertRaisesRegex(ValueError,"pruning"):
            verify.validate(a)
        a["stats"] = a["stats"].astype(np.int32)
        with self.assertRaisesRegex(ValueError,"stats"):
            verify.inventory(a)

    def test_return_flow(self):
        a = blank()
        y = np.random.default_rng(281287).integers(2,size=1600)
        row = branching_memory.bank(y)
        a["stats"][0,0] = row["stats"]
        a["cells"][0,0] = row["cells"]
        verify.archive(a,"",1600)
        for k in range(12):
            a["stats"][0,0,3,12,k] += 5000
            with self.assertRaises(ValueError):
                verify.archive(a,"",1600)
            a["stats"][0,0,3,12,k] -= 5000

    def test_historical_prices_and_growth(self):
        a = blank()
        t = a["training"]
        t -= np.random.default_rng(6116).integers(1<<51,size=t.shape,dtype=np.uint64)
        for w in range(9):
            for seed in range(1,17):
                a["masks"][seed-1,w] = screen.masks(t,w,seed)
            a["grown_masks"][w] = screen.growth(t,w)
        verify.historical(a)
        for r in range(7):
            a["masks"][0,0,1,r] ^= 1
            with self.assertRaisesRegex(ValueError,"mask"):
                verify.historical(a)
            a["masks"][0,0,1,r] ^= 1
        a["grown_masks"][0,1] ^= 1
        with self.assertRaisesRegex(ValueError,"growing"):
            verify.historical(a)

    def test_inherited_fits_and_receipt(self):
        a = blank()
        prices = np.full((9,8,256),1024*verify.UNIT,dtype=np.uint64)
        prices[:,:,171] -= 1
        doc = dict(files={"consolidation/results/paths.npz":"a"*64})
        receipt = json.dumps(dict(evidence={"paths.npz":"a"*64}))
        old = dict(training=prices),None,None
        with patch.object(verify.prior,"inherited"),patch.object(verify.Path,"read_text",return_value=receipt), \
             patch.object(verify.controls,"archived",return_value=old), \
             patch.object(verify.controls.prior.controls,"fit",return_value=None):
            verify.inherited(doc,a["hashes"])
            prices[0,0,14] -= 10
            with patch.object(verify.controls,"fit",return_value=([0]*5,None)), \
                 self.assertRaisesRegex(ValueError,"delayed-write fit"):
                verify.inherited(doc,a["hashes"])
            doc["files"]["consolidation/results/paths.npz"] = "f"*64
            with self.assertRaisesRegex(ValueError,"archive"):
                verify.inherited(doc,a["hashes"])

    def test_replay_and_history(self):
        a = blank()
        for key,index,value in (("hashes",(...,123),b"a"*64),("trace",(1,1,0,0),250.),
                                ("tags",(1,1,0),b"f"*64),("changes",(1,0),1),
                                ("costs",(0,0,0,3,2),1601.)):
            saved = a[key][index].copy()
            a[key][index] = value
            with self.assertRaises(ValueError):
                verify.aliases(a)
            a[key][index] = saved
        a["grown_masks"][0] = [0,15,8,8]
        a["trace"][0,1,15,2] -= 2.
        doc = dict(history=screen.history(a,a))
        verify.history(doc,a)
        doc["history"]["adjacent"][0] *= -1
        with self.assertRaisesRegex(ValueError,"historical prices"):
            verify.history(doc,a)

    def test_exclusion_selection_and_exact_threshold(self):
        a = blank()
        c,h = a["costs"],a["hashes"]
        c[:,:,0,118,2] = 1300.
        c[:,:,0,125,2] = 1100.
        # Paid cost is exactly 7100 bits, so the required gain is 142 bits.
        c[:,:,1,0,2] = 1595.21875
        c[:,:,1,118,2] = 1550.
        c[:,:,1,125,2] = 1453.21875
        h[...,118],h[...,125] = b"1"*64,b"2"*64
        doc = score.summarize(c,h)
        self.assertEqual(doc["pooled"]["full_branch_selected"],144)
        self.assertEqual(doc["decision"],"implement")
        verify.bounds(doc,c,h)
        with patch.dict(score.MENUS,full=[*range(119),125]):
            with self.assertRaisesRegex(ValueError,"menu"):
                verify.bounds(doc,c,h)
        doc["windows"]["no_mature"][0]["seed"]["pairs"][0] += 1
        with self.assertRaisesRegex(ValueError,"adaptation"):
            verify.bounds(doc,c,h)
        c[0,0,1,125,2] = np.nextafter(1453.21875,np.inf)
        with self.assertRaisesRegex(ValueError,"threshold"):
            verify.bounds(doc,c,h)
        self.assertEqual(score.summarize(c,h)["decision"],"omit")

    def test_continuation_proof(self):
        info = dict(historical=continuation.MONTHS,stream=continuation.STREAM,
                    source=continuation.SNAPSHOT,exact_snapshot=True,years=list(range(2016,2026)),
                    logical=[12825,13025,13225],weather=[1200,1400,1600])
        doc = dict(continuation=json.loads(json.dumps(info)))
        with patch.object(extended,"verify_inputs",return_value=(None,info)) as check:
            verify.provenance(doc,False)
            check.assert_not_called()
            verify.provenance(doc,True)
            check.assert_called_once_with((12825,13025))
            info["exact_snapshot"] = False
            with self.assertRaisesRegex(ValueError,"Private weather"):
                verify.provenance(doc,True)
        for key in ("weather","logical","stream","historical","source"):
            doc["continuation"][key][0] += 1
            with self.assertRaises(ValueError):
                verify.provenance(doc,False)
            doc["continuation"][key][0] -= 1


if __name__=="__main__":
    unittest.main()
