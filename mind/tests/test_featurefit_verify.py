"""Small synthetic archive and immutable allocation checks."""
from hashlib import sha256
import unittest
import numpy as np

from featurefit import screen,verify
from worlds import continuation


def blank():
    tag = sha256((32768).to_bytes(2,"little")*1600).hexdigest().encode()
    def tags(shape):
        return np.full(shape,tag,dtype="S64")
    def costs(shape):
        return np.broadcast_to([200.,800.,1600.],shape+(3,)).copy()
    train = np.zeros((9,8,2,12,12),dtype=np.int16)
    v = (16,9,2)
    return dict(costs=costs(v+(255,)),hashes=tags(v+(255,)),states=tags(v+(3,)),
                changed=np.zeros(v+(13,),dtype=np.int64),training=train,learning=np.ones((9,8,2,9)),
                policy=np.full((9,136),sha256(bytes(288)).hexdigest().encode(),dtype="S64"),
                final_detached=costs((9,)),final_detached_tags=tags((9,)),
                replay_tags=tags((9,2,2,6)),member_tags=tags((9,9,16)),support_member_tags=tags((9,8,16)),
                trace=costs((9,136)),tags=tags((9,136)),changes=np.zeros((9,3),dtype=np.int64),
                switches=np.zeros((9,3),dtype=np.int64))


class Verification(unittest.TestCase):
    def test_public(self):
        a = blank()
        verify.validate(a)
        verify.history(dict(history=screen.history(a,a)),a)
        for key,index,value in (("hashes",(...,246),b"f"*64),("changed",(0,1,0,4),1),
                                ("training",(0,1,0,0,0),-8200),("learning",(0,1,1,0),5),
                                ("costs",(0,0,0,3,2),1601.),("replay_tags",(2,0,0,0),b".")):
            old = a[key][index].copy()
            a[key][index] = value
            with self.assertRaises(ValueError):
                verify.validate(a)
            a[key][index] = old

    def test_nontrivial_average(self):
        a = blank()
        a["training"] = np.random.default_rng(570).integers(-2023,2024,(9,8,2,12,12),dtype=np.int16)
        for w in [3,4]:
            q = screen.all_fits(a["training"],w)
            a["policy"][w] = [screen.sha(m,"<i2") for m in q[:136]]
            np.testing.assert_array_equal(verify.refits(a,w),q)
        a["training"][6,0,0,1,1] += 99
        with self.assertRaises(ValueError):
            verify.refits(a,4)

    def test_bound(self):
        x = blank()
        c,h = x["costs"],x["hashes"]
        c[:,:,1,246] -= [5.,12.,16.]
        h[:,:,1,246] = b"f"*64
        d = screen.summarize(c,h)
        verify.bounds(d,c,h)
        d["decision"] = "implement"
        with self.assertRaisesRegex(ValueError,"threshold"):
            verify.bounds(d,c,h)

    def test_allocation(self):
        info = dict(source=list(continuation.SNAPSHOT),exact_snapshot=True,
                    historical=list(continuation.MONTHS),stream=list(continuation.STREAM),
                    years=list(range(2016,2026)),logical=[16825,17025,17225],weather=[5200,5400,5600])
        verify.provenance(dict(continuation=info),False)
        info["weather"][0] += 1
        with self.assertRaisesRegex(ValueError,"continuation offsets"):
            verify.provenance(dict(continuation=info),False)
