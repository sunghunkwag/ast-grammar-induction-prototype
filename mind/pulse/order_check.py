"""Independent public order check by exact rational prices and permutation filtering."""
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

import numpy as np

from merging.order_check import (HOMES,ROUNDS,SEGMENTS,check_curve,enumerate_orders,
                                 rates as base_rates,require,savings)

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT/"pulse/results"


def rates(row):
    return (*base_rates(row),Fraction.from_float(float(row[0]))/25)


def subsets():
    """Construct the historical subset table independently of the primary code."""
    groups = [g for k in ROUNDS for g in combinations(SEGMENTS,k)]
    groups.sort(key=lambda g:sum(2**i for i in g))
    require(len(groups)==len(set(groups))==127,"subset count")
    return {s:i for i,s in enumerate(groups,8)}


def distinct(choices,policy,tags,rules,k):
    indices = [i for group,i in choices.items() if len(group)==k]
    maps = [tuple(policy[w,i] for w in HOMES) for i in indices]
    members = [tuple(rules[w,i] for w in HOMES) for i in indices]
    paths = [tuple(tags[w,i] for w in HOMES) for i in indices]
    return dict(groups=len(indices),tables=len({m for group in maps for m in group}),
                joint=len(set(maps)),joint_paths=len(set(paths)),
                by_home=[len(set(col)) for col in zip(*maps,strict=True)],
                members=[len(set(col)) for col in zip(*members,strict=True)],joint_members=len(set(members)),
                paths=[len(set(col)) for col in zip(*paths,strict=True)])


def audit(d,data,labels):
    choices = subsets()
    costs = data["costs"]
    trace,tags,policy = data["trace"],data["tags"],data["policy"]
    require(trace.shape==(9,136,3) and tags.shape==(9,136) and
            policy.shape==(9,136) and policy.dtype==np.dtype("S64"),"subset archive")
    require(costs.shape==(16,9,2,390,3) and data["final_controls"].shape==(9,3,3),
            "panel dimensions")
    names = ["Local","Replay","Level","Blend","Axis","Shuffled","Independent","Reset"]
    require(d["control_names"]==names,"control names")
    indices = [labels.index("axis_horizon" if name=="Axis" else name.lower().replace(" ","_")+"_pulse") for name in names]
    require(indices==[377,378,382,383,327,385,386,387] and labels.index("pulse")==384,"pulse controls")
    columns = indices[:5]
    paired_prices = costs[:,:,1][:,:,indices]
    require(np.array_equal(paired_prices[:8],paired_prices[8:]),"panel duplication")
    refs = costs[:,:,1][:,:,columns]
    require(np.all(refs==refs[:1]),"seed-independent controls")
    require(np.array_equal(refs[0,:,0],trace[:,-1]) and
            all(np.array_equal(trace[:,i%8],costs[i,:,1,384]) for i in range(16)),
            "single-panel fits")
    ref = np.concatenate((refs[0],data["final_controls"]),axis=1)
    groups = [HOMES]+[[j for j in HOMES if j!=w] for w in HOMES]
    decisions = []
    for metric,window,key in ((3,"early","paired_early_controls"),(2,"late","paired_controls")):
        paired = [[] for group in groups]
        signs = []
        for j in indices:
            gains = [sum(rates(costs[i,w,1,j])[metric]-rates(trace[w,i%8])[metric]
                         for i in range(16)) for w in HOMES]
            for keep,row in zip(groups,paired,strict=True):
                saving = sum(gains[w] for w in keep)/(16*len(keep))
                signs.append(saving>0)
                row.append(float(saving))
        require(all(signs) is d["paired_"+window],f"paired {window} criterion")
        require(paired==d[key],"paired controls")
        decisions.append(all(signs))
    orders = enumerate_orders()
    require(d["aliases"]==[distinct(choices,policy,tags,data["rules"],k) for k in ROUNDS],"distinct paths")
    by_group = {s:[rates(trace[w,i]) for w in HOMES] for s,i in choices.items()}
    require(len(d["scores"])==4,"metric count")
    for metric,result in enumerate(d["scores"]):
        fees = {s:[v[metric] for v in group] for s,group in by_group.items()}
        passes,signs = [],[]
        for keep,row in zip(groups,[result,*result["omitted"]],strict=True):
            controls = [sum(rates(ref[w,j])[metric]-fees[SEGMENTS][w] for w in keep)/len(keep)
                        for j in range(len(indices))]
            require(row["controls"]==list(map(float,controls)),"final controls")
            signs.append(min(controls)>0)
            passes.append(check_curve(row,orders,fees,keep))
        if metric==0:
            x,y,z = savings([sum(fees[SEGMENTS[:k]]) for k in ROUNDS])
            require((0<x<=y<=z) is d["chronological"],"chronological criterion")
            require(all(passes) is d["robust"],"overall robustness")
        if metric in (2,3):
            window = "late" if metric==2 else "early"
            require(all(signs) is d[window],f"{window} criterion")
            decisions.append(all(signs))
    require(all(decisions) is d["joint"],"joint criterion")
    return [(row["positive"],row["nonshrinking"]) for row in d["scores"]]


