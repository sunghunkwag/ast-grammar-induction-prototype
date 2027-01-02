"""Synthetic interventions for optimizer acquisition schedules and their independent check."""
import json
import unittest

import numpy as np

from metastep import order,order_check,score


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
    return dict(policy=policy,trace=trace,tags=tags,
                final_mean=np.tile([50.,200.,400.],(9,1)),
                costs=np.tile([50.,200.,400.],(16,9,2,268,1)))


class StepOrder(unittest.TestCase):
    def test_exact_aliases_and_interventions(self):
        a = panel()
        result = json.loads(json.dumps(order.analyze(a)))
        self.assertTrue(result["chronological"])
        self.assertFalse(result["robust"])
        self.assertTrue(result["late"])
        self.assertEqual([r["groups"] for r in result["aliases"]],[28,70,28,1])
        self.assertEqual([r["tables"] for r in result["aliases"]],[252,630,252,9])
        self.assertEqual([r["joint_paths"] for r in result["aliases"]],[7,5,3,1])
        self.assertEqual(result["scores"][2]["controls"],[.07]*5)
        checked = order_check.audit(result,a,score.LABELS)
        self.assertEqual(len(checked),3)
        self.assertEqual(checked[0],checked[1])
        self.assertEqual(checked[1],checked[2])
        report = order.render(dict(analysis=result,elapsed_s=1,cpu_s=1))
        self.assertIn("2,520",report)
        self.assertIn("Without weather",report)
        self.assertIn("Fixed | Local | Replay | Online | Mean",report)
        self.assertIn("R4 vs online",report)
        self.assertIn("test_metastep_order.py",report)
        result["scores"][0]["omitted"][3]["controls"][0] += 1
        with self.assertRaisesRegex(ValueError,"final controls"):
            order_check.audit(result,a,score.LABELS)

    def test_one_home_cannot_qualify_late_advantage(self):
        a = panel()
        a["costs"][:,:,:,267,2] -= 7
        a["costs"][:,3,:,267,2] += 9
        a["costs"][:,:,:,256,2] += 1
        result = order.analyze(a)
        self.assertEqual(result["scores"][2]["controls"],[.01,.07,.08,.07,.07])
        self.assertEqual(result["scores"][2]["omitted"][3]["controls"],[0,.07,.08,.07,.07])
        self.assertFalse(result["late"])

    def test_matched_local_is_required(self):
        a = panel()
        a["trace"][:,-1,2] -= 7
        a["costs"][:,:,:,255,2] -= 7
        a["costs"][:,:,:,242,2] += 10
        result = order.analyze(a)
        self.assertEqual(result["scores"][2]["controls"],[.07,0,.07,.07,.07])
        self.assertFalse(result["late"])
        order_check.audit(result,a,score.LABELS)
        result["late"] = True
        with self.assertRaisesRegex(ValueError,"late criterion"):
            order_check.audit(result,a,score.LABELS)

    def test_paired_and_final_mean_fits_use_different_historical_volumes(self):
        a = panel()
        for j in (267,255,256,257,260):
            a["costs"][:,:,:,j,2] += 1
        a["trace"][:,-1,2] += 1
        a["final_mean"][:,2] -= 7
        result = order.analyze(a)
        self.assertTrue(result["paired_late"])
        self.assertFalse(result["late"])
        self.assertEqual(result["scores"][2]["controls"],[.08,.08,.08,.08,0])
        self.assertEqual(result["paired_controls"],[[.01]*5]*10)
        order_check.audit(result,a,score.LABELS)
        a["final_mean"][:,2] += 1
        a["costs"][:,:,:,260,2] -= 1
        a["costs"][:,2,:,260,2] += 2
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
        a["costs"][8,3,1,267,2] += 1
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


