import unittest

import numpy as np

from graft.masks import choose, contexts, mix, online, table
from graft.score import summarize
from specialize.tree import design


class ResidentTests(unittest.TestCase):
    def test_scalar(self):
        gen=np.random.default_rng(1)
        p,w=gen.random((2,12,2,8))
        w/=w.sum(axis=2,keepdims=True)
        packets=np.zeros((12,27),dtype=int)
        packets[:,7:9]=np.floor((w*p).sum(axis=2)*65536+.5)
        q=mix(p,w,packets)
        for t in range(12):
            for mask in range(256):
                pairs=[(t,(mask>>i)&1,i) for i in range(8)]
                prob=sum(p[k]*w[k] for k in pairs)/sum(w[k] for k in pairs)
                self.assertEqual(q[t,mask],int(65536*prob+.5))
        packets[4,7]+=2
        with self.assertRaises(ValueError):
            mix(p,w,packets)

    def test_past_only(self):
        gen=np.random.default_rng(1)
        packets=gen.integers(1,65536,(600,27))
        y=gen.integers(2,size=600)
        other=y.copy()
        other[300:]^=1
        for name,v in contexts(packets,y,3).items():
            np.testing.assert_array_equal(v,design(packets,y,3,name)["nodes"][:,-1]-127)
            np.testing.assert_array_equal(v[:301],contexts(packets,other,3)[name][:301])

    def test_block_timing(self):
        gen=np.random.default_rng(7)
        key=gen.integers(128,size=800)
        loss=gen.random((800,256))
        prior=gen.random((128,256))
        v=online(key,loss,prior)
        for i in range(0,len(key),200):
            exact=prior+table(key[:i],loss[:i])
            np.testing.assert_array_equal(v[i:i+200],exact.argmin(axis=1)[key[i:i+200]])
            flipped=loss.copy()
            flipped[i:]=1-flipped[i:]
            np.testing.assert_array_equal(v[:i+200],online(key,flipped,prior)[:i+200])

    def test_empty_and_bank(self):
        t=np.zeros((128,256))
        t[1,0]=1
        t[2,:255]=1
        np.testing.assert_array_equal(choose(t)[:3],[0,1,255])
        np.testing.assert_array_equal(choose(t,True)[:3],[0,255,255])

    def test_missing_seed(self):
        with self.assertRaises(ValueError):
            summarize([])
