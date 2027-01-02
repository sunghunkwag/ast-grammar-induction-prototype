import unittest

import numpy as np

from judge import spectrum
from spectrum import shrinkage as s


class Shrinkage(unittest.TestCase):
    def test_tied_exposure(self):
        rng = np.random.default_rng(41247)
        data = np.zeros((9,8,16,162,2),dtype=np.uint32)
        for k,w in enumerate(range(2,18)):
            for j,n in enumerate((1024//w,4096*(1024//w))):
                data[:,:,k,:,j] = rng.multinomial(n,[1/162]*162,size=(9,8))
        policy = np.array([[s.screen.sha(law,"<u2") for law in s.screen.all_fits(data,1)[:136]]]*9,dtype="S64")
        tables = s.policies(dict(training=data,policy=policy),1)
        sample = np.delete(data,1,axis=0).sum(axis=0,dtype=np.int64)
        for i,k in enumerate((1,3)):
            self.assertTrue(np.array_equal(tables[:,k],spectrum.normalize(sample,1+2*i,"long")))
        for n,j in ((3,3),(9,4)):
            for cell in range(0,162,n):
                h,e = sample[:,:,cell:cell+n].sum(axis=2).transpose(2,0,1)
                expected = np.clip(((h+6)*4096*2048+(e+24576)//2)//(e+24576),128,32768)
                self.assertTrue(np.all(tables[:,j,:,cell:cell+n]==expected[...,None]))
        data[1] = data[3]
        # The audit checks Local, which is expected to change. Nothing from this
        # destination may affect the two tied or three original foreign paths.
        policy[1,-1] = s.screen.sha(s.screen.fit_subset(data,1,0),"<u2")
        np.testing.assert_array_equal(tables,s.policies(dict(training=data,policy=policy),1))

    def test_chain_and_omission(self):
        rng = np.random.default_rng(98253)
        p = np.stack([np.broadcast_to([100.,510.,v],(9,8,3)) for v in (930,900,920,902,910)],axis=2).copy()
        tags = np.array([s.screen.sha(rng.integers(1,65536,32),"<u2") for _ in range(360)],
                        dtype='S64').reshape(9,8,5)
        a = dict(costs=np.zeros((16,9,2,191,3)),hashes=np.empty((16,9,2,191),dtype='S64'))
        for j,k in enumerate(s.OBSERVED):
            a["costs"][:8,:,1,k] = p[:,:,j].transpose(1,0,2)
            a["hashes"][:8,:,1,k] = tags[:,:,j].T
        x = dict(prices=p,tags=tags)
        v = s.contrasts(a,x)
        self.assertTrue(s.verdict(v))
        np.testing.assert_allclose(v[0,0,:,2,:],[[-.02,-.28,-.3],[.1,.1,.2]])
        self.assertIn("passed",s.render(dict(cpu_s=1.,elapsed_s=1.),v))
        v[1:,:,:,2,1] = 0
        self.assertFalse(s.verdict(v))
        tags[1,1,4] = tags[1,1,1]
        with self.assertRaisesRegex(ValueError,"Repeated"):
            s.contrasts(a,x)
