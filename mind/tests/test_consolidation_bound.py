from fractions import Fraction
from itertools import product
import unittest

import numpy as np

from consolidation import bound as b,screen
from consolidation.bound_report import render


class ConsolidationBoundTest(unittest.TestCase):
    def test_whole_groups_ties_and_partial(self):
        y = np.ones(7,dtype=np.int64)
        q = np.array([[32768]*4]*3+[[50,50000,10,50000],[50000,50,50000,50],
                                    [30000,50000,50,50000],[20,30000,33333,100]])
        q = np.tile(q,(1,64))
        winners,path,price,totals,minimum = b.choices(y,q,3)
        def trial(schedule):
            seq = [q[t,schedule[t//3]] for t in range(len(y))]
            return sum(int(b._PRICES[v]) for v in seq),schedule,seq
        expected = min(trial(x) for x in product(range(4),repeat=3))
        self.assertEqual(int(price),expected[0])
        self.assertEqual(winners.tolist(),[0,1,2])
        self.assertEqual(tuple(winners),expected[1])
        self.assertEqual(path.tolist(),expected[2])
        self.assertGreater(int(price),sum(int(b._PRICES[v]) for v in q.max(axis=1)))
        self.assertEqual(totals.tolist(),[trial([i]*3)[0] for i in range(256)])
        np.testing.assert_array_equal(minimum,q.min(axis=1))
        np.testing.assert_array_equal(b.choices(1-y,65536-q,3)[0],winners)

    def test_replay_and_reject(self):
        data = np.random.default_rng(61092).bytes(200)
        y = np.unpackbits(np.frombuffer(data,dtype=np.uint8)).astype(np.int64)
        bank = b.consolidation.bank(y)
        q,grid,tags = screen.paths(y,bank)
        now = b.mix.mixture(y,bank["immediate"])
        masks = np.zeros((16,7),dtype=np.uint8)
        masks[:,0] = np.arange(16)%8
        masks[:,2] = 127
        ref = dict(stats=bank["stats"],grid=grid,tags=tags,trace=b.home.price(y,q),masks=masks,
                   credits=bank["credits"],now_tag=b.sha(now,"<u2").encode(),now=b.home.price(y,now[:,None])[0])
        row = b.replay(data,ref)
        x = b.home.stack([row]*9)
        a = dict(stats=np.tile(bank["stats"],(9,2,1,1)),masks=np.tile(masks[:,None,None],(1,9,2,1)),
                 costs=np.full((16,9,2,115,3),1450.))
        b.validate(x,a)
        result = render(dict(cpu_s=1.,elapsed_s=1.,reused=[]),a,x)
        for block in result.split("\n\n"):
            if block.startswith("|"):
                self.assertEqual(len(set(row.count("|") for row in block.splitlines())),1)
        self.assertTrue(np.any(row["frequencies"][:,1:]>0))
        self.assertTrue(np.all(row["totals"][:,0]>=row["totals"][:,1]))
        for key,ix in (("counts",(1,3,0)),("prices",(1,3,3,6)),("frequencies",(0,1,2))):
            saved = x[key][ix]
            x[key][ix] += 1
            with self.assertRaises(ValueError):
                b.validate(x,a)
            x[key][ix] = saved
        x["totals"][1,3,1] = x["totals"][1,3,0]+np.uint64(1)
        with self.assertRaises(ValueError):
            b.validate(x,a)
        ref["now"][0] += 1.
        with self.assertRaisesRegex(ValueError,"query now"):
            b.reconstruct(y,bank["codes"],bank["immediate"],ref)

    def test_credit_assignment_and_boundaries(self):
        y = np.random.default_rng(40198).integers(2,size=179)
        for width in (2,5,16,33):
            bnk = b.consolidation.width(y,width)
            winners,cells = b.classify(y,width)
            np.testing.assert_array_equal(winners,bnk["winners"])
            np.testing.assert_array_equal(cells,bnk["cells"])
        labels = b.classes(17,3,np.array([0,2,1,3]))
        self.assertEqual(labels.tolist(),[3]*3+[0]*3+[1]*6+[2]*3+[4]*2)
        y = np.zeros(19,dtype=np.int64)
        self.assertEqual(b.classify(y,3)[1].tolist(),[8,4,4,4,5])

    def test_locations_weight_by_exposure_and_exact_criterion(self):
        prices = np.zeros((9,32,5,21),dtype=np.uint64)
        counts = np.zeros((9,32,5),dtype=np.int64)
        counts[:,:,1] = 100
        prices[:,:,1,0:5] = b._UNIT
        x = dict(prices=prices,counts=counts)
        full,homes,drops,passed = b.locations(x)
        self.assertTrue(passed)
        self.assertEqual(full[1][1][0],Fraction(1,100))
        self.assertIsNone(full[0][1][0])
        self.assertEqual(len(drops),36)
        prices[0,0,1,5] = 1
        self.assertFalse(b.locations(x)[-1])
        prices[:2,:,1,:5] = 6*b._UNIT
        prices[2:,:,1,:5] = 0
        self.assertFalse(b.locations(x)[-1])
        counts[0,:,1] = 800
        self.assertEqual(b.locations(x)[0][1][1][0],Fraction(12*32*16*b._UNIT-1,16*b._UNIT*32*1600))

    def test_full_menu_and_weather_omission(self):
        q = np.full((16,9,2,115,3),1000.)
        q[:,:,:,107:] = 1.
        q[:,3,:,106] = 500.
        x = dict(totals=np.full((9,32,2),1200*b._UNIT,dtype=np.uint64),
                 costs=np.tile(np.array([900,903],dtype=np.uint64)*b._UNIT,(9,1)),
                 rounding=np.ones(9,dtype=np.int64))
        r,omissions = b.ratios(dict(costs=q),x)
        factor = 100/(Fraction(1000)+Fraction(b.CHARGE))
        self.assertEqual(omissions[3],[factor*v for v in (0,100,97,101+b.MARGIN)])
        self.assertEqual(r,[v*8/9 for v in omissions[3]])

    def test_exact_posterior_and_tolerance(self):
        q = np.full((30,32),32768)
        y = np.zeros(30,dtype=int)
        b.posterior_check(y,q,q[:,0]-1)
        with self.assertRaises(ValueError):
            b.posterior_check(y,q,q[:,0]-2)
        self.assertEqual(b.ceiling(np.array([[2,1,3],[2,1,3]])),2)