class StepReport(unittest.TestCase):
    def test_objective_interaction(self):
        from metastep import report
        a = panel()
        c = a["costs"]
        c[:,:,1,258] -= [2.,5.,20.]
        c[:,:,1,260] -= [1.,4.,10.]
        c[:,:,1,261] += [1.,2.,5.]
        c[:,:,1,262] += [1.,1.,1.]
        v = report.paired(c)
        np.testing.assert_allclose(v["Memoryless"][0,0],[3/25,4/75,18/100,25/200])
        np.testing.assert_allclose(v["Memory under mean"][1,1],[2/25,3/75,6/100,11/200])
        np.testing.assert_allclose(v["Interaction"][7,8],[1/25,1/75,12/100,14/200])
        self.assertIn("| Interaction | 1–200 | +0.0700000 |","\n".join(report.interaction(a)))
        c[12,8,1,260,-1] += 1.
        with self.assertRaisesRegex(ValueError,"panel drift"):
            report.paired(c)
        with self.assertRaises(ValueError):
            report.uncertainty(np.zeros((9,8)))

    def test_fit_curve_and_interval(self):
        from metastep import report
        x = np.full((9,8,5,5),.5)
        x[2,:,4,4] -= .09
        self.assertIn("| Truncated | Mixture | 0.50000000 | 0.50000000 | 0.50000000 | 0.50000000 | 0.49000000 | 8 |",
                      report.optimization(dict(learning=x)))
        with self.assertRaises(ValueError):
            report.optimization(dict(learning=x[:,:,:4]))
        delta = np.eye(8,9)
        self.assertTrue(report.uncertainty(delta).endswith(
            "| [+0.1111111, +0.1111111] | [+0.1093750, +0.1250000] | 8"))

    def test_render_paired_controls_and_accounting(self):
        from metastep import report
        a = panel()
        h = np.tile(np.arange(268).astype("S64"),(16,9,2,1))
        a["hashes"] = h
        a["learning"] = np.ones((9,8,5,5))
        a["changed"] = np.zeros((16,9,2,13),dtype=np.int64)
        a["changed"][0,0,:,1] = [319,422]
        d = score.summarize(a["costs"],h)
        d.update(history=dict(prefixes=[[2]*3]*9,means=[2]*9,homes=[[2]*9]*9,adjacent=[0]*3,
                              switches=[0]*3,changes=[0]*3,omit_min=[0]*3,omit_max=[0]*3,
                              rule_changes=[0]*3),
                 physical=dict(native_visits=864,compared_packets=288*1600,transfer_bytes_per_fit=16),
                 wake=dict(seed=16,next_predictions=952,steps=7),steps_with_wake=333,
                 cpu_s=3,elapsed_s=1,reused=[])
        text = report.render(d,a)
        self.assertIn("| Replay step | 0 | 0 | 319 | 422 |",text)
        self.assertIn("1,224 primary policy digests",text)
        self.assertIn("R4 vs Mean",text)
        self.assertIn("R4 vs Fixed",text)
        self.assertIn("16 bytes",text)
        self.assertIn("4,718,592 scored predictions",text)
        self.assertIn("support and query start at logical bytes 17,225 and 17,425",text)
        self.assertIn("correspond to bytes 5,600 and 5,800",text)
        self.assertIn("R4 vs Online",text)
        self.assertIn("72 coefficients",text)
        self.assertIn("Null adds Scrambled to Base",text)
        self.assertIn("Scrambled step",text)
        self.assertIn("curve.png",text)
        self.assertIn("missed the 2% threshold",text)
        self.assertIn("differentiate through the readout updates",text)
        self.assertIn("Scrambled shifts",text)

    def test_replay_and_mean_use_registered_histories(self):
        from contextlib import nullcontext
        from hashlib import sha256
        from unittest.mock import patch
        from metastep import plot,report

        a = panel()
        # Keep separate prices for the four references and the two Mean fits.
        a["costs"][:,:,1,256,2] += 10
        a["costs"][:,:,1,257,2] += 8
        a["costs"][:,:,1,260,2] += 15
        a["final_mean"][:,2] += 5
        analysis = order.analyze(a)
        self.assertEqual(analysis["scores"][2]["controls"],[.07,.07,.17,.15,.12])
        self.assertEqual(analysis["paired_controls"][0],[0.,0.,.10,.08,.15])
        self.assertEqual(report.NAMES[4:],("Random","Fixed","Local","Replay","Online"))
        c = a["costs"]
        refs = (c[0,:,1][:,[243,267,255,256,257]]/[25,100,200]).mean(axis=(0,2))
        doc = dict(labels=score.LABELS,
                   history=dict(means=[*analysis["scores"][0]["original"],*refs]),
                   windows={key:score._windows(c,key) for key,*_ in plot.BASELINES})
        data = {"summary.json":json.dumps(doc).encode(),"paths.npz":b"synthetic"}
        files = {"metastep/results/"+k:sha256(v).hexdigest() for k,v in data.items()}
        data["order.json"] = json.dumps(dict(analysis=analysis,files=files)).encode()
        with patch.object(plot.Path,"read_text",lambda path:data[path.name].decode()), \
             patch.object(plot.Path,"read_bytes",lambda path:data[path.name]), \
             patch.object(plot.np,"load",return_value=nullcontext(a)):
            result,controls,centers,radii = plot.read()
        self.assertAlmostEqual(controls[2],(2+2+410/200)/3)
        self.assertAlmostEqual(controls[3],(2+2+408/200)/3)
        self.assertAlmostEqual(controls[4],(2+2+405/200)/3)
        np.testing.assert_allclose(centers[:,2],[0.,0.,.10,.08,.15])
        fig = plot.figure(result,controls,centers,radii)
        try:
            fig.canvas.draw()
        finally:
            plot.plt.close(fig)
