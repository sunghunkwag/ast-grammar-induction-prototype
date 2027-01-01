import unittest

import numpy as np

from interleave import mix
from merging import screen as s


class StateMerge(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(616109)
        cls.y = rng.integers(2,size=531)
        bins = rng.integers(3,size=(9,8,32,4),dtype=np.int8)
        prices = rng.integers(1,2**61,size=(9,8,32,5),dtype=np.uint64)
        counts = rng.random((9,8,32,4,4))
        graph = rng.integers(1,2**61,size=(9,8,48,5)).astype(object)
        carry = rng.integers(1,2**61,size=(9,8,256),dtype=np.uint64)
        previous = ((bins,prices),None,(counts,carry,graph))
        stage = s.controls.previous.fit(previous,2,4)[0][0]
        masks = np.zeros((9,8,3),dtype=np.uint16)
        masks[2,3,0] = stage @ (1<<np.arange(12))
        cls.training = rng.integers(1,2**63,size=(9,8,256),dtype=np.uint64)
        cls.training[:,:,153] = 5
        cls.data = (dict(training=cls.training),None,(previous,masks))
        cls.rules = s.fit(cls.data,2,4)
        cls.row = s.record(cls.y)
        cls.q,cls.fields = s.forecasts(cls.row,cls.rules)

    def test_history_exclusion_and_cumulative_donors(self):
        t = self.training.copy()
        base = s.masks(t,2,4)
        t[2,:,153] = 100
        t[2,:,12] = 3
        updated = s.masks(t,2,4)
        self.assertEqual(updated[2],12)
        np.testing.assert_array_equal(updated[[0,1,3,4]],base[[0,1,3,4]])
        np.testing.assert_array_equal(s.growth(t,2),[153]*4)
        t[:,4:,153] = 100
        t[:,4:,34] = 1
        t[:,:4,34] = 9
        np.testing.assert_array_equal(s.growth(t,2),[153,153,34,34])
        self.assertEqual(s.masks(t,2,12)[0],base[0])

    def test_exact_price_and_first_tie(self):
        rows = np.full((64,256),2**63+400,dtype=np.uint64)
        rows[:,10:12] -= 9
        self.assertEqual(s.best(rows),10)
        rows[63,11] -= 1
        self.assertEqual(s.best(rows),11)
        with self.assertRaises(ValueError):
            s.best(rows.astype(float))

    def test_causal_probe(self):
        y = self.y.copy()
        y[512:] ^= 1
        other = s.record(y)
        q,_ = s.forecasts(other,self.rules)
        np.testing.assert_array_equal(other["table"][:513],self.row["table"][:513])
        np.testing.assert_array_equal(self.q[:513,:69],q[:513,:69])
        self.assertTrue(np.any(self.q[513:,:69]!=q[513:,:69]))

    def test_indices_and_ablations(self):
        self.assertEqual(self.q.shape,(len(self.y),70))
        self.assertEqual(len(set(s.LABELS)),77)
        np.testing.assert_array_equal(self.q[:,57],self.q[:,4])
        masks = self.fields["masks"]
        for i in range(8):
            for j,flag in ((3,1),(4,2)):
                self.assertEqual((int(masks[j])>>i)&1,(153>>(i&~flag))&1)
        for idx,mask in zip((66,67,68,69,70,71,72,74,75,76),
                            [0,255,170,204,*masks,self.row["winner"]],strict=True):
            np.testing.assert_array_equal(self.q[:,idx-7],self.row["table"][:,mask])
        expected,count = s.merging.random(self.y,self.row["row"],153)
        self.assertEqual(self.fields["changed"],count)
        np.testing.assert_array_equal(self.q[:,73-7],mix.mixture(self.y,expected))

    def test_exact_paths(self):
        e = self.row["evidence"]
        self.assertEqual(self.row["winner"],int(e["grid"].argmin()))
        test = s.record(self.y,training=True)
        np.testing.assert_array_equal(test["training"],e["grid"])
        self.assertEqual(test["unique"],len(set(e["tags"])))
        b = self.row["row"]
        columns = []
        for i in (0,13,97,177,255):
            flags = (i>>b["cells"].astype(np.int64))&1
            base = np.where(flags,b["codes"][:,:,4],b["codes"][:,:,3])
            columns.append(mix.mixture(self.y,base))
        np.testing.assert_array_equal(np.column_stack(columns),self.row["table"][:,[0,13,97,177,255]])

    def test_history_shapes(self):
        trace = np.broadcast_to(self.row["evidence"]["trace"],(9,2,256,3))
        extra = dict(grown_masks=np.full((9,4),153,dtype=np.uint8),trace=trace,
                     changes=np.zeros((9,3),dtype=np.int64))
        curves = s.history(extra,dict(costs=np.zeros((16,9,2,77,3))))
        self.assertEqual(len(curves["means"]),9)
        self.assertEqual(curves["adjacent"],[0.]*3)
        self.assertEqual(curves["rule_changes"],[0]*3)
