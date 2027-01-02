"""Independent public order check by exact rational prices and permutation filtering."""
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

import numpy as np

from merging.order_check import (HOMES,ROUNDS,SEGMENTS,check_curve,enumerate_orders,
                                 rates,require,savings)

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT/"influence/results"


def subsets():
    """Construct the historical subset table independently of the primary code."""
    groups = [g for k in ROUNDS for g in combinations(SEGMENTS,k)]
    groups.sort(key=lambda g:sum(2**i for i in g))
    require(len(groups)==len(set(groups))==127,"subset count")
    return {s:i for i,s in enumerate(groups,8)}


def distinct(choices,matrices,tags,k):
    indices = [i for group,i in choices.items() if len(group)==k]
    maps = [tuple(tuple(matrices[w,i].ravel().tolist()) for w in HOMES) for i in indices]
    paths = [tuple(tags[w,i] for w in HOMES) for i in indices]
    return dict(groups=len(indices),matrices=len({m for group in maps for m in group}),
                joint=len(set(maps)),joint_paths=len(set(paths)),
                by_home=[len(set(col)) for col in zip(*maps,strict=True)],
                paths=[len(set(col)) for col in zip(*paths,strict=True)])


def audit(d,data,labels):
    choices = subsets()
    trace,tags,matrices = data["trace"],data["tags"],data["matrices"]
    require(trace.shape==(9,136,3) and tags.shape==(9,136) and
            matrices.shape==(9,136,16,16) and matrices.dtype==np.int16,"subset archive")
    columns = [labels.index(k) for k in ("residual_base","online_matrix","local_matrix")]
    require(columns==[125,126,127] and labels.index("influence")==129,"influence controls")
    refs = data["costs"][:,:,1][:,:,columns]
    require(np.all(refs==refs[:1]),"seed-independent controls")
    require(np.array_equal(refs[0,:,2],trace[:,-1]) and
            all(np.array_equal(trace[:,i%8],data["costs"][i,:,1,129]) for i in range(16)),
            "single-panel fits")
    orders = enumerate_orders()
    require(d["aliases"]==[distinct(choices,matrices,tags,k) for k in ROUNDS],"distinct paths")
    by_group = {s:[rates(trace[w,i]) for w in HOMES] for s,i in choices.items()}
    require(len(d["scores"])==3,"metric count")
    for metric,result in enumerate(d["scores"]):
        fees = {s:[v[metric] for v in group] for s,group in by_group.items()}
        passes,late = [],[]
        groups = [HOMES]+[[j for j in HOMES if j!=w] for w in HOMES]
        for keep,row in zip(groups,[result,*result["omitted"]],strict=True):
            controls = [sum(rates(refs[0,w,j])[metric]-fees[SEGMENTS][w] for w in keep)/len(keep)
                        for j in range(3)]
            require(row["controls"]==list(map(float,controls)),"final controls")
            late.append(min(controls)>0)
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
    files = ("influence/SCREEN.md","influence/order.py","influence/order_check.py",
             "influence/verify.py","influence/report.py","influence/screen.py","tests/test_influence_order.py",
             "merging/ORDER.md","merging/order.py","merging/order_check.py","innovation/report.py",
             "influence/results/paths.npz","influence/results/summary.json")
    require(doc["files"]=={p:sha256((ROOT/p).read_bytes()).hexdigest() for p in files},"input hashes")
    summary = json.loads((PUBLIC/"summary.json").read_text())
    require(summary["evidence"]["paths.npz"]==doc["files"]["influence/results/paths.npz"],"primary")
    with np.load(PUBLIC/"paths.npz",allow_pickle=False) as data:
        return audit(doc["analysis"],data,summary["labels"])


if __name__=="__main__":
    print("Verified order sensitivity and omissions. Positive and sustained counts",verify())
