import copy
import unittest

from protect.screen import summarize


class ConsolidationTest(unittest.TestCase):
    def sample(self):
        older = bytes(8)+bytes([2])+bytes(55)
        current = bytes(8)+bytes([1])+bytes(55)
        return [dict(seed=s,world=w,full=1495.21875,old=1355.21875,
                     best=1355.21875,winning_mask=1,unique_banks=2,
                     g3_hex=older.hex(),g4_hex=current.hex(),
                     mask_losses=[1495.21875,1355.21875]*64)
                for s in range(1,17) for w in range(9)]

    def test_inclusive_threshold_and_duplicate_ties(self):
        rows=self.sample()
        self.assertTrue(summarize(rows)["eligible"])
        for r in rows:
            r["best"]=r["old"]=1355.22
            r["mask_losses"][1::2]=[r["old"]]*64
        self.assertFalse(summarize(rows)["eligible"])

    def test_reject_inconsistent_or_missing_banks(self):
        rows=self.sample()
        for key,value in (("unique_banks",3),("old",6.0),("winning_mask",0)):
            test=copy.deepcopy(rows)
            test[0][key]=value
            with self.assertRaises(ValueError):
                summarize(test)
        rows[0]["mask_losses"][3]+=1.
        with self.assertRaises(ValueError):
            summarize(rows)
