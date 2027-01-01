"""Audit registered minima and gate from compact aggregates, without raw data."""
import csv
from fractions import Fraction
import json
from math import fsum
from pathlib import Path

import numpy as np

from compare import digest
from graft.screen import DEST, FILES
from graft.score import summarize
from hiring.controls import check


def verify():
    doc=json.loads((DEST/"summary.json").read_text())
    check(doc["files"]=={k:digest(Path(k)) for k in FILES} and
          doc["evidence"]=={k:digest(DEST/k) for k in ("visits.csv","costs.npz")},"Evidence drift")
    with (DEST/"visits.csv").open() as f:
        rows=list(csv.DictReader(f))
    summary=summarize(rows)
    check(all(doc[k]==v for k,v in summary.items()),"Summary mismatch")
    with np.load(DEST/"costs.npz",allow_pickle=False) as archive:
        branches,totals=archive["branches"],archive["totals"]
    check(branches.shape==(144,128,3) and totals.shape==(144,256) and
          np.all(np.isfinite(branches)) and np.all(np.isfinite(totals)) and
          np.all(branches>=0) and np.all(totals>0) and np.all(branches[:,:,2]<=branches[:,:,:2].min(axis=2)),
          "Bad resident cost table")
    saved=paid=Fraction(0)
    for row,table,total in zip(rows,branches,totals,strict=True):
        a,b,best=map(fsum,table.T)
        bank=fsum(min(x,y) for x,y,z in table)
        global_cost=min(total)
        check(abs(a-total[0])<1e-8 and abs(b-total[-1])<1e-8 and
              np.count_nonzero(table[:,2])==int(row["occupied"]),"Inconsistent branches")
        for key,value in dict(transfer=a,cold=b,global_mask=global_cost,bank=bank,oracle=best).items():
            check(abs(float(row[key])-value)<1e-8,"Inconsistent "+key)
        ref=min(float(row["pool"]),float(row["ada_delay"]),a,b,global_cost,bank)
        saved+=max(0,Fraction(ref)-Fraction(best))
        paid+=Fraction(float(row["pool"]))+5504+Fraction(51200,65536)
    check(doc["decision"]==("implement" if 50*saved>=paid else "omit") and
          abs(float(100*saved/paid)-doc["pooled"]["opportunity_pct"])<1e-8,"Gate mismatch")
    wake=doc["wake"]
    row,=(r for r in rows if r["seed"]=="16" and r["world"]=="0")
    check(wake["seed"]==16 and wake["matched"] and wake["next_predictions"]==952 and
          wake["trace"]==row["support_trace"] and wake["state"]==row["support_state"] and
          wake["steps"]==132864 and doc["steps_with_wake"]==29624064 and
          doc["mask_forecasts"]==117964800 and doc["mask_context_additions"]==412876800,
          "Work or restart mismatch")
    return doc


if __name__=="__main__":
    result=verify()
    print(result["decision"],result["pooled"]["opportunity_pct"],result["steps_with_wake"])
