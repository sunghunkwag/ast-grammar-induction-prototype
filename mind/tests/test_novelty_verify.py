from hashlib import sha256
import unittest

import numpy as np

from novelty import screen,verify


def blank():
    tag = sha256((32768).to_bytes(2,"little")*1600).hexdigest().encode()
    def tags(shape):
        return np.full(shape,tag,dtype="S64")
    def costs(shape):
        return np.broadcast_to([200.,800.,1600.],shape+(3,)).copy()
    train = np.zeros((9,8,16,32,4,2),dtype=np.uint16)
    train[:,:,:,0,0,0] = 1
    v = (16,9,2)
    policy = [screen.sha(screen.fit_subset(train,1,m),"u1") for m in screen.SUBSETS]
    return dict(costs=costs(v+(167,)),hashes=tags(v+(167,)),states=tags(v+(3,)),
                changed=np.zeros(v+(10,),dtype=np.int64),training=train,
                policy=np.tile(np.array(policy,dtype="S64"),(9,1)),
                growing=costs((9,4)),growing_tags=tags((9,4)),member_tags=tags((9,9,16)),
                support_member_tags=tags((9,8,16)),
                trace=costs((9,136)),tags=tags((9,136)),changes=np.zeros((9,3),dtype=np.int64),
                switches=np.zeros((9,3),dtype=np.int64))


class NoveltyVerification(unittest.TestCase):
    def test_archive(self):
        a = blank()
        verify.validate(a)
        for key,index,value in (("hashes",(...,135),b"f"*64),("hashes",(...,161),b"f"*64),
                                ("changed",(...,4),1),("trace",(1,1,0),250.),
                                ("tags",(1,1),b"f"*64),("changes",(1,0),1),
                                ("costs",(0,0,0,3,2),1601.)):
            saved = a[key][index].copy()
            a[key][index] = value
            with self.assertRaises(ValueError):
                verify.aliases(a)
            a[key][index] = saved
        a["training"][3,1,0,0,0,0] -= 1
        with self.assertRaisesRegex(ValueError,"event mass"):
            verify.inventory(a)

    def test_fits_and_rounds(self):
        a = blank()
        doc = dict(history=screen.history(a,a))
        verify.history(doc,a)
        a["switches"][1,2] = 2
        with self.assertRaisesRegex(ValueError,"historical decisions"):
            verify.history(doc,a)
        a["training"][0,0,0,0,0,0] -= 1
        a["training"][0,0,0,0,0,1] += 1
        with self.assertRaisesRegex(ValueError,"Subset event table"):
            verify.refits(a,2)

    def test_window_reference_is_current_candidate(self):
        a = blank()
        c,h = a["costs"],a["hashes"]
        c[:,:,1,161] -= [5.,12.,16.]
        h[:,:,1,161] = b"f"*64
        doc = screen.summarize(c,h)
        verify.bounds(doc,c,h)
        self.assertAlmostEqual(doc["windows"]["copula"][0]["seed"]["mean"],0.2)
        self.assertAlmostEqual(doc["windows"]["copula"][2]["seed"]["mean"],0.04)
