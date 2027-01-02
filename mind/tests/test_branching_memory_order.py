"""Synthetic interventions for branching_memory order sensitivity and independent checking."""
import json
import unittest

import numpy as np

from branching_memory import order,order_check,report,score


def panel():
    # Segment j favors mask j strongly enough that the latest index in any
    # subset wins. Each training price set has a total wider than uint64.
    training = np.full((9,8,16),2**62,dtype=np.uint64)
    trace = np.tile([50.,200.,400.],(9,2,16,1))
    for j in range(8):
        training[:,j,j] -= j+1
        trace[:,:,j,-1] -= j
    return dict(training=training,grown_masks=np.tile([1,3,5,7],(9,1)),
                trace=trace,costs=np.tile([50.,200.,400.],(16,9,2,126,1)),
                tags=np.tile(np.arange(16).astype("S64"),(9,2,1)))


class BranchOrder(unittest.TestCase):
    def test_exact_aliases_and_interventions(self):
        a = panel()
        result = json.loads(json.dumps(order.analyze(a)))
        self.assertTrue(result["chronological"])
        self.assertFalse(result["robust"])
        self.assertTrue(result["late"])
        self.assertEqual([r["groups"] for r in result["aliases"]],[28,70,28,1])
        self.assertEqual([r["joint_paths"] for r in result["aliases"]],[7,5,3,1])
        self.assertEqual(result["scores"][2]["controls"],[.07]*3)
        checked = order_check.audit(result,a,score.LABELS)
        self.assertEqual(len(checked),3)
        self.assertEqual(checked[0],checked[1])
        self.assertEqual(checked[1],checked[2])
        report = order.render(dict(analysis=result,elapsed_s=1,cpu_s=1))
        self.assertIn("2,520",report)
        self.assertIn("Without weather",report)
        self.assertIn("Private branch | Always branch | Local branch",report)
        self.assertIn("R4 vs always branch",report)
        self.assertIn("16 rules",report)
        self.assertNotIn("256 rules",report)
        self.assertNotIn("duration",report)
        self.assertIn("test_branching_memory_order.py",report)
        result["scores"][0]["omitted"][3]["controls"][0] += 1
        with self.assertRaisesRegex(ValueError,"final controls"):
            order_check.audit(result,a,score.LABELS)

    def test_one_home_cannot_qualify_late_advantage(self):
        a = panel()
        a["costs"][:,:,:,117,2] -= 7
        a["costs"][:,3,:,117,2] += 9
        a["costs"][:,:,:,115,2] += 1
        result = order.analyze(a)
        self.assertEqual(result["scores"][2]["controls"],[.01,.08,.07])
        self.assertEqual(result["scores"][2]["omitted"][3]["controls"],[0,.08,.07])
        self.assertFalse(result["late"])

    def test_always_branch_is_required(self):
        a = panel()
        a["costs"][:,:,:,115,2] -= 7
        result = order.analyze(a)
        self.assertEqual(result["scores"][2]["controls"],[.07,0,.07])
        self.assertFalse(result["late"])
        order_check.audit(result,a,score.LABELS)
        result["late"] = True
        with self.assertRaisesRegex(ValueError,"late criterion"):
            order_check.audit(result,a,score.LABELS)

    def test_rule_dimension_and_first_ties(self):
        training = np.full((9,8,16),2**62,dtype=np.uint64)
        training[0,:,15] -= 1
        expected = [0]+[15]*8
        self.assertEqual(order.refit(training)[255].tolist(),expected)
        self.assertEqual(list(order_check.fits(training)[tuple(range(8))]),expected)
        for fn in (order.refit,order_check.fits):
            with self.assertRaises(ValueError):
                fn(np.tile(training,(1,1,16)))

    def test_exact_chronological_comparison(self):
        a = panel()
        a["trace"][2,1,7,2] = np.nextafter(393.,394.)
        result = order.analyze(a)
        self.assertFalse(result["chronological"])
        self.assertTrue(result["late"])

    def test_reject_seed_dependent_controls_and_corrupted_fits(self):
        a = panel()
        a["costs"][8,3,1,120,2] += 1
        with self.assertRaisesRegex(ValueError,"Seed-dependent"):
            order.analyze(a)
        a = panel()
        a["grown_masks"][3,1] += 1
        with self.assertRaisesRegex(ValueError,"Primary fit"):
            order.analyze(a)


class BranchReport(unittest.TestCase):
    def test_weight_each_seed_and_home_by_selected_mask(self):
        rng = np.random.default_rng(9238)
        choices = rng.integers(16,size=(16,9),dtype=np.uint8)
        for width in (5,12):
            data = rng.integers(17,size=(9,32,16,width),dtype=np.int64)
            for masks in (choices,np.full((16,9),12)):
                expected = sum(data[w,:,masks[i,w]].sum(axis=0) for i,w in np.ndindex(16,9))
                np.testing.assert_array_equal(report.paired_totals(data,masks),expected)

    def test_tiny_intervals_are_visible(self):
        self.assertEqual(report.interval(dict(lower=1.43949e-6,upper=2.47416e-6)),
                         "[+0.00000143949, +0.00000247416]")
