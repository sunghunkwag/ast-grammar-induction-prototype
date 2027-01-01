"""Verify the reconstructed research artifact without rerunning training."""
import csv
import json
from pathlib import Path

from compare import digest
from fusion.diversity import describe
from fusion.intervene import analyze as decomposition
from fusion.results import audit,costs,render,retention,standalone
from fusion.run import protocol
from fusion.screen import DEST,verify as screen
from fusion.speed import provenance
from fusion.stats import analyze
from hiring.controls import check


def read(name):
    with (DEST/f"{name}.csv").open() as f:
        return list(csv.DictReader(f))


def document(name):
    return json.loads((DEST/f"{name}.json").read_text())


def verify():
    s = screen()
    d = document("study")
    check(s["eligible"] and protocol()==d["files"],"Incorrect qualification or build")
    for p,h in d["evidence"].items():
        check(digest(DEST/p)==h,"Evidence changed")
    targets = read("targets")
    result = analyze(targets)
    for g,row in result["generations"].items():
        for arm,v in row["arms"].items():
            v["standalone_bpb"] = standalone(v["raw_bpb"]["200"],int(g),arm)
    check(all(d[k]==v for k,v in result.items()),"Changed development verdict")
    check(retention(read("retention"))==d["retention"],"Changed retention")
    check(describe(read("traces"),read("states"),targets)==d["diversity"],"Changed diversity")
    check(costs(read("work"))==d["work"],"Changed cost")
    check(audit(targets,read("traces"),read("donors"))==d["audit"],"Changed calibration")
    x = document("intervention")
    for p,h in x["files"].items():
        check(digest(Path(p))==h,"Changed intervention file")
    check(decomposition(read("intervention"))==x["results"],"Changed diagnostic")
    check(render(d,x)==(DEST/"RESULTS.md").read_text(),"Changed report")
    speed = document("speed")
    check(all(speed[k]==v for k,v in provenance().items()),"Changed timing program")
    timing = [r for a in ("joint","pool") for r in speed[a]["trials"]]
    cap = document("restore")
    check(cap["matched_donor_states"]==4 and cap["identical_state"] and
          len(cap["verified_births"])==3 and cap["next_predictions"]==512,"Restore record")
    totals = dict(screen=s,calibration=document("controls"),experiment=d["work"]["total"],
                  intervention=x,restore=cap,timing=dict(steps=sum(r["steps"] for r in timing),
                                                         cpu_seconds=sum(r["cpu_s"] for r in timing)))
    return dict(stages={k:{m:v[m] for m in ("steps","cpu_seconds")} for k,v in totals.items()},
                steps=sum(v["steps"] for v in totals.values()),
                cpu_seconds=sum(v["cpu_seconds"] for v in totals.values()),
                active_generations=64,methods_passing=result["qualified"],
                target_rows=len(targets),source_digests=len(d["files"]),**d["audit"])


if __name__=="__main__":
    print(json.dumps(verify(),indent=2))
