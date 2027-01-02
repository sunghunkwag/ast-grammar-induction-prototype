"""Synthetic interventions for gaps acquisition schedules and their independent check."""
import json
import unittest

import numpy as np

from gaps import order,order_check,score


def panel():
    # All tables differ. Forecasts depend only on the last segment in each
    # subset. Chronological gains are equal but many orders plateau early.
    trace = np.tile([50.,200.,400.],(9,136,1))
    tags = np.full((9,136),b"zero",dtype="S64")
    policy = np.empty((9,136),dtype="S64")
    for i,m in enumerate(order.SUBSETS):
        policy[:,i] = [f"{9*m+w:064x}" for w in range(9)]
        if m and m.bit_count()%2==0:
            j = m.bit_length()-1
            trace[:,i,-1] -= j
            tags[:,i] = str(j)
    return dict(policy=policy,trace=trace,tags=tags,growing=np.tile([50.,200.,400.],(9,4,1)),
                growing_tags=np.full((9,4),b"zero",dtype="S64"),
                final_no_relative=np.tile([50.,200.,400.],(9,1)),
                costs=np.tile([50.,200.,400.],(16,9,2,203,1)))


class GapsOrder(unittest.TestCase):
    def test_exact_aliases_and_interventions(self):
        a = panel()
        result = json.loads(json.dumps(order.analyze(a)))
        self.assertTrue(result["chronological"])
        self.assertFalse(result["robust"])
        self.assertTrue(result["late"])
        self.assertEqual([r["groups"] for r in result["aliases"]],[28,70,28,1])
        self.assertEqual([r["tables"] for r in result["aliases"]],[252,630,252,9])
        self.assertEqual([r["joint_paths"] for r in result["aliases"]],[7,5,3,1])
        self.assertEqual(result["scores"][2]["controls"],[.07]*4)
        checked = order_check.audit(result,a,score.LABELS)
        self.assertEqual(len(checked),3)
        self.assertEqual(checked[0],checked[1])
        self.assertEqual(checked[1],checked[2])
        report = order.render(dict(analysis=result,elapsed_s=1,cpu_s=1))
        self.assertIn("2,520",report)
        self.assertIn("Without weather",report)
        self.assertIn("Online | Local | Neutral | No relative",report)
        self.assertIn("R4 vs online",report)
        self.assertIn("test_gaps_order.py",report)
        result["scores"][0]["omitted"][3]["controls"][0] += 1
        with self.assertRaisesRegex(ValueError,"final controls"):
            order_check.audit(result,a,score.LABELS)

    def test_one_home_cannot_qualify_late_advantage(self):
        a = panel()
        a["costs"][:,:,:,192,2] -= 7
        a["costs"][:,3,:,192,2] += 9
        a["costs"][:,:,:,194,2] += 1
        result = order.analyze(a)
        self.assertEqual(result["scores"][2]["controls"],[.01,.07,.08,.07])
        self.assertEqual(result["scores"][2]["omitted"][3]["controls"],[0,.07,.08,.07])
        self.assertFalse(result["late"])

    def test_matched_local_is_required(self):
        a = panel()
        a["trace"][:,-1,2] -= 7
        a["costs"][:,:,:,193,2] -= 7
        a["costs"][:,:,:,191,2] += 10
        result = order.analyze(a)
        self.assertEqual(result["scores"][2]["controls"],[.07,0,.07,.07])
        self.assertFalse(result["late"])
        order_check.audit(result,a,score.LABELS)
        result["late"] = True
        with self.assertRaisesRegex(ValueError,"late criterion"):
            order_check.audit(result,a,score.LABELS)

    def test_paired_and_final_removals_use_different_historical_volumes(self):
        a = panel()
        for j in (192,193,194,197):
            a["costs"][:,:,:,j,2] += 1
        a["trace"][:,-1,2] += 1
        a["final_no_relative"][:,2] -= 7
        result = order.analyze(a)
        self.assertTrue(result["paired_late"])
        self.assertFalse(result["late"])
        self.assertEqual(result["scores"][2]["controls"],[.08,.08,.08,0])
        self.assertEqual(result["paired_controls"],[[.01]*4]*10)
        order_check.audit(result,a,score.LABELS)
        a["final_no_relative"][:,2] += 1
        a["costs"][:,:,:,197,2] -= 1
        a["costs"][:,2,:,197,2] += 2
        result = order.analyze(a)
        self.assertFalse(result["paired_late"])
        self.assertTrue(result["late"])
        order_check.audit(result,a,score.LABELS)
        self.assertEqual(result["paired_controls"][3][-1],0)
        self.assertGreater(result["paired_controls"][0][-1],0)
        result["paired_controls"][3][-1] += .1
        with self.assertRaisesRegex(ValueError,"paired controls"):
            order_check.audit(result,a,score.LABELS)
        result["paired_controls"][3][-1] = 0
        result["paired_late"] = True
        with self.assertRaisesRegex(ValueError,"paired late criterion"):
            order_check.audit(result,a,score.LABELS)

    def test_exact_chronological_comparison(self):
        a = panel()
        a["trace"][2,order.SUBSETS.index(255),2] = np.nextafter(393.,394.)
        result = order.analyze(a)
        self.assertFalse(result["chronological"])
        self.assertTrue(result["late"])
        order_check.audit(result,a,score.LABELS)

    def test_identical_transition_gains_across_orders(self):
        a = panel()
        for i,m in enumerate(order.SUBSETS):
            if m and m.bit_count()%2==0:
                a["trace"][:,i,2] = 400-m.bit_count()
        result = order.analyze(a)
        self.assertTrue(result["robust"])
        self.assertEqual(order_check.audit(result,a,score.LABELS),[(2520,2520)]*3)

    def test_reject_seed_dependent_controls_and_corrupted_fits(self):
        a = panel()
        a["costs"][8,3,1,192,2] += 1
        with self.assertRaisesRegex(ValueError,"Seed-dependent"):
            order.analyze(a)
        a = panel()
        a["trace"][3,1,2] += 1
        with self.assertRaisesRegex(ValueError,"Primary fit"):
            order.analyze(a)
        a = panel()
        result = order.analyze(a)
        a["policy"][0] = a["policy"][1]
        with self.assertRaisesRegex(ValueError,"distinct paths"):
            order_check.audit(result,a,score.LABELS)


