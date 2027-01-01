import unittest
from fusion.screen import totals


class FusionTests(unittest.TestCase):
    @staticmethod
    def row(loss, high=2600.0):
        return dict(full=2463.5, mask_losses=[2463.5,loss]+[high]*31+
                    [2463.5]*32+[loss-10.0]*32+[high]*32)

    def test_separate_equal_sized_controls(self):
        measured = totals([self.row(2383.5)])
        self.assertEqual(measured["multi"]["ceiling_pct"],2.)
        self.assertEqual(measured["recent"]["ceiling_pct"],0.)
        self.assertEqual(measured["uniform"]["ceiling_pct"],0.)
        self.assertEqual(measured["shuffled"]["ceiling_pct"],2.25)
        self.assertLess(measured["multi"]["mean_pct"],0.)

    def test_no_switching_inside_one_visit(self):
        row = self.row(2383.5)
        row["mask_losses"][2] = 2383.5
        self.assertEqual(totals([row])["multi"]["best"],2383.5)

    def test_no_exclusion_of_warmup(self):
        warm = dict(full=2463.5,mask_losses=[2463.5]*129)
        self.assertEqual(totals([warm,self.row(2383.5)])["multi"]["ceiling_pct"],1.)
