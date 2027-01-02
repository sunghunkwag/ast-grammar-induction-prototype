"""Synthetic interventions for matrix acquisition schedules and their independent check."""
import json
import unittest

import numpy as np

from influence import order,order_check,score


def panel():
    # All matrices differ. Forecasts depend only on the last segment in each
    # subset. Chronological gains are equal but many orders plateau early.
    trace = np.tile([50.,200.,400.],(9,136,1))
    tags = np.full((9,136),b"zero",dtype="S64")
    matrices = np.zeros((9,136,16,16),dtype=np.int16)
    for i,m in enumerate(order.SUBSETS):
        matrices[:,i,0,3] = m
        matrices[:,i,7,15] = np.arange(9)
        if m and m.bit_count()%2==0:
            j = m.bit_length()-1
            trace[:,i,-1] -= j
            tags[:,i] = str(j)
    return dict(matrices=matrices,trace=trace,tags=tags,
                costs=np.tile([50.,200.,400.],(16,9,2,137,1)))


class InfluenceOrder(unittest.TestCase):
    def test_exact_aliases_and_interventions(self):
        a = panel()
        result = json.loads(json.dumps(order.analyze(a)))
        self.assertTrue(result["chronological"])
        self.assertFalse(result["robust"])
        self.assertTrue(result["late"])
        self.assertEqual([r["groups"] for r in result["aliases"]],[28,70,28,1])
        self.assertEqual([r["matrices"] for r in result["aliases"]],[252,630,252,9])
        self.assertEqual([r["joint_paths"] for r in result["aliases"]],[7,5,3,1])
        self.assertEqual(result["scores"][2]["controls"],[.07]*3)
        checked = order_check.audit(result,a,score.LABELS)
        self.assertEqual(len(checked),3)
        self.assertEqual(checked[0],checked[1])
        self.assertEqual(checked[1],checked[2])
        report = order.render(dict(analysis=result,elapsed_s=1,cpu_s=1))
        self.assertIn("2,520",report)
        self.assertIn("Without weather",report)
        self.assertIn("Private baseline | Online matrix | Local matrix",report)
        self.assertIn("R4 vs online matrix",report)
        self.assertIn("test_influence_order.py",report)
        result["scores"][0]["omitted"][3]["controls"][0] += 1
        with self.assertRaisesRegex(ValueError,"final controls"):
            order_check.audit(result,a,score.LABELS)

    def test_one_home_cannot_qualify_late_advantage(self):
        a = panel()
        a["costs"][:,:,:,125,2] -= 7
        a["costs"][:,3,:,125,2] += 9
        a["costs"][:,:,:,126,2] += 1
        result = order.analyze(a)
        self.assertEqual(result["scores"][2]["controls"],[.01,.08,.07])
        self.assertEqual(result["scores"][2]["omitted"][3]["controls"],[0,.08,.07])
        self.assertFalse(result["late"])

    def test_online_matrix_is_required(self):
        a = panel()
        a["costs"][:,:,:,126,2] -= 7
        result = order.analyze(a)
        self.assertEqual(result["scores"][2]["controls"],[.07,0,.07])
        self.assertFalse(result["late"])
        order_check.audit(result,a,score.LABELS)
        result["late"] = True
        with self.assertRaisesRegex(ValueError,"late criterion"):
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
        a["costs"][8,3,1,126,2] += 1
        with self.assertRaisesRegex(ValueError,"Seed-dependent"):
            order.analyze(a)
        a = panel()
        a["trace"][3,1,2] += 1
        with self.assertRaisesRegex(ValueError,"Primary fit"):
            order.analyze(a)
        a = panel()
        result = order.analyze(a)
        a["matrices"][0] = a["matrices"][1]
        with self.assertRaisesRegex(ValueError,"distinct paths"):
            order_check.audit(result,a,score.LABELS)


class InfluenceReport(unittest.TestCase):
    def test_render_paired_controls_and_accounting(self):
        from influence import report
        a = panel()
        h = np.tile(np.arange(137).astype("S64"),(16,9,2,1))
        a["hashes"] = h
        a["changed"] = np.zeros((16,9,2,12),dtype=np.int64)
        a["changed"][0,0,:,1] = [319,422]
        d = score.summarize(a["costs"],h)
        d.update(history=dict(prefixes=[[2]*3]*8,means=[2]*8,homes=[[2]*8]*9,adjacent=[0]*3,
                              switches=[0]*3,changes=[0]*3,omit_min=[0]*3,omit_max=[0]*3,
                              rule_changes=[0]*3),
                 physical=dict(native_visits=864,compared_packets=288*1600),
                 wake=dict(seed=16,next_predictions=952,steps=7),steps_with_wake=333,
                 cpu_s=3,elapsed_s=1,reused=[])
        text = report.render(d,a)
        self.assertIn("| Online matrix | 0 | 0 | 319 | 422 |",text)
        self.assertIn("1,224 matrices",text)
        self.assertIn("R4 vs Online matrix",text)
        self.assertIn("curve.png",text)
        self.assertIn("missed the 2% threshold",text)
        self.assertNotIn("optimal branch",text.lower())
