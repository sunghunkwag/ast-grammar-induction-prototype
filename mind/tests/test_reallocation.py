"""Verify causal replay, loss masking and full donor-step accounting."""
import json
import math
from pathlib import Path
import unittest
from compare import digest
from judge.referee import Session
from judge.reallocate import schedule, split_loss
from replay_report import compute, read, report


class Solo(unittest.TestCase):
    def test_cyclic_replay_precedes_only_unseen_data(self):
        fresh = Path("core/mind.c").read_bytes()[:200]
        for g in (1,2):
            tape, mask = schedule(fresh,g)
            self.assertEqual(len(tape),200+2304*g)
            self.assertEqual(sum(mask),200)
            seen = b""
            for i,(byte,score) in enumerate(zip(tape,mask)):
                if score:
                    self.assertEqual(byte,fresh[len(seen)])
                    if len(seen) and len(seen)%8 == 0:
                        self.assertEqual(tape[i-8:i],seen[-8:])
                        self.assertEqual(tape[i-96*g:i],(seen*24)[-96*g:])
                    seen += bytes([byte])
            self.assertEqual(fresh,seen)
            other = fresh[:80]+Path("core/mind.h").read_bytes()[:120]
            self.assertEqual(tape[:80+10*96*g],schedule(other,g)[0][:80+10*96*g])

    def test_scoring_and_context_match_before_first_replay(self):
        binary = Path("build/learner")
        data = Path("core/mind.h").read_bytes()[:200]
        tape, mask = schedule(data,1)
        with Session(binary,3,8) as cold, Session(binary,3,8) as solo:
            cold.configure(1)
            solo.configure(1)
            control = cold.score(data,9,trace=True)
            observed = solo.score(tape,9,trace=True)
        self.assertEqual(control["probs"][:64], observed["probs"][:64])
        new,repeats,total = split_loss(tape,mask,observed["probs"])
        self.assertEqual(total,observed["raw_bits"])
        self.assertTrue(math.isclose(new+repeats,total))
        with self.assertRaises(ValueError):
            split_loss(tape,mask,observed["probs"][:-1])

    def test_full_budget_and_immutable_totals(self):
        saved = json.loads(Path("results/reallocation.json").read_text())
        path = Path("results/reallocation.csv")
        self.assertEqual(digest(path),saved["files"]["build/reallocation.csv"])
        solo = read(path)
        old = read(Path("results/paired.csv"))
        actual = compute(solo,old)
        self.assertEqual(actual,saved["results"])
        self.assertEqual(report(actual),Path("results/REALLOCATION.md").read_text())
        for g,r in actual.items():
            self.assertEqual(r["steps_per_birth"],(200+2304*int(g))*128)
            self.assertAlmostEqual(r["replay_minus_shared"]["mean"],r["raw"]["replay"]-r["raw"]["shared"])
            self.assertAlmostEqual(r["shared_with_all_donor_programs"]-r["charged"]["shared"],46.08*int(g))
            self.assertAlmostEqual(r["shared_with_amortized_programs"]-r["charged"]["shared"],7.68*int(g))
        with self.assertRaises(ValueError):
            compute(solo[1:],old)
        solo[0]["steps"] -= 1
        with self.assertRaises(ValueError):
            compute(solo,old)


if __name__ == "__main__":
    unittest.main()
