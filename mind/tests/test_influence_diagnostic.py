from fractions import Fraction
import unittest

import numpy as np

from influence import diagnostic as diag
from innovation.screen import sha
from judge import home,influence


class DiagnosticTests(unittest.TestCase):
    def test_witness_and_copy(self):
        rng = np.random.default_rng(135)
        data = rng.bytes(96)
        y = np.unpackbits(np.frombuffer(data,np.uint8)).astype(np.int64)
        f = influence.features(y)
        m = rng.integers(-900,901,size=(3,16,16),dtype=np.int16)
        q = influence.paths(f,m)
        ref = dict(matrices=m,trace=home.price(y,q),
                   tags=np.array([sha(col,"<u2") for col in q.T],dtype="S64"),
                   base=sha(f["base"],"<u2").encode())
        row = diag.replay(data,ref)
        x = home.stack([row]*9)
        a = dict(costs=np.full((16,9,2,137,3),1000.),trace=np.stack([ref["trace"]]*9))
        diag.validate(x,a)
        x["ticks"][0] = 1
        with self.assertRaises(ValueError):
            diag.validate(x,a)
        ref["tags"][0] = b"forged"
        with self.assertRaises(ValueError):
            diag.replay(data,ref)

    def test_per_visit_fallback_and_omissions(self):
        a = dict(costs=np.full((16,9,2,137,3),1000.))
        c = a["costs"][:,:,1,:,2]
        c[:8,:8,15] = 500.
        c[:,8,16] = 400.
        x = dict(bound=np.full((9,3),600*diag.dual.MICRO,dtype=np.int64),
                 ticks=np.full(9,700*diag._UNIT,dtype=np.uint64))
        total,omit,by_home = diag.ratios(a,x)
        charge = 1000+Fraction(diag.CHARGE)
        self.assertEqual(total[1],100*400*64/(144*charge))
        self.assertEqual(total[3],100*400/charge)
        self.assertEqual(omit[8][0],100*150/charge)
        self.assertEqual(by_home[8][1],0)
