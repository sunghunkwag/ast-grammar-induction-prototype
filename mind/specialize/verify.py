"""Recompute tree minima recursively, independently of the level-order optimizer."""
import csv
from fractions import Fraction
import json
from math import isclose
from pathlib import Path

import numpy as np

from compare import digest
from hiring.controls import check
from specialize.screen import FILES, DEST
from specialize.score import summarize


def minimum(table,i=0,private=False):
    stop=min(table[i,int(private):])
    if i*2+1>=len(table):
        return float(stop)
    return min(float(stop),minimum(table,2*i+1,private)+minimum(table,2*i+2,private))


def verify():
    doc=json.loads((DEST/"summary.json").read_text())
    check(doc["files"]=={k:digest(Path(k)) for k in FILES} and
          doc["evidence"]=={k:digest(DEST/k) for k in ("visits.csv","node_costs.npz")},"Evidence drift")
    with (DEST/"visits.csv").open() as f:
        rows=list(csv.DictReader(f))
    summary=summarize(rows)
    check(all(doc[k]==v for k,v in summary.items()),"Summary mismatch")
    with np.load(DEST/"node_costs.npz",allow_pickle=False) as archive:
        tables=archive["costs"]
    check(tables.shape==(144,255,3) and np.all(np.isfinite(tables)) and np.all(tables>=0),
          "Bad node costs")
    saved=paid=Fraction(0)
    for row,table in zip(rows,tables,strict=True):
        for name,col in (("pool",0),("cold",1)):
            check(isclose(float(row[name]),table[0,col],rel_tol=0,abs_tol=1e-8)
                  and np.allclose(table[:127,col],table[1::2,col]+table[2::2,col],
                                  rtol=0,atol=1e-8),"Inconsistent branch totals")
        shared=minimum(table)
        private=minimum(table,private=True)
        check(abs(shared-float(row["oracle"]))<1e-8 and
              abs(private-float(row["private"]))<1e-8 and abs(min(table[0])-float(row["root"]))<1e-8,
              "Decision tree discrepancy")
        ref=min(private,*(float(row[k]) for k in ("pool","cold","ada_delay","transfer")))
        saved+=max(0,Fraction(ref)-Fraction(shared))
        paid+=Fraction(float(row["pool"]))+5504+Fraction(51200,65536)
    check(doc["decision"]==("implement" if 50*saved>=paid else "omit") and
          abs(float(100*saved/paid)-doc["pooled"]["opportunity_pct"])<1e-8,"Gate mismatch")
    wake=doc["wake"]
    row,=(r for r in rows if r["seed"]=="16" and r["world"]=="0")
    check(wake["seed"]==16 and wake["matched"] and wake["next_predictions"]==952 and
          wake["trace"]==row["support_trace"] and wake["state"]==row["support_state"] and
          wake["steps"]==132864 and doc["steps_with_wake"]==29624064,"Wake discrepancy")
    return doc


if __name__=="__main__":
    result=verify()
    print(result["decision"],result["pooled"]["opportunity_pct"],result["steps_with_wake"])
