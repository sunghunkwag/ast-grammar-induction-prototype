import unittest

import numpy as np

from interleave import mix
from branching_memory import screen as s


class AssignmentPaths(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(616109)
        cls.y = rng.integers(2,size=303)
        bins = rng.integers(3,size=(9,8,32,4),dtype=np.int8)
        prices = rng.integers(1,2**61,size=(9,8,32,5),dtype=np.uint64)
        counts = rng.random((9,8,32,4,4))
        graph = rng.integers(1,2**61,size=(9,8,48,5)).astype(object)
        carry = rng.integers(1,2**61,size=(9,8,256),dtype=np.uint64)
        previous = ((bins,prices),None,(counts,carry,graph))
        stage = s.controls.prior.controls.prior.controls.prior.controls.prior.controls.previous.fit(previous,2,4)[0][0]
        masks = np.zeros((9,8,3),dtype=np.uint16)
        masks[2,3,0] = stage @ (1<<np.arange(12))
        cls.training = rng.integers(1,2**63,size=(9,8,256),dtype=np.uint64)
        cls.training[:,:,13] = 5
        prior = dict(training=cls.training),None,(previous,masks)
        prior = dict(training=cls.training),None,prior
        prior = dict(training=cls.training),None,prior
        prior = dict(training=cls.training),None,prior
        cls.training = cls.training[:,:,:16].copy()
        cls.data = dict(training=cls.training),None,prior
        cls.rules = s.fit(cls.data,2,4)
        cls.row = s.record(cls.y)
        cls.q,cls.fields = s.forecasts(cls.row,cls.rules)

    def test_history_exclusion_and_cumulative_donors(self):
        t = self.training.copy()
        base = s.masks(t,2,4)
        t[2,:,13] = 100
        t[2,:,12] = 3
        updated = s.masks(t,2,4)
        self.assertEqual(updated[2],12)
        np.testing.assert_array_equal(updated[[0,1]],base[[0,1]])
        np.testing.assert_array_equal(s.growth(t,2),[13]*4)
        t[:,4:,13] = 100
        t[:,4:,7] = 1
        t[:,:4,7] = 9
        np.testing.assert_array_equal(s.growth(t,2),[13,13,7,7])
        self.assertEqual(s.masks(t,2,12)[0],base[0])

    def test_exact_price_and_first_tie(self):
        rows = np.full((64,16),2**63+400,dtype=np.uint64)
        rows[:,10:12] -= 9
        self.assertEqual(s.best(rows),10)
        rows[63,11] -= 1
        self.assertEqual(s.best(rows),11)
        with self.assertRaises(ValueError):
            s.best(rows.astype(float))

    def test_causal_probe(self):
        y = self.y.copy()
        y[256:] ^= 1
        other = s.record(y)
        q,_ = s.forecasts(other,self.rules)
        np.testing.assert_array_equal(other["table"][:257],self.row["table"][:257])
        np.testing.assert_array_equal(self.q[:257,:118],q[:257,:118])
        self.assertTrue(np.any(self.q[257:,:118]!=q[257:,:118]))

    def test_indices_and_ablations(self):
        self.assertEqual(self.q.shape,(len(self.y),119))
        self.assertEqual(len(set(s.LABELS)),126)
        masks = self.fields["masks"]
        self.assertEqual(masks.dtype,np.uint8)
        self.assertEqual(int(masks[1]).bit_count(),int(masks[0]).bit_count())
        for idx,mask in zip((114,115,116,*range(118,126)),[0,15,12,*masks,self.row["winner"]],strict=True):
            np.testing.assert_array_equal(self.q[:,idx-7],self.row["table"][:,mask])
        np.testing.assert_array_equal(self.q[:,117-7],mix.mixture(self.y,self.row["table"]))
        for i in range(4):
            for j,flag in enumerate((2,1),3):
                self.assertEqual((int(masks[j])>>i)&1,(int(masks[0])>>(i&~flag))&1)
                self.assertEqual((int(masks[j+2])>>i)&1,(int(masks[0])>>(i^flag))&1)
        np.testing.assert_array_equal(self.q[:,114-7],self.q[:,91-7])

    def test_exact_paths(self):
        e = self.row["evidence"]
        self.assertEqual(self.row["winner"],int(e["grid"].argmin()))
        test = s.record(self.y,training=True)
        np.testing.assert_array_equal(test["training"],e["grid"])
        self.assertEqual(test["unique"],len(set(e["tags"])))
        np.testing.assert_array_equal(e["cells"].sum(axis=2),e["stats"][:,:,0])

    def test_training_receipt(self):
        from tempfile import TemporaryDirectory
        import json
        with TemporaryDirectory() as directory:
            path = s.Path(directory)/"row.npz"
            x = np.arange(72)
            info = dict(key=["a",2],cpu_s=1,sha256=s.arrays_digest([x]))
            np.savez(path,training=x,info=json.dumps(info))
            np.testing.assert_array_equal(s.train_receipt(path,["a",2])["training"],x)
            with self.assertRaises(ValueError):
                s.train_receipt(path,["a",3])
            np.savez(path,training=x+1,info=json.dumps(info))
            with self.assertRaises(ValueError):
                s.train_receipt(path,["a",2])

    def test_history_shapes(self):
        trace = np.broadcast_to(self.row["evidence"]["trace"],(9,2,16,3))
        extra = dict(grown_masks=np.full((9,4),13,dtype=np.uint8),trace=trace,
                     changes=np.zeros((9,3),dtype=np.int64))
        curves = s.history(extra,dict(costs=np.zeros((16,9,2,126,3))))
        self.assertEqual(len(curves["means"]),8)
        self.assertEqual(curves["adjacent"],[0.]*3)
        self.assertEqual(curves["rule_changes"],[0]*3)
