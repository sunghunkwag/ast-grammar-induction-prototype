import unittest

import numpy as np

from analogy import screen,sources,verify
from judge import analogy


class Sources(unittest.TestCase):
    def test_pooled_and_source_masks(self):
        rng = np.random.default_rng(566)
        samples = np.stack([analogy.counts(rng.integers(2,size=120)) for _ in range(9)])
        data = samples.astype(np.uint64)*8
        for w in (0,4,8):
            donors = np.delete(data,w,axis=0)
            fits = sources.fit(donors)
            for i in (1,2,3,85,128,254,255):
                target = sum(d for k,d in enumerate(donors) if i&(1<<k))
                expected = verify.estimate(target,i.bit_count())
                np.testing.assert_array_equal(fits[i-1],expected)
            np.testing.assert_array_equal(fits[-1],analogy.normalize(data.sum(axis=0)-data[w],8))
        with self.assertRaisesRegex(ValueError,"inventory"):
            sources.fit(data)

    def test_alias_checks_and_criterion(self):
        training = np.zeros((9,8,16,109,2),dtype=np.uint32)
        expected = np.full((16,109),2048,dtype=np.uint16)
        def tag(shape):
            return np.full(shape,screen.sha(expected,"<u2"),dtype="S64")
        def cost(shape):
            return np.broadcast_to([200.,800.,1600.],shape+(3,)).copy()
        x = dict(price=cost((9,255,2)),tags=tag((9,255,2)),policy=tag((9,255)))
        a = dict(training=training,policy=tag((9,136)),tags=tag((9,136)),trace=cost((9,136)),
                 costs=cost((16,9,2,216)))
        sources.validate(x,a)
        x["price"][0,1,0,1] -= 2
        with self.assertRaisesRegex(ValueError,"Alias price"):
            sources.validate(x,a)
        x["price"][0,1,0,1] += 2
        x["price"][3,-1,1,2] -= 20
        with self.assertRaisesRegex(ValueError,"chronology"):
            sources.validate(x,a)
        x["price"][3,-1,1,2] += 20
        x["policy"][3,2] = b"a"*64
        with self.assertRaisesRegex(ValueError,"policy"):
            sources.validate(x,a)

    def test_support_choices_and_repeated_seeds(self):
        rng = np.random.default_rng(5123)
        x = rng.random((9,255,2,3))*10+[200,800,1600]
        c = rng.random((16,9,2,216,3))*10+[200,800,1600]
        c[:,:,:,205] = c[:1,:,:,205]
        sources.check_analysis(x,c)
        x[:,2,:,2] -= 40
        sources.check_analysis(x,c)
