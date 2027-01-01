from fractions import Fraction
from itertools import product
import unittest

import numpy as np

from regimes import bound as b,screen
from regimes.bound_report import render


class ReadBoundTest(unittest.TestCase):
    def test_whole_groups_ties_and_partial(self):
        y = np.ones(7,dtype=np.int64)
        q = np.array([[32768]*4]*3+[[50,50000,10,50000],[50000,50,50000,50],
                                    [30000,50000,50,50000],[20,30000,33333,100]])
        winners,path,price,totals = b.choices(y,q,3)
        def trial(schedule):
            seq = [q[t,schedule[t//3]] for t in range(len(y))]
            return sum(int(b._PRICES[v]) for v in seq),schedule,seq
        expected = min(trial(x) for x in product(range(4),repeat=3))
        self.assertEqual(int(price),expected[0])
        self.assertEqual(winners.tolist(),[0,1,2])
        self.assertEqual(tuple(winners),expected[1])
        self.assertEqual(path.tolist(),expected[2])
        self.assertGreater(int(price),sum(int(b._PRICES[v]) for v in q.max(axis=1)))
        self.assertEqual(totals.tolist(),[trial([i]*3)[0] for i in range(4)])
        np.testing.assert_array_equal(b.choices(1-y,65536-q,3)[0],winners)

    def test_replay_and_reject(self):
        data = np.random.default_rng(61092).bytes(200)
        y = np.unpackbits(np.frombuffer(data,dtype=np.uint8)).astype(np.int64)
        bank = b.regimes.bank(y)
        q,grid,tags = screen.paths(y,bank)
        expected = dict(stats=bank["stats"],grid=grid,tags=tags,trace=b.home.price(y,q))
        row = b.replay(data,expected)
        x = b.home.stack([row]*9)
        stats = np.stack([bank["stats"]]*9)
        b.validate(x,stats)
        result = render(dict(cpu_s=1.,elapsed_s=1.,reused=[]),
                        dict(costs=np.full((16,9,2,104,3),1450.)),x)
        for block in result.split("\n\n"):
            if block.startswith("|"):
                self.assertEqual(len(set(row.count("|") for row in block.splitlines())),1)
        self.assertTrue(np.any(row["counts"][:,1:]>0))
        self.assertTrue(np.all(row["totals"][:,4]>=row["totals"][:,5]))
        x["counts"][1,3,0] += 1
        with self.assertRaises(ValueError):
            b.validate(x,stats)
        x["counts"][1,3,0] -= 1
        x["totals"][1,3,5] = x["totals"][1,3,4]+np.uint64(1)
        with self.assertRaises(ValueError):
            b.validate(x,stats)
        expected["trace"][128,2] += 1.
        with self.assertRaises(ValueError):
            b.reconstruct(y,bank,expected)

    def test_full_menu_and_weather_omission(self):
        q = np.full((16,9,2,104,3),1000.)
        q[:,:,:,96:] = 1.
        q[:,3,:,95] = 500.
        x = dict(totals=np.full((9,32,6),1200*b._UNIT,dtype=np.uint64),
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
