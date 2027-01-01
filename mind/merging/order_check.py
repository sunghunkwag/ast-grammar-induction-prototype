"""Independent, read-only check of ORDER.md using the published archives alone."""
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, permutations
import json
from math import factorial, lcm
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT/"merging/results"
HOMES = range(9)
SEGMENTS = tuple(range(8))
ROUNDS = (2,4,6,8)


def require(ok,field):
    if not ok:
        raise ValueError(f"Order certificate mismatch in {field}")


def enumerate_orders():
    """Canonical permutations put the earlier index first within each pair."""
    orders = []
    for p in permutations(SEGMENTS):
        if all(i<j for i,j in zip(p[::2],p[1::2],strict=True)):
            retained = tuple(tuple(sorted(p[:k])) for k in ROUNDS)
            recent = tuple(p[k-2:k] for k in ROUNDS)
            orders.append((retained,recent))
    require(len(set(orders))==len(orders)==factorial(8)//2**4,"schedules")
    return orders


def fits(training):
    # Index the original price rows directly for each recipient. Use Python
    # integers before summing and compare mask identifiers on exact ties.
    require(training.shape==(9,8,256) and training.dtype==np.uint64,"training")
    rows = training.tolist()
    def one(target,group):
        donors = [rows[d][k] for k in group for d in HOMES if d!=target]
        totals = map(sum,zip(*donors,strict=True))
        return min((loss,m) for m,loss in enumerate(totals))[1]
    choices = {s:tuple(one(w,s) for w in HOMES)
               for k in ROUNDS for s in combinations(SEGMENTS,k)}
    require(len(choices)==127,"subset count")
    return choices


def distinct(choices,tags,k):
    groups = [v for s,v in choices.items() if len(s)==k]
    paths = [tuple(tags[w,1,m] for w,m in enumerate(v)) for v in groups]
    return dict(groups=len(groups),masks=len({m for g in groups for m in g}),
                joint=len(set(groups)),joint_paths=len(set(paths)),
                by_home=[len(set(col)) for col in zip(*groups,strict=True)],
                paths=[len(set(col)) for col in zip(*paths,strict=True)])


def rates(row):
    short,mid,end = (Fraction.from_float(float(x)) for x in row)
    return (short/25+mid/100+end/200)/3,end/200,(end-mid)/100


def savings(curve):
    return [x-y for x,y in zip(curve[:-1],curve[1:],strict=True)]


def check_curve(result,orders,fees,keep):
    """Compare every count and round, with no rounding before the final division."""
    loss = {s:sum(v[i] for i in keep) for s,v in fees.items()}
    den = lcm(*(x.denominator for x in loss.values()))
    integer = {s:int(v*den) for s,v in loss.items()}
    original = [integer[SEGMENTS[:k]] for k in ROUNDS]
    target = original[0]-original[-1]
    positive = sustained = better = matched = 0
    aggregate,recent = [0]*4,[0]*4
    last_wins,first_wins = [0]*4,[0]*4
    for retained,short in orders:
        curve = [integer[s] for s in retained]
        a,b,c = savings(curve)
        positive += min(a,b,c)>0
        sustained += 0<a<=b<=c
        better += curve[0]>curve[3]
        matched += curve[0]-curve[3]>=target
        for j,x in enumerate(curve):
            aggregate[j] += x
            recent[j] += integer[short[j]]
            last_wins[j] += x<integer[short[j]]
            first_wins[j] += x<curve[0]
    def mean(xs,n=len(orders)):
        return [float(Fraction(x,n*den*len(keep))) for x in xs]
    gains = savings(aggregate)
    robust = (sustained>len(orders)//2 and min(gains)>0 and aggregate[3]<recent[3])
    expected = dict(positive=positive,nonshrinking=sustained,endpoint=better,as_large=matched,
                    original=mean(original,1),orig_gains=mean(savings(original),1),
                    mean=mean(aggregate),gains=mean(gains),last=mean(recent),first=mean(aggregate[:1]),
                    over_last=mean([y-x for x,y in zip(aggregate,recent,strict=True)]),
                    over_first=mean([aggregate[0]-x for x in aggregate]),
                    last_wins=last_wins,first_wins=first_wins,robust=robust)
    for key,value in expected.items():
        require(value==result[key],key)
    return robust


def verify():
    doc = json.loads((PUBLIC/"order.json").read_text())
    files = ("merging/ORDER.md","merging/order.py","tests/test_merging_order.py",
             "merging/results/paths.npz","merging/results/summary.json")
    require(doc["files"]=={p:sha256((ROOT/p).read_bytes()).hexdigest() for p in files},"input hashes")
    summary = json.loads((PUBLIC/"summary.json").read_text())
    require(summary["evidence"]["paths.npz"]==doc["files"]["merging/results/paths.npz"],"primary")
    with np.load(PUBLIC/"paths.npz",allow_pickle=False) as data:
        choices = fits(data["training"])
        trace,tags,grown = data["trace"],data["tags"],data["grown_masks"]
        columns = [summary["labels"].index(k) for k in ("validation","separate","local_merge")]
        refs = data["costs"][:,:,1][:,:,columns]
    require(np.all(refs==refs[:1]),"seed-independent controls")
    require(np.array_equal(grown.T,[choices[SEGMENTS[:k]] for k in ROUNDS]),"chronological fits")
    orders = enumerate_orders()
    d = doc["analysis"]
    require(d["aliases"]==[distinct(choices,tags,k) for k in ROUNDS],"distinct paths")
    by_group = {s:[rates(trace[w,1,m]) for w,m in enumerate(ms)] for s,ms in choices.items()}
    for metric,result in enumerate(d["scores"]):
        fees = {s:[v[metric] for v in group] for s,group in by_group.items()}
        controls = [float(sum(rates(refs[0,w,j])[metric]-fees[SEGMENTS][w] for w in HOMES)/9)
                    for j in range(3)]
        require(result["controls"]==controls,"final controls")
        passes = [check_curve(result,orders,fees,HOMES)]
        for w,omitted in zip(HOMES,result["omitted"],strict=True):
            passes.append(check_curve(omitted,orders,fees,[j for j in HOMES if j!=w]))
        if metric==0:
            require(all(passes)==d["robust"],"overall robustness")
    require(len(d["scores"])==3,"metric count")
    return [(row["positive"],row["nonshrinking"]) for row in d["scores"]]


if __name__=="__main__":
    print("Verified order sensitivity and omissions. Positive and sustained counts",verify())
