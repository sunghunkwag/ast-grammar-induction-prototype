"""Synthetic schedule changes, exact comparisons and independent archive checks."""
import json
import unittest

import numpy as np

from pulse import order,order_check,score


def panel():
    # Distinct parameter tables can yield identical wire paths. In this
    # example all that matters is the latest index included in a refit.
    trace = np.tile([50.,200.,400.],(9,136,1))
    tags = np.full((9,136),b"zero",dtype="S64")
    policy = np.empty((9,136),dtype="S64")
    for i,m in enumerate(order.SUBSETS):
        policy[:,i] = [f"{9*m+w:064x}" for w in range(9)]
        if m and m.bit_count()%2==0:
            j = m.bit_length()-1
            trace[:,i,-1] -= j
            tags[:,i] = str(j)
    return dict(policy=policy,trace=trace,tags=tags,rules=tags.copy(),
                final_controls=np.tile([50.,200.,400.],(9,3,1)),
                costs=np.tile([50.,200.,400.],(16,9,2,390,1)))


def paired_win(a):
    for j in (377,378,382,383,327,385,386,387):
        a["costs"][:,:,1,j,0] += 1
        a["costs"][:,:,1,j,2] += 1
    a["trace"][:,-1,0] += 1
    a["final_controls"][:,:,0] += 1
    a["trace"][:,-1,2] += 1


