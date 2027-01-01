"""Verify the decision numerator and its bounds independently of solver convergence."""
import unittest

from predictive.score import visit, totals, ALL


class Opportunity(unittest.TestCase):
    def row(self):
        r=dict(pool=1200.,ada_self=1180.,ada_delay=1170.,sse=10.,zero_sse=12.)
        for k in ALL:
            r.update({k+"_value":1175.,k+"_lower":1174.,k+"_forward":1191.})
        r.update(lag64_value=1168.,lag64_lower=1165.,state_value=1166.,state_lower=1160.,
                 lag63_value=900.,shuffle_value=901.)
        return r

    def test_reference_and_bounds(self):
        v=visit(self.row())
        self.assertEqual((v["lower"],v["ideal"],v["upper"]),(0,2,8))
        self.assertEqual(v["forward_vs_ada_delay"],-21)
        self.assertEqual(v["fit_vs_shuffle"],-265)
        self.assertAlmostEqual(totals([v])["ideal_pct"],200/(1200+5504+51200/65536))

    def test_fallback_is_free_but_signed_result_is_not(self):
        r=self.row()
        r.update(ada_self=1150.)
        v=visit(r)
        self.assertEqual((v["lower"],v["ideal"],v["upper"]),(0,0,0))
        self.assertEqual(v["signed"],-16)


if __name__=="__main__":
    unittest.main()
