from fractions import Fraction
import unittest

import numpy as np

from duration import partition as p


class PartitionTest(unittest.TestCase):
    def test_end_to_end(self):
        data = np.random.default_rng(7061).bytes(200)
        y = np.unpackbits(np.frombuffer(data,dtype=np.uint8)).astype(np.int64)
        b = p.duration.bank(y)
        q = b["table"]
        expected = dict(stats=b["stats"],tails=b["tails"],grid=p.fees(y,q),trace=p.home.price(y,q),
                        tags=np.array([p.sha(t,"<u2") for t in q.T],dtype="S64"))
        row = p.replay(data,expected)
        x = p.home.stack([row]*9)
        p.validate(x)
        x["totals"][1,3,2] += np.uint64(1500*p._UNIT)
        with self.assertRaises(ValueError):
            p.validate(x)
        expected["trace"][1,2] += 1.
        with self.assertRaises(ValueError):
            p.verify_grid(y,b,expected)

    def test_fallback_and_omission(self):
        q = np.full((16,9,2,91,3),1000.)
        q[:,:,:,84:] = 1.
        q[:,3,:,83] = 500.
        x = dict(totals=np.full((9,32,3),1200*p._UNIT,dtype=np.uint64),
                 costs=np.tile(np.array([999,1002,900,904],dtype=np.uint64)*p._UNIT,(9,1)),
                 rounding=np.ones(9,dtype=np.int64))
        r,omissions = p.ratios(dict(costs=q),x)
        factor = 100/(Fraction(1000)+Fraction(p.CHARGE))
        self.assertEqual(omissions[3],[factor*s for s in
            (0,1,0,2+p.MARGIN,100,96,101+p.MARGIN)])
        self.assertEqual(r,[x*8/9 for x in omissions[3]])

    def test_exact_posterior_guard(self):
        q = np.full((40,32),32768)
        y = np.zeros(40,dtype=int)
        p.posterior_check(y,q,q[:,0]+1)
        with self.assertRaises(ValueError):
            p.posterior_check(y,q,q[:,0]+2)
        self.assertEqual(p.ceiling(np.ones((12,3),dtype=int)),12)
