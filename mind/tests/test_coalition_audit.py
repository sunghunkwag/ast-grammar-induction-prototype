import unittest

import numpy as np

from coalition.score import assess
from coalition.verify import _choices, _gate


class AuditTests(unittest.TestCase):
    def test_recompute_tie_order_and_reject_substitution(self):
        prices=np.full((505,3),100.)
        # A query winner can be a different kernel from the one on support.
        prices[3]=[40.,22.,66.]
        prices[4]=[40.,3.,50.]
        prices[257]=[12.,19.,31.]
        row={k:110. for k in ("pool","ada_delay","transfer","cold")}
        row.update({"support_"+k:110. for k in list(row)})
        row=assess(dict(row,seed=1,world=0),prices)
        self.assertEqual(_choices(row,prices),(22.,3.))
        self.assertEqual(row["forward"],66.)
        self.assertEqual(row["null_fwd"],31.)
        with self.assertRaises(ValueError):
            _choices(dict(row,forward=50.),prices)

    def test_unrounded_cutoff(self):
        for delta,decision in ((0.,"implement"),(-.000001,"omit")):
            # Choose an exactly representable total charge of 6400 bits.
            pool=6400.-5504.-51200./65536
            costs=np.full((9,505,3),1000.)
            costs[:,4,:]=pool-128.-delta
            row={k:pool for k in ("pool","ada_delay","transfer","cold")}
            row.update({"support_"+k:pool for k in list(row)})
            rows=[assess(dict(row,seed=s,world=w),costs[w])
                  for s in range(1,17) for w in range(9)]
            doc=dict(decision=decision,pooled=dict(pool_bits=144*pool,paid_bits=144*6400,
                    ref_bits=144*pool,oracle_bits=144*(pool-128.-delta),gain_bits=144*(128.+delta),
                    opportunity_pct=100*(128.+delta)/6400,raw_opportunity_pct=100*(128.+delta)/pool))
            _gate(doc,rows,costs)
            doc["decision"]="omit" if decision=="implement" else "implement"
            with self.assertRaises(ValueError):
                _gate(doc,rows,costs)