def expand(compact,lift,parse,factor,horizon,align,edits,sets):
    """Reconstruct the 390 columns independently of the primary expansion."""
    require(sets["costs"].shape==(16,9,2,299,3) and sets["hashes"].shape==(16,9,2,299),
            "Set archive shape")
    for item in (edits,align,horizon,factor,parse,lift,compact):
        require(item["costs"].shape==(16,9,2,20,3) and item["hashes"].shape==(16,9,2,20),
                "compact archive shape")
        require(np.array_equal(item["costs"][...,:7,:],sets["costs"][...,:7,:]) and
                np.array_equal(item["hashes"][...,:7],sets["hashes"][...,:7]),"native mismatch")
    data = {key:compact[key] for key in ("trace","tags","policy","rules","final_controls")}
    data["costs"] = np.concatenate((sets["costs"],edits["costs"][...,7:,:],
                                    align["costs"][...,7:,:],horizon["costs"][...,7:,:],
                                    factor["costs"][...,7:,:],parse["costs"][...,7:,:],
                                    lift["costs"][...,7:,:],compact["costs"][...,7:,:]),axis=-2)
    return data


def verify():
    doc = json.loads((PUBLIC/"order.json").read_text())
    files = ("pulse/SCREEN.md","pulse/order.py","pulse/order_check.py",
             "pulse/verify.py","pulse/screen.py","tests/test_pulse_order.py",
             "merging/ORDER.md","merging/order.py","merging/order_check.py","innovation/report.py",
             "pulse/results/paths.npz","pulse/results/summary.json",
             "pulse/score.py","setread/results/paths.npz","edits/results/paths.npz","align/results/paths.npz","horizon/results/paths.npz","factor/results/paths.npz","parse/results/paths.npz","lift/results/paths.npz")
    require(doc["files"]=={p:sha256((ROOT/p).read_bytes()).hexdigest() for p in files},"input hashes")
    summary = json.loads((PUBLIC/"summary.json").read_text())
    require(summary["evidence"]["paths.npz"]==doc["files"]["pulse/results/paths.npz"],"primary")
    for key in ("setread/results/paths.npz","edits/results/paths.npz","align/results/paths.npz","horizon/results/paths.npz","factor/results/paths.npz","parse/results/paths.npz","lift/results/paths.npz"):
        require(summary["files"][key]==doc["files"][key],"inherited prices")
    with np.load(PUBLIC/"paths.npz",allow_pickle=False) as compact, np.load(
            ROOT/"lift/results/paths.npz",allow_pickle=False) as lift, np.load(
            ROOT/"parse/results/paths.npz",allow_pickle=False) as parse, np.load(
            ROOT/"factor/results/paths.npz",allow_pickle=False) as factor, np.load(
            ROOT/"horizon/results/paths.npz",allow_pickle=False) as horizon, np.load(
            ROOT/"align/results/paths.npz",allow_pickle=False) as align, np.load(
            ROOT/"edits/results/paths.npz",allow_pickle=False) as edits, np.load(
            ROOT/"setread/results/paths.npz",allow_pickle=False) as sets:
        data = expand(compact,lift,parse,factor,horizon,align,edits,sets)
    return audit(doc["analysis"],data,summary["labels"])


if __name__=="__main__":
    print("Verified order sensitivity and omissions. Positive and sustained counts",verify())