class PulseOrder(unittest.TestCase):
    def test_independent_archive_expansion(self):
        data = panel()
        paired_win(data)
        sets = dict(costs=data["costs"][...,:299,:],hashes=np.full((16,9,2,299),b"h",dtype="S64"))
        edits = dict(costs=data["costs"][...,[*range(7),*range(299,312)],:],
                     hashes=np.full((16,9,2,20),b"h",dtype="S64"))
        align = dict(costs=data["costs"][...,[*range(7),*range(312,325)],:],
                     hashes=np.full((16,9,2,20),b"h",dtype="S64"))
        factor = dict(costs=data["costs"][...,[*range(7),*range(338,351)],:],
                      hashes=np.full((16,9,2,20),b"h",dtype="S64"))
        horizon = dict(costs=data["costs"][...,[*range(7),*range(325,338)],:],
                       hashes=np.full((16,9,2,20),b"h",dtype="S64"))
        parse = dict(costs=data["costs"][...,[*range(7),*range(351,364)],:],
                     hashes=np.full((16,9,2,20),b"h",dtype="S64"))
        lift = dict(costs=data["costs"][...,[*range(7),*range(364,377)],:],
                    hashes=np.full((16,9,2,20),b"h",dtype="S64"))
        compact = dict(data,costs=data["costs"][...,[*range(7),*range(377,390)],:],
                       hashes=np.full((16,9,2,20),b"h",dtype="S64"))
        np.testing.assert_array_equal(order_check.expand(compact,lift,parse,factor,horizon,align,edits,sets)["costs"],data["costs"])
        lift["hashes"][3,8,0,5] = b"bad"
        with self.assertRaisesRegex(ValueError,"native mismatch"):
            order_check.expand(compact,lift,parse,factor,horizon,align,edits,sets)
        lift["hashes"].fill(b"h")
        parse["hashes"][3,8,0,5] = b"bad"
        with self.assertRaisesRegex(ValueError,"native mismatch"):
            order_check.expand(compact,lift,parse,factor,horizon,align,edits,sets)
        parse["hashes"].fill(b"h")
        factor["hashes"][1,2,1,2] = b"bad"
        with self.assertRaisesRegex(ValueError,"native mismatch"):
            order_check.expand(compact,lift,parse,factor,horizon,align,edits,sets)
        factor["hashes"].fill(b"h")
        horizon["hashes"][7,1,1,1] = b"bad"
        with self.assertRaisesRegex(ValueError,"native mismatch"):
            order_check.expand(compact,lift,parse,factor,horizon,align,edits,sets)
        horizon["hashes"].fill(b"h")
        align["hashes"][8,2,0,2] = b"bad"
        with self.assertRaisesRegex(ValueError,"native mismatch"):
            order_check.expand(compact,lift,parse,factor,horizon,align,edits,sets)
        align["hashes"].fill(b"h")
        edits["hashes"][8,2,0,1] = b"bad"
        with self.assertRaisesRegex(ValueError,"native mismatch"):
            order_check.expand(compact,lift,parse,factor,horizon,align,edits,sets)
        edits["hashes"].fill(b"h")
        compact["hashes"][12,8,1,6] = b"bad"
        with self.assertRaisesRegex(ValueError,"native mismatch"):
            order_check.expand(compact,lift,parse,factor,horizon,align,edits,sets)
        compact["hashes"].fill(b"h")
        compact["costs"][12,8,1,6,1] += 1
        with self.assertRaisesRegex(ValueError,"native mismatch"):
            order_check.expand(compact,lift,parse,factor,horizon,align,edits,sets)

    def test_exact_aliases_and_interventions(self):
        a = panel()
        result = json.loads(json.dumps(order.analyze(a)))
        self.assertTrue(result["chronological"])
        self.assertFalse(result["robust"])
        self.assertTrue(result["late"])
        self.assertFalse(result["paired_late"])
        self.assertFalse(result["joint"])
        self.assertEqual([r["groups"] for r in result["aliases"]],[28,70,28,1])
        self.assertEqual([r["tables"] for r in result["aliases"]],[252,630,252,9])
        self.assertEqual([r["joint_members"] for r in result["aliases"]],[7,5,3,1])
        self.assertEqual([r["joint_paths"] for r in result["aliases"]],[7,5,3,1])
        self.assertEqual(result["scores"][2]["controls"],[.07]*8)
        checked = order_check.audit(result,a,score.LABELS)
        self.assertEqual(len(checked),4)
        self.assertEqual(checked[0],checked[1])
        self.assertEqual(checked[1],checked[2])
        self.assertEqual(checked[3],(0,0))
        report = order.render(dict(analysis=result,elapsed_s=1,cpu_s=1))
        self.assertIn("2,520",report)
        self.assertIn("Without weather",report)
        self.assertIn("Local | Replay | Level | Blend | Axis | Shuffled | Independent | Reset",report)
        self.assertIn("R4 vs shuffled",report)
        self.assertIn("Paired vs reset",report)
        self.assertIn("test_pulse_order.py",report)
        # All table rows, headers and alignment markers must have the same width.
        for paragraph in report.split("\n\n"):
            if paragraph.startswith("|"):
                self.assertEqual(len({line.count("|") for line in paragraph.splitlines()}),1)
        result["scores"][0]["omitted"][3]["controls"][0] += 1
        with self.assertRaisesRegex(ValueError,"final controls"):
            order_check.audit(result,a,score.LABELS)

    def test_distinct_decisions_can_yield_the_same_forecast(self):
        # Different individual width paths may produce identical mixed forecasts.
        # This must increase the width path count without changing the forecast count.
        a = panel()
        first = order.SUBSETS.index(5)
        a["rules"][0,first] = b"changed"
        result = order.aliases(a,2)
        self.assertEqual(result["joint"],28)
        self.assertEqual(result["joint_members"],8)
        self.assertEqual(result["joint_paths"],7)
        self.assertEqual(result["members"],[8]+[7]*8)
        self.assertEqual(result["paths"],[7]*9)
        self.assertEqual(result,order_check.distinct(order_check.subsets(),a["policy"],
                                                     a["tags"],a["rules"],2))

    def test_one_home_cannot_qualify_late_advantage(self):
        a = panel()
        paired_win(a)
        a["final_controls"][:,2,2] -= 7
        a["final_controls"][3,2,2] += 9
        result = order.analyze(a)
        self.assertEqual(result["scores"][2]["controls"],[.08]*5+[.07,.07,.01])
        self.assertEqual(result["scores"][2]["omitted"][3]["controls"],[.08]*5+[.07,.07,0])
        self.assertTrue(result["paired_late"])
        self.assertFalse(result["late"])
        self.assertFalse(result["joint"])
        order_check.audit(result,a,score.LABELS)

    def test_matched_local_is_required(self):
        a = panel()
        a["trace"][:,-1,2] -= 7
        a["costs"][:,:,1,377,2] -= 7
        a["costs"][:,:,1,268,2] += 10
        result = order.analyze(a)
        self.assertEqual(result["scores"][2]["controls"],[0]+[.07]*7)
        self.assertFalse(result["late"])
        result["late"] = True
        with self.assertRaisesRegex(ValueError,"late criterion"):
            order_check.audit(result,a,score.LABELS)

    def test_matched_controls_have_different_historical_volumes(self):
        a = panel()
        paired_win(a)
        a["final_controls"][:,:,2] += [-7.,0.,-6.]
        result = order.analyze(a)
        self.assertTrue(result["paired_late"])
        self.assertFalse(result["late"])
        self.assertEqual(result["scores"][2]["controls"],[.08]*5+[0,.07,.01])
        self.assertEqual(result["paired_controls"],[[.01]*8]*10)
        a["final_controls"][:,0,2] += 1
        a["costs"][:,:,1,387,2] -= 1
        a["costs"][:,2,1,387,2] += 2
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

    def test_early_ties_disqualify_either_fit(self):
        a = panel()
        paired_win(a)
        a["final_controls"][:,0,0] -= 1
        a["final_controls"][3,0,0] += 9
        result = order.analyze(a)
        self.assertEqual(result["paired_early_controls"],[[.04]*8]*10)
        self.assertEqual(result["scores"][3]["controls"],[.04]*8)
        self.assertEqual(result["scores"][3]["omitted"][3]["controls"][-3],0)
        self.assertTrue(result["paired_early"] and result["late"] and result["paired_late"])
        self.assertFalse(result["early"])
        self.assertFalse(result["joint"])
        order_check.audit(result,a,score.LABELS)

        a["final_controls"][:,0,0] += 1
        a["costs"][:,:,1,387,0] -= 1
        a["costs"][:,5,1,387,0] += 6
        result = order.analyze(a)
        self.assertTrue(result["early"])
        self.assertGreater(result["paired_early_controls"][0][-1],0)
        self.assertEqual(result["paired_early_controls"][6][-1],0)
        self.assertFalse(result["paired_early"])
        self.assertFalse(result["joint"])
        order_check.audit(result,a,score.LABELS)
        result["paired_early"] = True
        with self.assertRaisesRegex(ValueError,"paired early criterion"):
            order_check.audit(result,a,score.LABELS)

    def test_opening_omission_one_ulp(self):
        a = panel()
        paired_win(a)
        a["costs"][:,:,1,383,0] = 50
        a["costs"][:,:2,1,383,0] = np.nextafter(50.,51.)
        result = order.analyze(a)
        self.assertTrue(result["joint"])
        self.assertGreater(result["paired_early_controls"][1][3],0)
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
        paired_win(a)
        for i,m in enumerate(order.SUBSETS):
            if m and m.bit_count()%2==0:
                a["trace"][:,i,2] = 400-m.bit_count()
        result = order.analyze(a)
        self.assertTrue(result["robust"])
        self.assertTrue(result["joint"])
        self.assertEqual(order_check.audit(result,a,score.LABELS),[(2520,2520)]*3+[(0,0)])
        result["joint"] = False
        with self.assertRaisesRegex(ValueError,"joint criterion"):
            order_check.audit(result,a,score.LABELS)

    def test_reject_seed_dependent_controls_and_corrupted_fits(self):
        a = panel()
        a["costs"][8,3,1,327,2] += 1
        with self.assertRaisesRegex(ValueError,"Seed-dependent"):
            order.analyze(a)
        a = panel()
        a["costs"][8,3,1,385,2] += 1
        with self.assertRaisesRegex(ValueError,"Duplicate panel"):
            order.analyze(a)
        a = panel()
        a["trace"][3,1,2] += 1
        with self.assertRaisesRegex(ValueError,"Primary fit"):
            order.analyze(a)
        a = panel()
        a["final_controls"][2,1,1] = np.nan
        with self.assertRaisesRegex(ValueError,"Missing final Pulse"):
            order.analyze(a)
        a = panel()
        result = order.analyze(a)
        a["policy"][0] = a["policy"][1]
        with self.assertRaisesRegex(ValueError,"distinct paths"):
            order_check.audit(result,a,score.LABELS)
