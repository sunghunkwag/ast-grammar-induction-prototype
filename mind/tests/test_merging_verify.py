"""Tamper tests for the historical and forward merge audit. No home inputs."""
from hashlib import sha256
import unittest
from unittest.mock import patch

import numpy as np

from judge import merging
from merging import score,screen,verify


def blank():
    tag = sha256((32768).to_bytes(2,"little")*1600).hexdigest().encode()
    def tags(shape):
        return np.full(shape,tag,dtype="S64")
    def costs(shape):
        return np.broadcast_to([200.,800.,1600.],shape+(3,)).copy()
    v = (16,9,2)
    a = dict(costs=costs(v+(77,)),hashes=tags(v+(77,)),states=tags(v+(3,)),
             masks=np.zeros(v+(5,),dtype=np.uint8),changed=np.zeros(v,dtype=np.int64),
             training=np.full((9,8,256),1024*verify.UNIT,dtype=np.uint64),
             grid=np.full((9,2,256),1600*verify.UNIT,dtype=np.uint64),
             trace=costs((9,2,256)),tags=tags((9,2,256)),train_unique=np.ones((9,8),dtype=np.int64),
             grown_masks=np.zeros((9,4),dtype=np.uint8),changes=np.zeros((9,3),dtype=np.int64))
    for prefix,m,n in (("",2,1600),("train_",8,1024)):
        starts = range(256,n,256)
        windows = sum(32*(b//2-2) for b in starts)
        validation = sum(b//2-s-2 for b in starts for s in range(2,34))
        a[prefix+"work"] = np.tile([windows,0,validation,0,0,32*(n-256)],(9,m,1))
        a[prefix+"stats"] = np.zeros((9,m,8,5),dtype=np.int64)
        a[prefix+"gains"] = np.zeros((9,m,8))
    return a


class VerifyMerge(unittest.TestCase):
    def test_full_archive_and_layout(self):
        a = blank()
        verify.validate(a)
        a["stats"] = a["stats"].astype(np.int32)
        with self.assertRaisesRegex(ValueError,"stats"):
            verify.validate(a)

    def test_wide_training_and_exact_tie(self):
        rows = np.full((64,256),2**60,dtype=np.uint64)
        rows[0,20:22] -= 1
        # A uint64 reduction wraps column zero to zero and loses the true minimum.
        self.assertEqual(verify.best(rows),20)
        self.assertEqual(verify.best(rows),screen.best(rows))

    def test_all_masks_and_growth(self):
        a = blank()
        t = a["training"]
        t -= np.random.default_rng(339).integers(1<<51,size=t.shape,dtype=np.uint64)
        for w in range(9):
            for seed in range(1,17):
                a["masks"][seed-1,w] = screen.masks(t,w,seed)
            a["grown_masks"][w] = screen.growth(t,w)
        verify.historical(a)
        for r in range(5):
            a["masks"][0,0,1,r] ^= 1
            with self.assertRaisesRegex(ValueError,"mask"):
                verify.historical(a)
            a["masks"][0,0,1,r] ^= 1
        a["grown_masks"][0,1] ^= 1
        with self.assertRaisesRegex(ValueError,"growing"):
            verify.historical(a)

    def test_cells_from_synthetic_observations(self):
        rng = np.random.default_rng(87411)
        for n,key in ((1024,"train_"),(1600,"")):
            y = rng.integers(2,size=n)
            row = merging.bank(y)
            a = blank()
            for name in ("work","stats","gains"):
                a[key+name][0,0] = row[name]
            verify.cells(a,key,n)
            a[key+"work"][0,0,2] += 1
            with self.assertRaisesRegex(ValueError,"work"):
                verify.cells(a,key,n)

    def test_usage_and_aliases(self):
        a = blank()
        for key,index,value in (("stats",(0,0,3,1),1),("gains",(0,0,3),-1.),
                                ("train_unique",(0,0),2),("grid",(0,0,17),18),
                                ("tags",(0,0,4),b"1"*64)):
            saved = a[key][index]
            a[key][index] = value
            training = key.startswith("train_")
            with self.assertRaises(ValueError):
                verify.cells(a,"train_" if training else "",1024 if training else 1600)
            a[key][index] = saved

    def test_control_order_and_replay(self):
        a = blank()
        for key,index,value in (("hashes",(...,76),b"a"*64),("changed",(0,0,1),2),
                                ("trace",(0,0,0,0),250.),("tags",(1,1,170),b"f"*64),
                                ("changes",(1,0),1),("costs",(0,0,0,3,2),1601.)):
            saved = a[key][index].copy()
            a[key][index] = value
            with self.assertRaises(ValueError):
                verify.aliases(a)
            a[key][index] = saved

    def test_history_summary(self):
        a = blank()
        a["grown_masks"][0] = [0,255,128,128]
        a["trace"][0,1,255,2] -= 2.
        doc = dict(history=screen.history(a,a))
        verify.history(doc,a)
        doc["history"]["switches"][0] += 1
        with self.assertRaisesRegex(ValueError,"historical decisions"):
            verify.history(doc,a)
        doc["history"] = screen.history(a,a)
        doc["history"]["adjacent"][0] *= -1
        with self.assertRaisesRegex(ValueError,"historical prices"):
            verify.history(doc,a)

    def test_support_excludes_hindsight_and_exact_gate(self):
        a = blank()
        c,h = a["costs"],a["hashes"]
        c[:,:,0,70,2] = 1300.
        c[:,:,0,76,2] = 1100.
        c[:,:,1,70,2] = 1550.
        c[:,:,1,76,2] = 1200.
        h[...,70],h[...,76] = b"1"*64,b"2"*64
        doc = score.summarize(c,h)
        self.assertEqual(doc["pooled"]["full_merge_selected"],144)
        self.assertEqual(doc["decision"],"implement")
        verify.bounds(doc,c,h)
        with patch.dict(score.MENUS,full=[*range(71),76]):
            with self.assertRaisesRegex(ValueError,"menu"):
                verify.bounds(doc,c,h)
        doc["pooled"]["full_bpb200"] = 1.
        with self.assertRaisesRegex(ValueError,"selection"):
            verify.bounds(doc,c,h)
        doc["decision"] = "omit"
        with self.assertRaisesRegex(ValueError,"threshold"):
            verify.bounds(doc,c,h)


if __name__=="__main__":
    unittest.main()
