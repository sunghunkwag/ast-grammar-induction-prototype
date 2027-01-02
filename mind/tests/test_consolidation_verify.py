"""Synthetic checks for the consolidation audit, without observations or receipts."""
from hashlib import sha256
import json
import unittest
from unittest.mock import patch

import numpy as np

from consolidation import score,screen,verify
from judge import consolidation,extended
from worlds import continuation


def blank():
    tag = sha256((32768).to_bytes(2,"little")*1600).hexdigest().encode()
    def tags(shape):
        return np.full(shape,tag,dtype="S64")
    def costs(shape):
        return np.broadcast_to([200.,800.,1600.],shape+(3,)).copy()
    v = (16,9,2)
    a = dict(costs=costs(v+(115,)),hashes=tags(v+(115,)),states=tags(v+(3,)),
             masks=np.zeros(v+(7,),dtype=np.uint8),
             training=np.full((9,8,256),1024*verify.UNIT,dtype=np.uint64),
             grid=np.full((9,2,256),1600*verify.UNIT,dtype=np.uint64),
             trace=costs((9,2,256)),tags=tags((9,2,256)),train_unique=np.ones((9,8),dtype=np.int64),
             grown_masks=np.zeros((9,4),dtype=np.uint8),changes=np.zeros((9,3),dtype=np.int64))
    for prefix,m,n in (("",2,1600),("train_",8,1024)):
        groups = n//np.arange(2,34)-1
        a[prefix+"stats"] = np.zeros((9,m,32,8),dtype=np.int64)
        a[prefix+"stats"][...,:2] = groups[:,None]
        a[prefix+"credits"] = np.zeros((9,m,32,9),dtype=np.int64)
        a[prefix+"credits"][...,8] = 1
        a[prefix+"credits"][...,0] = groups-1
    return a


class ConsolidationVerify(unittest.TestCase):
    def test_layout_and_work(self):
        a = blank()
        verify.validate(a)
        a["credits"][0,0,8,8] -= 1
        with self.assertRaisesRegex(ValueError,"credit"):
            verify.validate(a)
        a["stats"] = a["stats"].astype(np.int32)
        with self.assertRaisesRegex(ValueError,"stats"):
            verify.inventory(a)

    def test_return_flow(self):
        a = blank()
        y = np.random.default_rng(281287).integers(2,size=1600)
        row = consolidation.bank(y)
        a["stats"][0,0] = row["stats"]
        a["credits"][0,0] = row["credits"]
        verify.archive(a,"",1600)
        for k in range(8):
            # Availability durations cannot be inferred exactly from credit totals.
            # Set them outside their possible range, then test the other identities by one.
            step = 1600 if k in (6,7) else 1
            a["stats"][0,0,3,k] += step
            with self.assertRaises(ValueError):
                verify.archive(a,"",1600)
            a["stats"][0,0,3,k] -= step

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
        prices = a["training"]
        prices[:,:,171] -= 1
        doc = dict(files={"regimes/results/paths.npz":"a"*64})
        receipt = json.dumps(dict(evidence={"paths.npz":"a"*64}))
        old = dict(training=prices),None,None
        with patch.object(verify.prior,"inherited"),patch.object(verify.Path,"read_text",return_value=receipt), \
             patch.object(verify.controls,"archived",return_value=old), \
             patch.object(verify.controls.prior.controls,"fit",return_value=None):
            verify.inherited(doc,a["hashes"])
            prices[0,0,14] -= 10
            with patch.object(verify.controls,"fit",return_value=([0]*5,None)), \
                 self.assertRaisesRegex(ValueError,"read fit"):
                verify.inherited(doc,a["hashes"])
            doc["files"]["regimes/results/paths.npz"] = "f"*64
            with self.assertRaisesRegex(ValueError,"archive"):
                verify.inherited(doc,a["hashes"])

    def test_replay_and_history(self):
        a = blank()
        for key,index,value in (("hashes",(...,112),b"a"*64),("trace",(1,1,0,0),250.),
                                ("tags",(1,1,0),b"f"*64),("changes",(1,0),1),
                                ("costs",(0,0,0,3,2),1601.)):
            saved = a[key][index].copy()
            a[key][index] = value
            with self.assertRaises(ValueError):
                verify.aliases(a)
            a[key][index] = saved
        a["grown_masks"][0] = [0,255,128,128]
        a["trace"][0,1,255,2] -= 2.
        doc = dict(history=screen.history(a,a))
        verify.history(doc,a)
        doc["history"]["adjacent"][0] *= -1
        with self.assertRaisesRegex(ValueError,"historical prices"):
            verify.history(doc,a)

    def test_exclusion_selection_and_exact_threshold(self):
        a = blank()
        c,h = a["costs"],a["hashes"]
        c[:,:,0,107,2] = 1300.
        c[:,:,0,114,2] = 1100.
        # Paid cost is exactly 7100 bits, so the required gain is 142 bits.
        c[:,:,1,0,2] = 1595.21875
        c[:,:,1,107,2] = 1550.
        c[:,:,1,114,2] = 1453.21875
        h[...,107],h[...,114] = b"1"*64,b"2"*64
        doc = score.summarize(c,h)
        self.assertEqual(doc["pooled"]["full_consolidate_selected"],144)
        self.assertEqual(doc["decision"],"implement")
        verify.bounds(doc,c,h)
        with patch.dict(score.MENUS,full=[*range(108),114]):
            with self.assertRaisesRegex(ValueError,"menu"):
                verify.bounds(doc,c,h)
        doc["windows"]["no_size_commit"][0]["seed"]["pairs"][0] += 1
        with self.assertRaisesRegex(ValueError,"adaptation"):
            verify.bounds(doc,c,h)
        c[0,0,1,114,2] = np.nextafter(1453.21875,np.inf)
        with self.assertRaisesRegex(ValueError,"threshold"):
            verify.bounds(doc,c,h)
        self.assertEqual(score.summarize(c,h)["decision"],"omit")

    def test_continuation_proof(self):
        info = dict(historical=continuation.MONTHS,stream=continuation.STREAM,
                    source=continuation.SNAPSHOT,exact_snapshot=True,years=list(range(2016,2026)),
                    logical=[12425,12625,12825],weather=[800,1000,1200])
        doc = dict(continuation=json.loads(json.dumps(info)))
        with patch.object(extended,"verify_inputs",return_value=(None,info)) as check:
            verify.provenance(doc,False)
            check.assert_not_called()
            verify.provenance(doc,True)
            check.assert_called_once_with((12425,12625))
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
