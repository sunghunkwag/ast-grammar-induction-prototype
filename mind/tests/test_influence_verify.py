"""Synthetic public and private evidence checks. No access to home streams."""
from hashlib import sha256
import json
import unittest
from unittest.mock import patch

import numpy as np

from influence import score,screen,verify
from judge import extended,home
from worlds import continuation


def blank():
    tag = sha256((32768).to_bytes(2,"little")*1600).hexdigest().encode()
    def tags(shape):
        return np.full(shape,tag,dtype="S64")
    def costs(shape):
        return np.broadcast_to([200.,800.,1600.],shape+(3,)).copy()
    v = (16,9,2)
    return dict(costs=costs(v+(137,)),hashes=tags(v+(137,)),states=tags(v+(3,)),
                changed=np.zeros(v+(12,),dtype=np.int64),training=tags((9,8)),
                matrices=np.zeros((9,136,16,16),dtype=np.int16),
                trace=costs((9,136)),tags=tags((9,136)),changes=np.zeros((9,3),dtype=np.int64))


class InfluenceVerify(unittest.TestCase):
    def test_layout_and_aliases(self):
        a = blank()
        verify.validate(a)
        for key,index,value in (("hashes",(...,135),b"f"*64),("hashes",(...,130),b"f"*64),
                                ("changed",(...,4),1),("trace",(1,1,0),250.),
                                ("tags",(1,1),b"f"*64),("changes",(1,0),1),
                                ("costs",(0,0,0,3,2),1601.)):
            saved = a[key][index].copy()
            a[key][index] = value
            with self.assertRaises(ValueError):
                verify.aliases(a)
            a[key][index] = saved
        a["matrices"][0,0,0,0] = -24576
        verify.inventory(a)
        a["matrices"][0,0,0,1] = 1
        with self.assertRaisesRegex(ValueError,"Frobenius"):
            verify.inventory(a)
        a["matrices"] = a["matrices"].astype(np.int32)
        with self.assertRaisesRegex(ValueError,"matrices"):
            verify.inventory(a)

    def test_nonzero_matrix_alias_and_chronology(self):
        a = blank()
        a["matrices"][0,0,0,0] = 1
        for seed in (0,8):
            # Positive diagonal map equals itself under three interventions.
            a["hashes"][seed,0,1,[129,131,132,133]] = b"1"*64
            a["changed"][seed,0,1] = 7
            a["changed"][seed,0,1,[4,6,7,8]] = 0
            if np.random.default_rng(seed+1).permutation(16)[0]==0:
                a["hashes"][seed,0,1,130] = b"1"*64
                a["changed"][seed,0,1,5] = 0
        a["tags"][0,0] = b"1"*64
        verify.aliases(a)
        a["tags"][0,0] = b"2"*64
        with self.assertRaisesRegex(ValueError,"Identical matrices"):
            verify.aliases(a)
        a["matrices"][0,verify.ROUND[2],1,1] = -3
        a["trace"][0,verify.ROUND[2],2] -= 4.
        doc = dict(history=screen.history(a,a))
        verify.history(doc,a)
        doc["history"]["adjacent"][1] *= -1
        with self.assertRaisesRegex(ValueError,"historical prices"):
            verify.history(doc,a)

    def test_inherited_fits_and_receipt(self):
        h = blank()["hashes"]
        prices = np.full((9,8,16),1024*verify.prior.UNIT,dtype=np.uint64)
        doc = dict(files={"branching_memory/results/paths.npz":"a"*64})
        receipt = json.dumps(dict(evidence={"paths.npz":"a"*64}))
        old = dict(training=prices),None,None
        with patch.object(verify.prior,"inherited"),patch.object(verify.Path,"read_text",return_value=receipt), \
             patch.object(verify.controls,"archived",return_value=old), \
             patch.object(verify.controls.prior.controls,"fit",return_value=None):
            verify.inherited(doc,h)
            h[3,0,0,118] = b"1"*64
            with self.assertRaisesRegex(ValueError,"alias"):
                verify.inherited(doc,h)
            doc["files"]["branching_memory/results/paths.npz"] = "f"*64
            with self.assertRaisesRegex(ValueError,"archive"):
                verify.inherited(doc,h)

    def test_private_refit_rejects_unmatched_training_or_matrix(self):
        a = blank()
        doc = dict(files={})
        train = dict(g=np.zeros((8,256)),H=np.zeros((8,256,256)))
        with patch.object(screen,"source_id",return_value=home.version({})), \
             patch.object(screen,"training",return_value=train), \
             patch.object(screen,"checkpoint",return_value=dict(matrices=a["matrices"][0])):
            with self.assertRaisesRegex(ValueError,"training moments"):
                verify.refit(doc,a)
            a["training"] = screen.training_tags(home.stack([train]*9))
            a["matrices"][0,0,1,1] = 1
            with self.assertRaisesRegex(ValueError,"Private refit"):
                verify.refit(doc,a)

    def test_exact_threshold_and_support_lock(self):
        a = blank()
        c,h = a["costs"],a["hashes"]
        c[:,:,0,129,2] = 1300.
        c[:,:,0,131,2] = 1100.
        # Paid cost is exactly 7100 bits, so the required gain is 142 bits.
        c[:,:,1,0,2] = 1595.21875
        c[:,:,1,129,2] = 1453.21875
        c[:,:,1,131,2] = 1200.
        h[...,129],h[...,131] = b"1"*64,b"2"*64
        doc = score.summarize(c,h)
        self.assertEqual(doc["pooled"]["full_influence_selected"],144)
        self.assertEqual(doc["decision"],"implement")
        verify.bounds(doc,c,h)
        with patch.dict(score.MENUS,full=[*range(130),131]):
            with self.assertRaisesRegex(ValueError,"menu"):
                verify.bounds(doc,c,h)
        doc["windows"]["nonnegative"][0]["seed"]["pairs"][0] += 1
        with self.assertRaisesRegex(ValueError,"adaptation"):
            verify.bounds(doc,c,h)
        c[0,0,1,129,2] = np.nextafter(1453.21875,np.inf)
        with self.assertRaisesRegex(ValueError,"threshold"):
            verify.bounds(doc,c,h)
        self.assertEqual(score.summarize(c,h)["decision"],"omit")

    def test_continuation_proof(self):
        info = dict(historical=continuation.MONTHS,stream=continuation.STREAM,
                    source=continuation.SNAPSHOT,exact_snapshot=True,years=list(range(2016,2026)),
                    logical=[13225,13425,13625],weather=[1600,1800,2000])
        doc = dict(continuation=json.loads(json.dumps(info)))
        with patch.object(extended,"verify_inputs",return_value=(None,info)) as check:
            verify.provenance(doc,False)
            check.assert_not_called()
            verify.provenance(doc,True)
            check.assert_called_once_with((13225,13425))
            info["exact_snapshot"] = False
            with self.assertRaisesRegex(ValueError,"Private weather"):
                verify.provenance(doc,True)
        for key in ("weather","logical","stream","historical","source"):
            doc["continuation"][key][0] += 1
            with self.assertRaises(ValueError):
                verify.provenance(doc,False)
            doc["continuation"][key][0] -= 1
