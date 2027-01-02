"""Synthetic interventions for ridge regression acquisition schedules and their independent check."""
import json
import unittest

import numpy as np

from ridge import order,order_check,score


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
                final_shared=np.tile([50.,200.,400.],(9,1)),
                costs=np.tile([50.,200.,400.],(16,9,2,242,1)))


class RidgeOrder(unittest.TestCase):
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
        self.assertIn("Online | Local | Uniform | Shared",report)
        self.assertIn("R4 vs online",report)
        self.assertIn("test_ridge_order.py",report)
        result["scores"][0]["omitted"][3]["controls"][0] += 1
        with self.assertRaisesRegex(ValueError,"final controls"):
            order_check.audit(result,a,score.LABELS)

    def test_one_home_cannot_qualify_late_advantage(self):
        a = panel()
        a["costs"][:,:,:,230,2] -= 7
        a["costs"][:,3,:,230,2] += 9
        a["costs"][:,:,:,232,2] += 1
        result = order.analyze(a)
        self.assertEqual(result["scores"][2]["controls"],[.01,.07,.08,.07])
        self.assertEqual(result["scores"][2]["omitted"][3]["controls"],[0,.07,.08,.07])
        self.assertFalse(result["late"])

    def test_matched_local_is_required(self):
        a = panel()
        a["trace"][:,-1,2] -= 7
        a["costs"][:,:,:,231,2] -= 7
        a["costs"][:,:,:,229,2] += 10
        result = order.analyze(a)
        self.assertEqual(result["scores"][2]["controls"],[.07,0,.07,.07])
        self.assertFalse(result["late"])
        order_check.audit(result,a,score.LABELS)
        result["late"] = True
        with self.assertRaisesRegex(ValueError,"late criterion"):
            order_check.audit(result,a,score.LABELS)

    def test_paired_and_final_shared_fits_use_different_historical_volumes(self):
        a = panel()
        for j in (230,231,232,239):
            a["costs"][:,:,:,j,2] += 1
        a["trace"][:,-1,2] += 1
        a["final_shared"][:,2] -= 7
        result = order.analyze(a)
        self.assertTrue(result["paired_late"])
        self.assertFalse(result["late"])
        self.assertEqual(result["scores"][2]["controls"],[.08,.08,.08,0])
        self.assertEqual(result["paired_controls"],[[.01]*4]*10)
        order_check.audit(result,a,score.LABELS)
        a["final_shared"][:,2] += 1
        a["costs"][:,:,:,239,2] -= 1
        a["costs"][:,2,:,239,2] += 2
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
        a["costs"][8,3,1,230,2] += 1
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


class RidgeReport(unittest.TestCase):
    def test_penalty_contrast_holds_training_volume_constant(self):
        from ridge import report
        a = panel()
        # Make the constant penalty more expensive by 3, 6, 9 and 12
        # total bits per query. Only the final prefix changes.
        indices = [order.SUBSETS.index(m) for m in (3,15,63,255)]
        a["growing"] = a["trace"][:,indices].copy()
        a["growing"][:,:,2] += [3,6,9,12]
        text = "\n".join(report.growth(a))
        self.assertIn("| Prefix mean | R1 → R2 | +0.003333 | -0.001667 | +0.005000",text)
        self.assertIn("| Last 100 | R3 → R4 | +0.020000 | -0.010000 | +0.030000",text)
        self.assertIn("| 200 bytes | R2 → R3 | +0.010000 | -0.005000 | +0.015000",text)

    def test_render_paired_controls_and_accounting(self):
        from ridge import report
        a = panel()
        h = np.tile(np.arange(242).astype("S64"),(16,9,2,1))
        a["hashes"] = h
        a["training"] = np.zeros((9,8,152,17),dtype=np.int64)
        a["changed"] = np.zeros((16,9,2,13),dtype=np.int64)
        a["changed"][0,0,:,1] = [319,422]
        d = score.summarize(a["costs"],h)
        d.update(history=dict(prefixes=[[2]*3]*8,means=[2]*8,homes=[[2]*8]*9,adjacent=[0]*3,
                              switches=[0]*3,changes=[0]*3,omit_min=[0]*3,omit_max=[0]*3,
                              rule_changes=[0]*3),
                 physical=dict(native_visits=864,compared_packets=288*1600,transfer_bytes_per_fit=152),
                 wake=dict(seed=16,next_predictions=952,steps=7),steps_with_wake=333,
                 cpu_s=3,elapsed_s=1,reused=[])
        text = report.render(d,a)
        self.assertIn("| Online ridge | 0 | 0 | 319 | 422 |",text)
        self.assertIn("1,224 table digests",text)
        self.assertIn("R4 vs Shared",text)
        self.assertIn("R4 vs Online",text)
        self.assertIn("152 bytes",text)
        self.assertIn("15,040,512 action prices",text)
        self.assertIn("support and query start at logical bytes 16,425 and 16,625",text)
        self.assertIn("correspond to bytes 4,800 and 5,000",text)
        self.assertIn("previously scored Partial fragments",text)
        self.assertIn("1,368 action indices",text)
        self.assertIn("Null adds Displaced to Base",text)
        self.assertIn("Displaced ridge",text)
        self.assertIn("curve.png",text)
        self.assertIn("missed the 2% threshold",text)
        self.assertIn("Does the penalty explain the learning curve?",text)
        self.assertIn("R3 → R4",text)

    def test_uniform_and_shared_use_registered_histories(self):
        from contextlib import nullcontext
        from hashlib import sha256
        from unittest.mock import patch
        from ridge import plot,report

        a = panel()
        # Separate Uniform (reference) from Isotropic (new control).
        a["costs"][:,:,1,232,2] += 10
        a["costs"][:,:,1,229,2] -= 20
        a["costs"][:,:,1,239,2] += 15
        a["final_shared"][:,2] += 5
        analysis = order.analyze(a)
        self.assertEqual(analysis["scores"][2]["controls"],[.07,.07,.17,.12])
        self.assertEqual(analysis["paired_controls"][0],[0.,0.,.10,.15])
        self.assertEqual(report.NAMES[4:],("Isotropic","Online","Local","Uniform"))
        c = a["costs"]
        refs = (c[0,:,1,229:233]/[25,100,200]).mean(axis=(0,2))
        doc = dict(labels=score.LABELS,
                   history=dict(means=[*analysis["scores"][0]["original"],*refs]),
                   windows={key:score._windows(c,key) for key,*_ in plot.BASELINES})
        data = {"summary.json":json.dumps(doc).encode(),"paths.npz":b"synthetic"}
        files = {"ridge/results/"+k:sha256(v).hexdigest() for k,v in data.items()}
        data["order.json"] = json.dumps(dict(analysis=analysis,files=files)).encode()
        with patch.object(plot.Path,"read_text",lambda path:data[path.name].decode()), \
             patch.object(plot.Path,"read_bytes",lambda path:data[path.name]), \
             patch.object(plot.np,"load",return_value=nullcontext(a)):
            result,controls,centers,radii = plot.read()
        self.assertAlmostEqual(controls[2],(2+2+410/200)/3)
        self.assertAlmostEqual(controls[3],(2+2+405/200)/3)
        np.testing.assert_allclose(centers[:,2],[0.,0.,.10,.15])
        fig = plot.figure(result,controls,centers,radii)
        try:
            fig.canvas.draw()
        finally:
            plot.plt.close(fig)
