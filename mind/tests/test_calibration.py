import unittest

import numpy as np

from calibration.score import MENUS,choose,summarize
from calibration.verify import _audit,_menus
from judge.calibration import LABELS


class Gates(unittest.TestCase):
    def test_registered_tie_order(self):
        self.assertEqual(len(LABELS),len(set(LABELS)))
        for label,expected in _menus().items():
            self.assertEqual(tuple(MENUS[label]),expected)
        self.assertEqual(len(MENUS["full"]),len(MENUS["null"]))
        for j in MENUS["fresh_full"]:
            self.assertIn("/fresh/",LABELS[j])
        self.assertEqual(set(MENUS["full"])&set(MENUS["null"]),set(MENUS["base"]))

    def test_choice_before_query(self):
        c=np.ones((462,3))
        c[180:182,2]=0.
        query=c.copy()
        query[180,2]=99.
        row=choose({},c,query,np.arange(462))
        self.assertEqual(row["full_best"],0.)
        self.assertEqual(row["full_200"],99.)
        self.assertEqual(row["full_path"],180)
        self.assertEqual(row["null_path"],0)
        self.assertEqual(row["full_changed_base"],1)

    def test_exact_boundary_and_tampering(self):
        pool=6400-5504-51200/65536
        c=np.tile([100.,400.,pool],(462,1))
        metadata={part+name:"0"*64 for name in ("trace","state","fresh","decoded")
                  for part in ("","support_")}
        for gap,expected in ((128.,"implement"),(127.999999,"omit")):
            q=c.copy()
            q[174,2]-=gap
            base=choose(dict(metadata,steps=153600,support_steps=153600,distinct=2,support_distinct=1),
                        c,q,np.zeros(462))
            rows=[dict(base,seed=s,world=w) for s in range(1,17) for w in range(9)]
            doc=summarize(rows)
            self.assertEqual(doc["decision"],expected)
            endpoints=np.tile(np.stack([c[:,2],q[:,2]]),(144,1,1))
            _audit(doc,rows,endpoints)
            rows[0]["full_path"]=174
            with self.assertRaises(ValueError):
                _audit(doc,rows,endpoints)
