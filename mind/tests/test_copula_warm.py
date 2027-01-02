"""Synthetic tests of the isolated prior histogram intervention."""
import unittest

import numpy as np

from copula import screen,warm
from innovation.screen import sha
from judge import copula


class CopulaWarm(unittest.TestCase):
    def test_align_and_forget_preceding_rank(self):
        support = np.array([1,0, 1,0,1, 0,1,0, 1,1,1])
        y = np.array([0,1,0, 1,0,0, 0])
        for low in (False,True):
            row = warm.record(support,y,3,low)
            other = warm.record(support[2:],y,3,low,reverse=True)
            for k in row:
                np.testing.assert_array_equal(row[k],other[k])
            np.testing.assert_array_equal(row["group"],[0,0,0,1,1,1,2])
            np.testing.assert_array_equal(row["prior"][0],np.full(8,32))
            ranks = copula._rank(np.array([5,2,7,2]),3,True)
            np.testing.assert_array_equal(row["prior"][1],ranks[-1])
            # Three old groups plus the prior weight of four, then one new group.
            np.testing.assert_array_equal(row["masses"][:,0].sum(axis=0),np.full(8,7))
            np.testing.assert_array_equal(row["masses"][:,3].sum(axis=0),np.full(8,8))
            cold = warm.record(None,y,3,low)
            short = warm.record(support[:2],y,3,low)
            for k in cold:
                np.testing.assert_array_equal(cold[k],short[k])

    def test_same_cold_paths_for_every_seed_and_warm_suffix(self):
        rng = np.random.default_rng(10)
        # Synthetic counts with the exact 1,024-bit volume in each representation.
        training = np.zeros((9,8,32,8,8),dtype=np.uint32)
        for j in range(32):
            n = 1024//(2+j//2)-1
            training[:,:,j] = rng.multinomial(n,np.full(64,1/64),size=(9,8)).reshape(9,8,8,8)*65536
        fits = [screen.fit_subset(training,1,m) for m in (1,2,4,8,16,32,64,128,0)]
        policy = np.zeros((9,136),dtype="S64")
        policy[1,[*range(8),-1]] = [sha(t,"<u2") for t in fits]
        tables = warm.laws(dict(training=training,policy=policy),1)
        support = rng.integers(2,size=53)
        query = rng.integers(2,size=61)
        f = copula.features(query)
        fixed = copula.fixed(f)
        cold = warm.forecasts(None,query,tables)
        for i in range(16):
            expected = copula.controls(f,fits[i%8],fits[-1],i+1,cache=fixed)
            np.testing.assert_array_equal(cold[:,warm.SELECT[i]],expected[:,[0,4,5,2]])
        actual = warm.forecasts(support,query,tables,check_order=True)
        self.assertTrue((actual!=cold).any())
        self.assertTrue((actual[:2]==actual[:2,:1]).all())
        for cut in (0,16,24,60):
            alt = query.copy()
            alt[cut:] ^= 1
            np.testing.assert_array_equal(actual[:cut+1],warm.forecasts(support,alt,tables)[:cut+1])

    def test_initial_law_uniform_with_nonuniform_histogram(self):
        tables = copula.normalize(np.tile(np.eye(8,dtype=np.uint32)*65536,(32,1,1)))
        bank = np.stack((tables,np.full_like(tables,2048)))
        codes = warm.forecasts(np.zeros(34,dtype=int),np.ones(32,dtype=int),bank)
        self.assertLess(codes[0,0],32768)
        self.assertEqual(codes[0,0],codes[0,1])
        self.assertTrue(np.any(codes[2:,0]!=codes[2:,1]))

    def test_aggregate_signs_and_omission_failure(self):
        costs = np.zeros((9,16,2,4,3))
        costs[:,:,0] = np.array([8,7,9,8])[:,None]*[25,100,200]
        costs[:,:,1] = np.array([7,5,8,6])[:,None]*[25,100,200]
        s = warm.summarize(costs)
        self.assertTrue(s["supported"])
        self.assertEqual(s["mean"],[1.,2.,3.,1.])
        costs[:,:,1,3] = costs[:,:,1,1]
        costs[3,:,1,3] += 1
        s = warm.summarize(costs)
        self.assertGreater(s["mean"][-1],0)
        self.assertFalse(s["supported"])
        self.assertFalse(s["criteria"]["Warm vs Local"])
        text = warm.render(dict(summary=s,cpu_s=2,elapsed_s=2,reused=[]),dict(costs=costs))
        self.assertIn("Warm vs Local failed without Weather",text)
        self.assertIn("Bytes 26–100",text)
        self.assertIn("Bytes 101–200",text)
        costs[:,:,1,1] += [25,100,200]
        self.assertFalse(warm.summarize(costs)["criteria"]["Interaction"])

    def test_digest_and_cold_validation(self):
        x = np.broadcast_to([200.,800.,1600.],(9,16,2,4,3)).copy()
        h = np.full(x.shape[:-1],b"a"*64,dtype="S64")
        a = dict(costs=np.broadcast_to([200.,800.,1600.],(16,9,2,157,3)).copy(),
                 hashes=np.full((16,9,2,157),b"a"*64,dtype="S64"))
        warm.validate(a,x,h)
        h[2,7,1,1] = b"b"*64
        with self.assertRaisesRegex(ValueError,"Seed dependence"):
            warm.validate(a,x,h)
        h[2,7,1,1] = b"a"*64
        x[4,3,1,2,1] += 1
        with self.assertRaisesRegex(ValueError,"Duplicate price"):
            warm.validate(a,x,h)
        x[4,3,1,2,1] -= 1
        a["costs"][3,4,1,152,0] += 1
        with self.assertRaisesRegex(ValueError,"Cold costs"):
            warm.validate(a,x,h)


if __name__=="__main__":
    unittest.main()
