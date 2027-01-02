from math import log2
import unittest

import numpy as np

from novelty import pool


class EnsembleTest(unittest.TestCase):
    def test_all_partitions(self):
        parts,ids,grid = pool.layout()
        self.assertEqual(len(parts),763)
        self.assertEqual(ids.shape,(2520,4))
        self.assertEqual(parts[ids[0,-1]],(3,12,48,192))
        self.assertEqual(len(set(grid)),28)
        self.assertEqual(len(set(map(tuple,ids))),2520)
        self.assertEqual(set(np.bincount(ids[:,-1])[658:]),{24})
        for row in parts:
            self.assertEqual(sum(row).bit_count(),2*len(row))

    def test_ideal_and_rounded(self):
        x = np.array([[2500.,1.],[2501.,2.]])
        np.testing.assert_allclose(pool.ideal(x),x[0]+log2(4/3))
        y = np.random.default_rng(742).integers(2,size=48)
        laws = np.full((28,16,32,4),128,np.uint8)
        m = pool.novelty.members(pool.novelty.features(y),laws[:1])[:,0]
        code = pool.mixture(y,m)
        expected = pool.home.price(y,np.tile(code[:,None],(1,28)))
        result = pool.price(y,laws,expected,[pool.sha(code,"<u2").encode()]*28)
        self.assertTrue(np.all(result["prices"]==expected[0]))

    def test_integers_and_omissions(self):
        x = np.broadcast_to([100.,300.,500.],(9,136,3)).copy()
        tags = np.full((9,136),b"f"*64,"S64")
        a = dict(trace=x,tags=tags,policy=tags,costs=np.broadcast_to(x[0,0],(16,9,2,167,3)))
        prices = np.broadcast_to(x[0,0],(9,763,3)).copy()
        result = pool.analyze(a,prices)
        self.assertFalse(result["robust"])
        self.assertEqual(result["rounding"],0)
        prices[0,658:] += [1,2,4]
        r = pool.analyze(a,prices)
        self.assertFalse(r["robust"])
        self.assertEqual(r["rows"][0]["full"]["wins"],2520)
        self.assertFalse(r["rows"][0]["omissions"][0]["yes"])
        prices[1,658:] += [1,2,4]
        self.assertTrue(pool.analyze(a,prices)["robust"])
        prices[1,0,2] += 1
        with self.assertRaisesRegex(ValueError,"starting"):
            pool.analyze(a,prices)
