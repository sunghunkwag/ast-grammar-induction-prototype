"""Synthetic checks for the duration audit, without observations or receipts."""
from hashlib import sha256
import json
import unittest
from unittest.mock import patch

import numpy as np

from duration import score,screen,verify
from judge import duration,extended
from worlds import continuation


def blank():
    tag = sha256((32768).to_bytes(2,"little")*1600).hexdigest().encode()
    def tags(shape):
        return np.full(shape,tag,dtype="S64")
    def costs(shape):
        return np.broadcast_to([200.,800.,1600.],shape+(3,)).copy()
    v = (16,9,2)
    starts = range(256,1600,256)
    windows = sum(32*(b//2-2) for b in starts)
    validation = sum(b//2-s-2 for b in starts for s in range(2,34))
    a = dict(costs=costs(v+(91,)),hashes=tags(v+(91,)),states=tags(v+(3,)),
             masks=np.zeros(v+(3,),dtype=np.uint8),
             training=np.full((9,8,256),1024*verify.UNIT,dtype=np.uint64),
             grid=np.full((9,2,256),1600*verify.UNIT,dtype=np.uint64),
             trace=costs((9,2,256)),tags=tags((9,2,256)),train_unique=np.ones((9,8),dtype=np.int64),
             grown_masks=np.zeros((9,4),dtype=np.uint8),changes=np.zeros((9,3),dtype=np.int64),
             merge_work=np.tile([windows,0,validation,0,0,32*(1600-256)],(9,2,1)))
    for prefix,m,n in (("",2,1600),("train_",8,1024)):
        # Every observed exposure in this structural fixture ends in a change.
        widths = np.arange(2,34)
        a[prefix+"stats"] = np.zeros((9,m,32,9,2),dtype=np.int64)
        a[prefix+"stats"][...,0,:] = (n-widths)[:,None]
        a[prefix+"tails"] = np.zeros((9,m,32,9),dtype=np.int64)
        a[prefix+"tails"][...,0] = widths
    return a


class DurationVerify(unittest.TestCase):
    def test_layout_and_work(self):
        a = blank()
        verify.validate(a)
        a["merge_work"][0,0,2] += 1
        with self.assertRaisesRegex(ValueError,"merge work"):
            verify.validate(a)
        a["stats"] = a["stats"].astype(np.int32)
        with self.assertRaisesRegex(ValueError,"stats"):
            verify.inventory(a)

    def test_censored_flow_and_aliases(self):
        a = blank()
        for key,index in (("stats",(0,0,1,4,1)),("tails",(0,1,3,4)),
                          ("train_stats",(0,0,4,2,0)),("train_tails",(0,0,4,2)),
                          ("train_unique",(0,0)),("grid",(0,0,4))):
            a[key][index] += 1
            train = key.startswith("train_")
            with self.assertRaises(ValueError):
                verify.ages(a,"train_" if train else "",1024 if train else 1600)
            a[key][index] -= 1
        # Impossible transition, even though the totals still agree.
        a["tails"][0,1,2,:2] += [-1,1]
        with self.assertRaisesRegex(ValueError,"transitions"):
            verify.ages(a,"",1600)

    def test_open_last_age_and_irregular_runs(self):
        rng = np.random.default_rng(14905)
        a = blank()
        for n,key in ((1024,"train_"),(1600,"")):
            for i,y in enumerate((np.zeros(n,dtype=int),rng.integers(2,size=n))):
                stats,tails = duration._history(y)[-2:]
                a[key+"stats"][i,0] = stats
                a[key+"tails"][i,0] = tails
            verify.ages(a,key,n)

    def test_historical_prices_and_growth(self):
        a = blank()
        t = a["training"]
        t -= np.random.default_rng(6116).integers(1<<51,size=t.shape,dtype=np.uint64)
        for w in range(9):
            for seed in range(1,17):
                a["masks"][seed-1,w] = screen.masks(t,w,seed)
            a["grown_masks"][w] = screen.growth(t,w)
        verify.historical(a)
        for r in range(3):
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
        doc = dict(files={"merging/results/paths.npz":"a"*64})
        receipt = json.dumps(dict(evidence={"paths.npz":"a"*64}))
        old = dict(training=prices),None,None
        with patch.object(verify.prior,"inherited"),patch.object(verify.Path,"read_text",return_value=receipt), \
             patch.object(verify.controls,"archived",return_value=old), \
             patch.object(verify.controls.prior.controls,"fit",return_value=None):
            verify.inherited(doc,a["hashes"])
            prices[0,0,14] -= 10
            with patch.object(verify.controls,"fit",return_value=([0]*5,None)), \
                 self.assertRaisesRegex(ValueError,"merge fit"):
                verify.inherited(doc,a["hashes"])
            doc["files"]["merging/results/paths.npz"] = "f"*64
            with self.assertRaisesRegex(ValueError,"archive"):
                verify.inherited(doc,a["hashes"])

    def test_replay_and_history(self):
        a = blank()
        for key,index,value in (("hashes",(...,89),b"a"*64),("trace",(1,1,0,0),250.),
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
        c[:,:,0,84,2] = 1300.
        c[:,:,0,90,2] = 1100.
        # Paid cost is exactly 7100 bits, so the required gain is 142 bits.
        c[:,:,1,0,2] = 1595.21875
        c[:,:,1,84,2] = 1550.
        c[:,:,1,90,2] = 1453.21875
        h[...,84],h[...,90] = b"1"*64,b"2"*64
        doc = score.summarize(c,h)
        self.assertEqual(doc["pooled"]["full_duration_selected"],144)
        self.assertEqual(doc["decision"],"implement")
        verify.bounds(doc,c,h)
        with patch.dict(score.MENUS,full=[*range(85),90]):
            with self.assertRaisesRegex(ValueError,"menu"):
                verify.bounds(doc,c,h)
        doc["windows"]["short_age"][0]["seed"]["pairs"][0] += 1
        with self.assertRaisesRegex(ValueError,"adaptation"):
            verify.bounds(doc,c,h)
        c[0,0,1,90,2] = np.nextafter(1453.21875,np.inf)
        with self.assertRaisesRegex(ValueError,"threshold"):
            verify.bounds(doc,c,h)
        self.assertEqual(score.summarize(c,h)["decision"],"omit")

    def test_continuation_proof(self):
        info = dict(historical=continuation.MONTHS,stream=continuation.STREAM,
                    source=continuation.SNAPSHOT,exact_snapshot=True,years=list(range(2016,2026)),
                    logical=[11625,11825,12025],weather=[0,200,400])
        doc = dict(continuation=json.loads(json.dumps(info)))
        with patch.object(extended,"verify_inputs",return_value=(None,info)) as check:
            verify.provenance(doc,False)
            check.assert_not_called()
            verify.provenance(doc,True)
            check.assert_called_once_with((11625,11825))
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
