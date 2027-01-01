"""Published evidence, restoration and production wire checks for causal trust."""
import csv
from hashlib import sha256
import json
from pathlib import Path
from statistics import fmean
import unittest

from judge.trust import TrustSession
from trust.report import render, totals
from trust.screen import summarize, DEST
from trust.stats import analyze, SEEDS


def read_csv(name):
    with (DEST/name).open() as f:
        rows=list(csv.DictReader(f))
    return [{k:(v if k in ("stage","arm") or "sha256" in k or "_hex" in k else
                int(v) if v.isdecimal() else float(v)) for k,v in r.items()} for r in rows]


class TrustEvidence(unittest.TestCase):
    def test_home_diagnostics(self):
        saved=json.loads((DEST/"screen.json").read_text())
        for name,expected in saved["evidence"].items():
            self.assertEqual(sha256((DEST/name).read_bytes()).hexdigest(),expected)
        rebuilt=summarize(read_csv("home.csv"),read_csv("groups.csv"))
        rebuilt=json.loads(json.dumps(rebuilt))
        for key,value in rebuilt.items():
            self.assertEqual(value,saved[key])

    def test_decision_and_charges(self):
        saved=json.loads((DEST/"summary.json").read_text())
        self.assertEqual(render(saved),(DEST/"RESULTS.md").read_text())
        for name,expected in saved["evidence"].items():
            self.assertEqual(sha256((DEST/name).read_bytes()).hexdigest(),expected)
        targets=read_csv("targets.csv")
        self.assertEqual(len(targets),4224)
        for g,r in saved["generations"].items():
            means=r.pop("mean_trust")
            self.assertTrue(0<means<1)
            for name,v in r["arms"].items():
                price=v.pop("standalone_bpb")
                self.assertGreater(price,v["raw_bpb"]["200"])
                if name=="joint":
                    self.assertAlmostEqual(price,v["charged_bpb"]+(int(g)*9*3456/6-
                        int(g)*2304*256*(5/6)/65536)/200)
                if name=="solo_blend":
                    self.assertAlmostEqual(price,v["charged_bpb"])
        for key,value in analyze(targets).items():
            self.assertEqual(value,saved[key])
        # Recompute the simultaneous requirement in a second averaging order.
        qualified=[]
        for seed in SEEDS:
            costs=[]
            for g in range(1,5):
                items=[r for r in targets if r["seed"]==seed and
                       r["generation"]==g and r["arm"]=="joint"]
                self.assertEqual(len(items),6)
                costs.append(fmean(r[col]/n for col,n in
                           (("prefix25",25),("prefix100",100),("raw_bits",200)) for r in items))
            x,y,z=[a-b for a,b in zip(costs,costs[1:])]
            if 0<x<=y<=z:
                qualified.append(seed)
        self.assertEqual(saved["learning"]["joint"]["qualifying_seeds"],qualified)

    def test_work_and_checkpoint(self):
        work=read_csv("work.csv")
        d=totals(work)
        self.assertEqual(d,json.loads((DEST/"summary.json").read_text())["work"])
        self.assertEqual(d["total"]["steps"],16*256*(4*2304+2*4*1200+6*2304*10))
        work[0]["steps"]-=32
        with self.assertRaises(ValueError):
            totals(work)
        restore=json.loads((DEST/"restore.json").read_text())
        self.assertEqual(restore["state_sha256"],read_csv("states.csv")[-1]["state_sha256"])
        self.assertEqual(restore["matched_donor_states"],4)
        self.assertEqual(restore["next_predictions"],512)
        self.assertTrue(restore["identical_state"])
        self.assertNotEqual(restore["state_sha256"],restore["after_sha256"])

    def test_all_published_components(self):
        with Path("hiring/results/targets.csv").open() as f:
            old={(int(r["seed"]),int(r["generation"]),int(r["world"]),r["arm"]):r
                 for r in csv.DictReader(f)}
        for r in read_csv("traces.csv"):
            key=r["seed"],r["generation"],r["world"]
            solo=r["stage"]=="solo"
            self.assertEqual(r["a_sha256"],old[*key,"solo" if solo else "full"]["trace_sha256"])
            if not solo:
                self.assertEqual(r["b_sha256"],old[*key,"cold"]["trace_sha256"])
        for r in read_csv("targets.csv"):
            if r["arm"] in ("transfer","cold","solo"):
                name="full" if r["arm"]=="transfer" else r["arm"]
                ref=old[r["seed"],r["generation"],r["world"],name]
                for k in ("prefix25","prefix100","raw_bits"):
                    self.assertEqual(r[k],float(ref[k]))


class TrustNative(unittest.TestCase):
    def test_replay_suffix_and_midstream_restore(self):
        source=Path("core/mind.c").read_bytes()[:200]
        other=bytearray(source)
        other[87]^=128
        with TrustSession(203,fork=True,replay=4) as a, TrustSession(203,fork=True,replay=4) as b:
            a.score(source[:49],0)
            snap=a.snapshot()
            x=a.score(source[49:],0,True)
            y=b.score(bytes(other),0,True)
            self.assertEqual(x["packets"][:38*8+1],y["packets"][49*8:87*8+1])
            with TrustSession(203,snap) as c:
                self.assertEqual(x,c.score(source[49:],0,True,pipelined=False))
                self.assertEqual(a.snapshot(),c.snapshot())

    def test_gate_freeze_and_bounds(self):
        data=Path("core/mind.c").read_bytes()
        with TrustSession(708) as d:
            d.score(data[:512],0)
            d.score(data[512:1024],1)
            state=d.snapshot()
        with TrustSession(708,state,fork=True) as learner:
            init=learner.heads()
            result=learner.score(data[1030:1230],2,True)
            self.assertEqual(init[4],bytes(96))
            self.assertEqual(init[0],init[5])
            self.assertEqual(init[5],learner.heads()[5])
            self.assertNotEqual(init[0],learner.heads()[0])
            for packet in result["packets"]:
                low,high=sorted(packet[7:9])
                self.assertTrue(all(low<=v<=high for v in packet[:7]))


if __name__=="__main__":
    unittest.main()
