"""Verify opportunity arithmetic and coverage using only public scalar receipts."""
import csv
from fractions import Fraction
import json
from pathlib import Path

from compare import digest
from hiring.controls import check
from predictive.score import summarize
from predictive.screen import DEST, FILES


def verify():
    d=json.loads((DEST/"summary.json").read_text())
    check(d["visits_sha256"]==digest(DEST/"visits.csv") and
          d["files"]=={k:digest(Path(k)) for k in FILES},"Unrecognized receipts")
    with (DEST/"visits.csv").open() as f:
        rows=list(csv.DictReader(f))
    calculated=summarize(rows)
    check(all(d[k]==v for k,v in calculated.items()),"Inconsistent outcomes")
    # Check the decision again with exact ratios of the reported binary64 bounds.
    lo=hi=paid=Fraction(0)
    groups={}
    for r in rows:
        groups.setdefault((r["seed"],r["world"]),set()).add(r["map_sha256"])
        if r["phase"]!="query":
            continue
        def number(key):
            return Fraction(float(r[key]))
        def base(suffix):
            return min(number(k) for k in ("pool","ada_self","ada_delay","constant"+suffix,
                                          "direct"+suffix,"spatial"+suffix,"lag64"+suffix))
        lo+=max(0,base("_lower")-number("state_value"))
        hi+=max(0,base("_value")-number("state_lower"))
        paid+=number("pool")+5504+Fraction(51200,65536)
    check(len(groups)==144 and all(len(s)==1 for s in groups.values()),"Map changed after support")
    check(lo<=hi and d["decision"]==("omit" if 50*hi<paid else
          "implement" if 50*lo>=paid else "refine") and d["decision"]!="refine","Unresolved decision")
    wake=d["wake"]
    with Path("coupled/results/states.csv").open() as f:
        states=[r["state_sha256"] for r in csv.DictReader(f) if r["seed"]=="16"]
    sample,=(r for r in rows if r["seed"]=="16" and r["phase"]=="support" and r["world"]=="0")
    check(states==wake["reconstructed"] and wake["identical_state"] and wake["matched_home_visits"]==36
          and wake["matched_donor_states"]==4 and wake["next_predictions"]==952 and
          wake["final_sha256"]==sample["final_sha256"] and wake["baseline"]==sample["baseline"] and
          wake["steps"]==2492160 and wake["cache_size"]==64, "Incomplete restart")
    check(all(r["decision"]=="refine" for r in d["attempts"][:-1]) and
          d["attempts"][-1]=={k:d[k] for k in ("steps","decision","evaluations","fits")} and
          d["total_steps"]==d["steps"]*len(d["attempts"])+wake["steps"], "Unmatched search accounting")
    return d


if __name__=="__main__":
    doc=verify()
    print(doc["decision"],doc["query"]["pooled"]["upper_pct"],doc["total_steps"])
