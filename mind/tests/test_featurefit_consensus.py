"""Public synthetic tests of the supplementary forecast mixtures."""
import unittest

import numpy as np

from featurefit import consensus as c


def fixture():
    start = 1024*(2*np.random.default_rng(1729).integers(0,2,size=(12,12))-1)
    training = np.full((9,8,2,12,12),start,dtype=np.int16)
    x = dict(vote_hashes=np.full((9,8,3,11),b"a"*64,dtype="S64"),
             vote_costs=np.full((9,8,3,11,3),[200.,800.,1600.]),
             vote_alignment=np.zeros((9,8,3,2),dtype=np.int64),
             vote_errors=np.zeros((9,8,3),dtype=np.int64))
    a = dict(training=training,hashes=np.full((16,9,2,255),b"a"*64,dtype="S64"),
             costs=np.full((16,9,2,255,3),[200.,800.,1600.]))
    return x,a


class Consensus(unittest.TestCase):
    def test_groups_and_unrounded_alignment(self):
        _,a = fixture()
        training = a["training"]
        training[...,0,0] += np.arange(144,dtype=np.int16).reshape(9,8,2)
        g = c._groups(training,5)
        for j in range(8):
            for i in range(2):
                np.testing.assert_array_equal(g[8*i+j],np.delete(training[:,j,i],5,axis=0))
        np.testing.assert_array_equal(g[-1],training[5,:,0])
        _,a = fixture()
        g = c._groups(a["training"],0)
        g[1,:,0,0] += 1
        g[2,:4,0,0] -= 1
        g[2,4:,0,0] += 1
        g[3,1,0,0] += 1
        np.testing.assert_array_equal(c._alignment(g)[:4],[[0,0],[64,64],[0,64],[1,8]])

    def test_exact_posterior_and_equal_tie(self):
        y = np.array([1,0,1,0])
        q = np.full((4,9),32768,dtype=np.int64)
        q[0,1:5] += 1
        q[1:,1:5] = 49152
        q[1:,5:] = 16384
        paths,error = c._vote(y,q)
        self.assertEqual(paths[0,1],32769)
        self.assertEqual(error,0)
        np.testing.assert_array_equal(paths[:,3:],q[:,1:])
        changed = y.copy()
        changed[1:] = 1-y[1:]
        alt,_ = c._vote(changed,q)
        np.testing.assert_array_equal(alt[:2],paths[:2])
        self.assertLess(paths[2,2],alt[2,2])
        early = paths[:,2].copy()
        early[0] -= 1
        self.assertEqual(c._posterior(y,q[:,1:],early),1)
        early[0] -= 1
        with self.assertRaisesRegex(ValueError,"one code unit"):
            c._posterior(y,q[:,1:],early)

    def test_whole_individual_and_last_window(self):
        x,_ = fixture()
        x["vote_costs"][0,0,0,3] = [101.,300.,1599.]
        x["vote_costs"][0,0,0,4] = [202.,720.,1520.]
        values = c._prices(x)
        np.testing.assert_array_equal(values[0,0,0,3],[202/25,518/75,8.,7.6])

    def test_exclusions_and_overclaim(self):
        v = np.zeros((9,8,3,4))
        v[1] = 8
        self.assertTrue((c._drop(v)[1]==0).all())
        self.assertTrue((c._drop(v)[4]==1).all())
        rates = np.ones((9,8,3,4,4))
        rates[:,:,0,2] -= .1
        rates[:,:,1,2] -= .1
        out = []
        c._comparisons(out,rates,2)
        self.assertIn("Within-foreign benefit only","\n".join(out))

    def test_primary_rollback_and_local_aliases(self):
        x,a = fixture()
        self.assertIn("undefined",c.render(x,a))
        a["costs"][15,1,1,248,1] += 1
        with self.assertRaisesRegex(ValueError,"parameter costs"):
            c.validate(x,a)
        x,a = fixture()
        x["vote_hashes"][3,4,2,3] = b"b"*64
        with self.assertRaisesRegex(ValueError,"varies by panel"):
            c.validate(x,a)
        x,a = fixture()
        x["vote_costs"][0,7,1,2,1] += .125
        with self.assertRaisesRegex(ValueError,"price alias"):
            c.validate(x,a)

    def test_free_fallback_and_tariff(self):
        x,a = fixture()
        x["vote_costs"][0,0,0,1:3,2] = [1540.,1510.]
        x["vote_costs"][0,1,0,1:3,2] = 1605.
        a["costs"][0,0,1,246,2] = 1530.
        out = []
        c._headroom(out,x,a)
        total = next(line for line in out if line.startswith("| None "))
        self.assertIn("| 110.000000 |",total)
        self.assertIn(f"| {144*(1600+5504+51200/65536):.6f} |",total)
        self.assertTrue(total.endswith("| 2 |"))
        self.assertTrue(next(line for line in out if line.startswith("| Speech ")).endswith("| 0 |"))
