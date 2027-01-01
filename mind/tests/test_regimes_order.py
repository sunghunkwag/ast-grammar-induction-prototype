"""Synthetic interventions for regimes order sensitivity and independent checking."""
import json
import unittest

import numpy as np

from regimes import order,order_check,report,score


def panel():
    # Segment j favors mask j strongly enough that the latest index in any
    # subset wins. Each training price set has a total wider than uint64.
    training = np.full((9,8,256),2**62,dtype=np.uint64)
    trace = np.tile([50.,200.,400.],(9,2,256,1))
    for j in range(8):
        training[:,j,j] -= j+1
        trace[:,:,j,-1] -= j
    return dict(training=training,grown_masks=np.tile([1,3,5,7],(9,1)),
                trace=trace,costs=np.tile([50.,200.,400.],(16,9,2,104,1)),
                tags=np.tile(np.arange(256).astype("S64"),(9,2,1)))


class RegimesOrder(unittest.TestCase):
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
        self.assertIn("Private regime | Deny | Local regime",report)
        self.assertNotIn("duration",report)
        self.assertIn("test_regimes_order.py",report)
        result["scores"][0]["omitted"][3]["controls"][0] += 1
        with self.assertRaisesRegex(ValueError,"final controls"):
            order_check.audit(result,a,score.LABELS)

    def test_one_home_cannot_qualify_late_advantage(self):
        a = panel()
        a["costs"][:,:,:,95,2] -= 7
        a["costs"][:,3,:,95,2] += 9
        a["costs"][:,:,:,90,2] += 1
        result = order.analyze(a)
        self.assertEqual(result["scores"][2]["controls"],[.01,.08,.07])
        self.assertEqual(result["scores"][2]["omitted"][3]["controls"],[0,.08,.07])
        self.assertFalse(result["late"])

    def test_exact_chronological_comparison(self):
        a = panel()
        a["trace"][2,1,7,2] = np.nextafter(393.,394.)
        result = order.analyze(a)
        self.assertFalse(result["chronological"])
        self.assertTrue(result["late"])

    def test_reject_seed_dependent_controls_and_corrupted_fits(self):
        a = panel()
        a["costs"][8,3,1,98,2] += 1
        with self.assertRaisesRegex(ValueError,"Seed-dependent"):
            order.analyze(a)
        a = panel()
        a["grown_masks"][3,1] += 1
        with self.assertRaisesRegex(ValueError,"Primary fit"):
            order.analyze(a)


class AdmissionReport(unittest.TestCase):
    def test_all_masks_and_missing_slots(self):
        rng = np.random.default_rng(18421)
        masks = np.tile(np.arange(256,dtype="uint8")[:,None],(1,9))
        access = rng.integers(8,size=(9,9,9))
        access[:,8,:8] = 0
        result = report.permissions(masks,access)
        for k in range(256):
            for i in range(9):
                counts = [0]*4
                for recent in range(8):
                    for older in range(9):
                        idx = ((k>>recent)&1)+2*((k>>older)&1)
                        counts[idx] += access[i,recent,older]
                self.assertEqual(result[k,i].tolist(),counts)
        self.assertEqual(report.ratio(0,0),"—")
