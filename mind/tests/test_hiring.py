"""Offline evidence checks and causal tests against the actual hired executable."""
import csv
from hashlib import sha256
import json
from math import fsum
from pathlib import Path
from statistics import fmean
import unittest

from judge.hiring import Trial
from judge.referee import ProtocolError
from hiring.report import DEST, render, ledger
from hiring.stats import analyze


class CausalHiring(unittest.TestCase):
    def test_suffix_and_restart_during_solo_replay(self):
        data = Path("core/mind.c").read_bytes()[:200]
        changed = bytearray(data)
        changed[72] ^= 128
        with Trial(7001,arm="solo",replay=4) as a, Trial(7001,arm="solo",replay=4) as b:
            a.score(data[:64],0)
            prefix = a.snapshot()
            left = a.score(data[64:],0,True)
            right = b.score(bytes(changed),0,True)
            # Cover the very first changed bit as well as the earlier predictions.
            self.assertEqual(left["pairs"][:65],right["pairs"][512:577])
            with Trial(7001,prefix) as c:
                self.assertEqual(c.score(data[64:],0,True),left)
                self.assertEqual(c.snapshot(),a.snapshot())

    def test_inherited_rule_changes_votes_without_changing_base(self):
        donor = Path("core/mind.c").read_bytes()[:512]
        unseen = Path("core/mind.h").read_bytes()[:200]
        with Trial(8000) as prior:
            prior.score(donor,0)
            state = prior.snapshot()
        with Trial(8000,state,"full") as full, Trial(8000,state,"local") as local:
            self.assertNotEqual(full.rule(),local.rule())
            a=full.score(unseen,9,True)
            b=local.score(unseen,9,True)
            self.assertEqual([p[1] for p in a["pairs"]],[p[1] for p in b["pairs"]])
            self.assertNotEqual(a["pairs"],b["pairs"])
            self.assertEqual(full.snapshot()[:3258032],local.snapshot()[:3258032])

    def test_target_branch_cannot_reopen_a_donor(self):
        with Trial(7002) as train:
            train.score(b"a",0)
            state = train.snapshot()
        with self.assertRaises(ProtocolError):
            with Trial(7002,state,"full") as fork:
                fork.score(b"b",0)
        with self.assertRaises(ValueError):
            Trial(7002,state,"solo",replay=1)


class Evidence(unittest.TestCase):
    def test_reprice_all_records_and_recover_same_seed_decision(self):
        saved = json.loads((DEST/"summary.json").read_text())
        for name,digest in saved["evidence"].items():
            self.assertEqual(sha256((DEST/name).read_bytes()).hexdigest(),digest)
        with (DEST/"targets.csv").open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(render(saved),(DEST/"RESULTS.md").read_text())
        for g,row in saved["generations"].items():
            for arm,v in row["arms"].items():
                visits = 0 if arm=="solo" else int(g)*9/6
                program = 1024 if arm=="legacy" else 1536
                work = v.pop("steps_per_birth")
                self.assertEqual(work,128*(200+2304*int(g)))
                independent = v["raw_bpb"]["200"]+((1+visits)*program+work/65536)/200
                self.assertAlmostEqual(v.pop("charged_amortized"),independent)
        for key,value in analyze(rows).items():
            self.assertEqual(value,saved[key])
        # Independent aggregation with the averaging order reversed.
        qual=[]
        for seed in range(1,17):
            mean=[]
            for generation in range(1,5):
                group=[r for r in rows if r["arm"]=="full" and int(r["seed"])==seed
                       and int(r["generation"])==generation]
                self.assertEqual(len(group),6)
                mean.append(fmean(float(r[k])/n for k,n in
                            (("prefix25",25),("prefix100",100),("raw_bits",200)) for r in group))
            x,y,z=[a-b for a,b in zip(mean,mean[1:])]
            if 0<x<=y<=z:
                qual.append(seed)
        self.assertEqual(qual,saved["learning"]["full"]["qualifying_seeds"])

    def test_distinguish_physical_and_allocated_work(self):
        with (DEST/"work.csv").open() as f:
            rows=[{k:(v if k=="stage" else float(v)) for k,v in r.items()} for r in csv.DictReader(f)]
        d=ledger(rows)
        self.assertEqual(d,json.loads((DEST/"summary.json").read_text())["work"])
        self.assertEqual(d["total"]["steps"],16*(4*2304+4*6*7*200+6*2304*10)*128)
        with (DEST/"targets.csv").open() as f:
            targets=list(csv.DictReader(f))
        budgets={fsum(int(r["steps"]) for r in targets if r["arm"]==arm)
                 for arm in {r["arm"] for r in targets}}
        self.assertEqual(budgets,{d["solo"]["steps"]})
        rows[0]["steps"] -= 16
        with self.assertRaises(ValueError):
            ledger(rows)

    def test_restore_covers_the_published_training_state(self):
        report=json.loads((DEST/"restore.json").read_text())
        with (DEST/"states.csv").open() as f:
            last=list(csv.DictReader(f))[-1]
        self.assertEqual((report["seed"],report["matched_donor_states"]),(16,4))
        self.assertEqual(report["state_sha256"],last["state_sha256"])
        self.assertTrue(report["identical_state"])
        self.assertNotEqual(report["after_sha256"],report["state_sha256"])
        self.assertEqual(report["next_predictions"],512)


if __name__ == "__main__":
    unittest.main()
