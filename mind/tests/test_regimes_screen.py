import unittest

import numpy as np

from interleave import mix
from regimes import screen as s


class RegimeReads(unittest.TestCase):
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
        stage = s.controls.prior.controls.prior.controls.previous.fit(previous,2,4)[0][0]
        masks = np.zeros((9,8,3),dtype=np.uint16)
        masks[2,3,0] = stage @ (1<<np.arange(12))
        cls.training = rng.integers(1,2**63,size=(9,8,256),dtype=np.uint64)
        cls.training[:,:,153] = 5
        prior = dict(training=cls.training),None,(previous,masks)
        prior = dict(training=cls.training),None,prior
        cls.data = dict(training=cls.training),None,prior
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
        np.testing.assert_array_equal(updated[[0,1]],base[[0,1]])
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
        y[256:] ^= 1
        other = s.record(y)
        q,_ = s.forecasts(other,self.rules)
        np.testing.assert_array_equal(other["table"][:257],self.row["table"][:257])
        np.testing.assert_array_equal(self.q[:257,:96],q[:257,:96])
        self.assertTrue(np.any(self.q[257:,:96]!=q[257:,:96]))

    def test_indices_and_ablations(self):
        self.assertEqual(self.q.shape,(len(self.y),97))
        self.assertEqual(len(set(s.LABELS)),104)
        masks = self.fields["masks"]
        self.assertEqual(masks.dtype,np.uint8)
        self.assertEqual(int(masks[1]).bit_count(),int(masks[0]).bit_count())
        for idx,mask in zip((90,91,96,97,98,100,101,102,103),[0,255,*masks,self.row["winner"]],strict=True):
            np.testing.assert_array_equal(self.q[:,idx-7],self.row["table"][:,mask])
        np.testing.assert_array_equal(self.q[:,95-7],mix.mixture(self.y,self.row["table"]))
        for j,flag in enumerate((4,2,1),3):
            for i in range(8):
                self.assertEqual((int(masks[j])>>i)&1,(int(masks[0])>>(i&~flag))&1)
        b = self.row["row"]
        actual = s.member(b,153,True)
        expected = np.empty_like(actual)
        for t,j in np.ndindex(actual.shape):
            a,c = map(int,b["cells"][t,j])
            if c<8:
                a,c = c,a
            expected[t,j] = b["codes"][t,j,((153>>a)&1)+2*((153>>c)&1)]
        np.testing.assert_array_equal(actual,expected)
        np.testing.assert_array_equal(mix.mixture(self.y,expected),self.q[:,99-7])
        self.assertTrue(np.any(actual!=s.member(b,153)))

    def test_indices_and_statistics(self):
        row = self.row["row"]
        stat = row["stats"].sum(axis=0)
        counts = self.row["evidence"]["access"]
        self.assertEqual(stat[0],sum(len(self.y)//s-1 for s in range(2,34)))
        self.assertEqual(stat[0],counts.sum())
        self.assertEqual(stat[6],counts[:8].sum())
        self.assertEqual(stat[7],counts[:8,:8].sum())

    def test_exact_paths(self):
        e = self.row["evidence"]
        self.assertEqual(self.row["winner"],int(e["grid"].argmin()))
        test = s.record(self.y,training=True)
        np.testing.assert_array_equal(test["training"],e["grid"])
        self.assertEqual(test["unique"],len(set(e["tags"])))
        b = self.row["row"]
        columns = []
        for i in (0,13,97,177,255):
            columns.append(mix.mixture(self.y,s.member(b,i)))
        np.testing.assert_array_equal(np.column_stack(columns),self.row["table"][:,[0,13,97,177,255]])

    def test_history_shapes(self):
        trace = np.broadcast_to(self.row["evidence"]["trace"],(9,2,256,3))
        extra = dict(grown_masks=np.full((9,4),153,dtype=np.uint8),trace=trace,
                     changes=np.zeros((9,3),dtype=np.int64))
        curves = s.history(extra,dict(costs=np.zeros((16,9,2,104,3))))
        self.assertEqual(len(curves["means"]),8)
        self.assertEqual(curves["adjacent"],[0.]*3)
        self.assertEqual(curves["rule_changes"],[0]*3)