class GapsReport(unittest.TestCase):
    def test_render_paired_controls_and_accounting(self):
        from gaps import report
        a = panel()
        h = np.tile(np.arange(203).astype("S64"),(16,9,2,1))
        a["hashes"] = h
        a["training"] = np.zeros((9,8,16,151,2),dtype=np.uint32)
        a["training"][0,0,0,0] = [3,8]
        a["changed"] = np.zeros((16,9,2,12),dtype=np.int64)
        a["changed"][0,0,:,1] = [319,422]
        d = score.summarize(a["costs"],h)
        d.update(history=dict(prefixes=[[2]*3]*8,means=[2]*8,homes=[[2]*8]*9,adjacent=[0]*3,
                              switches=[0]*3,changes=[0]*3,omit_min=[0]*3,omit_max=[0]*3,
                              rule_changes=[0]*3),
                 physical=dict(native_visits=864,compared_packets=288*1600,transfer_bytes_per_fit=4832),
                 wake=dict(seed=16,next_predictions=952,steps=7),steps_with_wake=333,
                 cpu_s=3,elapsed_s=1,reused=[])
        text = report.render(d,a)
        self.assertIn("| Online gaps | 0 | 0 | 319 | 422 |",text)
        self.assertIn("1,224 table digests",text)
        self.assertIn("R4 vs No relative",text)
        self.assertIn("R4 vs Online",text)
        self.assertIn("4,832 bytes",text)
        self.assertIn("3 hits over 8 exposures",text)
        self.assertIn("15,625 and 15,825",text)
        self.assertIn("4,000 and 4,200",text)
        self.assertIn("21,744 quantized factors",text)
        self.assertIn("Null adds Rotated to Base",text)
        self.assertIn("Rotated gaps",text)
        self.assertIn("curve.png",text)
        self.assertIn("missed the 2% threshold",text)
        self.assertIn("Effective volume",text)
        self.assertIn("R3 → R4",text)
