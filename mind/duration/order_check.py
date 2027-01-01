"""Independent public order check by exact rational prices and permutation filtering."""
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from merging.order_check import (HOMES,ROUNDS,SEGMENTS,check_curve,distinct,enumerate_orders,
                                 fits,rates,require,savings)

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT/"duration/results"


def audit(d,data,labels):
    choices = fits(data["training"])
    trace,tags,grown = data["trace"],data["tags"],data["grown_masks"]
    columns = [labels.index(k) for k in ("private_hazard","memoryless_age","local_duration")]
    require(columns==[83,77,86],"duration controls")
    refs = data["costs"][:,:,1][:,:,columns]
    require(np.all(refs==refs[:1]),"seed-independent controls")
    require(np.array_equal(grown.T,[choices[SEGMENTS[:k]] for k in ROUNDS]),"chronological fits")
    orders = enumerate_orders()
    require(d["aliases"]==[distinct(choices,tags,k) for k in ROUNDS],"distinct paths")
    by_group = {s:[rates(trace[w,1,m]) for w,m in enumerate(ms)] for s,ms in choices.items()}
    require(len(d["scores"])==3,"metric count")
    for metric,result in enumerate(d["scores"]):
        fees = {s:[v[metric] for v in group] for s,group in by_group.items()}
        passes,late = [],[]
        groups = [HOMES]+[[j for j in HOMES if j!=w] for w in HOMES]
        for keep,row in zip(groups,[result,*result["omitted"]],strict=True):
            controls = [sum(rates(refs[0,w,j])[metric]-fees[SEGMENTS][w] for w in keep)/len(keep)
                        for j in range(3)]
            require(row["controls"]==list(map(float,controls)),"final controls")
            late.append(min(controls[0],controls[2])>0)
            passes.append(check_curve(row,orders,fees,keep))
        if metric==0:
            x,y,z = savings([sum(fees[SEGMENTS[:k]]) for k in ROUNDS])
            require((0<x<=y<=z) is d["chronological"],"chronological criterion")
            require(all(passes) is d["robust"],"overall robustness")
        if metric==2:
            require(all(late) is d["late"],"late criterion")
    return [(row["positive"],row["nonshrinking"]) for row in d["scores"]]


def verify():
    doc = json.loads((PUBLIC/"order.json").read_text())
    files = ("duration/ORDER.md","duration/SCREEN.md","duration/order.py","duration/order_check.py",
             "duration/verify.py","duration/screen.py","tests/test_duration_order.py",
             "merging/ORDER.md","merging/order.py","merging/order_check.py","innovation/report.py",
             "duration/results/paths.npz","duration/results/summary.json")
    require(doc["files"]=={p:sha256((ROOT/p).read_bytes()).hexdigest() for p in files},"input hashes")
    summary = json.loads((PUBLIC/"summary.json").read_text())
    require(summary["evidence"]["paths.npz"]==doc["files"]["duration/results/paths.npz"],"primary")
    with np.load(PUBLIC/"paths.npz",allow_pickle=False) as data:
        return audit(doc["analysis"],data,summary["labels"])


if __name__=="__main__":
    print("Verified order sensitivity and omissions. Positive and sustained counts",verify())
