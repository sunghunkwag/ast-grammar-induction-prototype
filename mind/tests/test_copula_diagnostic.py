from fractions import Fraction
import unittest

import numpy as np

from copula import diagnostic as diag
from interleave.mix import mixture
from judge import copula,home


class IdealBounds(unittest.TestCase):
    def test_actual_paths(self):
        rng = np.random.default_rng(100)
        data = rng.bytes(11)
        y = np.unpackbits(np.frombuffer(data,dtype=np.uint8)).astype(np.int64)
        laws = copula.normalize(rng.integers(0,100000,size=(9,32,8,8)))
        members = copula.members(copula.features(y),laws)
        q = np.column_stack([mixture(y,np.ascontiguousarray(row)) for row in members.transpose(1,0,2)])
        ref = dict(tables=laws,tags=np.array([diag.sha(col,"<u2") for col in q.T],dtype="S64"),
                   member_tags=np.array([[diag.sha(c,"<u2") for c in row.T]
                                         for row in members.transpose(1,0,2)],dtype="S64"),
                   trace=home.price(y,q))
        result = diag.replay(data,ref)
        self.assertEqual(result["floor"].shape,(32,3))
        ref["member_tags"][0,0] = b"f"*64
        with self.assertRaises(ValueError):
            diag.replay(data,ref)

    def test_single_omissions_and_charge(self):
        a = dict(costs=np.full((16,9,2,157,3),1000.))
        a["costs"][:,8,1,150,2] = 40.
        x = dict(floor=np.full((9,32,3),900*diag.MICRO,dtype=np.int64))
        total,omitted,by_home = diag.ratios(a,x)
        self.assertEqual(total[0],100*800/(9*(1000+Fraction(diag.CHARGE))))
        self.assertEqual(omitted[8][0],100*100/(1000+Fraction(diag.CHARGE)))
        self.assertEqual(by_home[8][0],0)
