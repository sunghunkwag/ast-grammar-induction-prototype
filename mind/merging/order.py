"""Finite order sensitivity of the registered four rounds using only archived prices."""
import argparse
from fractions import Fraction
from itertools import combinations
import json
from pathlib import Path
import signal
import time

import numpy as np

from compare import cpu,digest,lock
from hiring.controls import check
from hiring.run import interrupt
from judge import home
from merging import screen
from renewal.report import write

FILES = ("merging/ORDER.md","merging/order.py","tests/test_merging_order.py",
         "merging/results/paths.npz","merging/results/summary.json")
OUT = screen.DEST/"order.json"
ORIGINAL = [3,12,48,192]
UNIT = 1<<64
METRICS = ("Prefix mean","200 bytes","Last 100")
DEN = (600,200,100)


def schedules():
    """Each ordered partition into pairs, exactly once."""
    def extend(remaining):
        if not remaining:
            yield []
        else:
            for i,j in combinations(sorted(remaining),2):
                for rest in extend(remaining-{i,j}):
                    yield [(1<<i)|(1<<j),*rest]
    return np.array(list(extend(set(range(8)))),dtype=np.uint8)


def scaled(prices):
    """Common grid for archived binary64 losses. Return Python integers."""
    def units(value):
        n,d = float(value).as_integer_ratio()
        check(UNIT%d==0,"Price not exactly representable")
        return n*(UNIT//d)
    return np.fromiter((units(v) for v in prices.flat),dtype=object).reshape(prices.shape)


def objectives(prices):
    early,mid,full = np.moveaxis(scaled(prices),-1,0)
    return np.stack([8*early+2*mid+full,full,full-mid])


def refit(training):
    """Prices per panel are exact even when the total exceeds 64 bits."""
    check(training.shape==(9,8,256) and training.dtype==np.uint64,"Historical inventory")
    masks = np.zeros((256,9),dtype=np.uint8)
    indices = np.arange(8)
    for w in range(9):
        other = training[np.arange(9)!=w].astype(object).sum(axis=0)
        for group in range(1,256):
            if group.bit_count()%2==0:
                active = (group>>indices)&1
                masks[group,w] = other[active.astype(bool)].sum(axis=0).argmin()
    return masks


def rate(total,denominator):
    return float(Fraction(int(total),int(denominator)*UNIT))


def stats(matrix,orders,n,den):
    """Matrix is integer summed loss indexed by a historical subset."""
    accumulated = matrix[np.bitwise_or.accumulate(orders,axis=1)]
    short = matrix[orders]
    keep = accumulated[:,:1]
    delta = accumulated[:,:3]-accumulated[:,1:]
    positive = (delta>0).all(axis=1)
    wall = positive & (delta[:,1:]>=delta[:,:2]).all(axis=1)
    endpoint = accumulated[:,0]-accumulated[:,-1]
    recent = short-accumulated
    initial = keep-accumulated
    count = len(orders)
    def mean(values):
        return [rate(x,den*n*count) for x in values.sum(axis=0)]
    def original(values):
        return [rate(x,den*n) for x in values[0]]
    def wins(values):
        return (values>0).sum(axis=0).tolist()
    return dict(positive=int(positive.sum()),nonshrinking=int(wall.sum()),
                endpoint=int((endpoint>0).sum()),as_large=int((endpoint>=endpoint[0]).sum()),
                original=original(accumulated),orig_gains=original(delta),mean=mean(accumulated),
                gains=mean(delta),last=mean(short),first=mean(keep),over_last=mean(recent),
                over_first=mean(initial),last_wins=wins(recent),first_wins=wins(initial),
                robust=bool(2*wall.sum()>count and (delta.sum(axis=0)>0).all()
                            and recent[:,-1].sum()>0))


def analyze(a):
    orders = schedules()
    check(orders.shape==(2520,4) and orders[0].tolist()==ORIGINAL and
          len(set(map(tuple,orders)))==2520,"Partition drift")
    masks = refit(a["training"])
    check(np.array_equal(masks[[3,15,63,255]].T,a["grown_masks"]),"Primary fit drift")
    w = np.arange(9)
    fees = objectives(a["trace"][w,1,masks])
    targets = objectives(a["costs"][0,:,1][:,[68,66,72]])
    results = []
    for data,ref,den in zip(fees,targets,DEN,strict=True):
        totals = data.sum(axis=1)
        full = stats(totals,orders,9,den)
        full["omitted"] = [stats(totals-data[:,i],orders,8,den) for i in w]
        full["controls"] = [rate(x,9*den) for x in (ref-data[255,:,None]).sum(axis=0)]
        results.append(full)
    aliases = []
    for k in (2,4,6,8):
        subset = [x for x in range(1,256) if x.bit_count()==k]
        policy = masks[subset]
        tags = a["tags"][w,1,policy]
        aliases.append(dict(groups=len(subset),masks=len(set(policy.flat)),
            joint=len(set(map(tuple,policy))),by_home=[len(set(col)) for col in policy.T],
            paths=[len(set(col)) for col in tags.T],joint_paths=len(set(map(tuple,tags)))))
    return dict(scores=results,aliases=aliases,
                robust=all(r["robust"] for r in [results[0],*results[0]["omitted"]]))


def render(d):
    rows = d["analysis"]["scores"]
    status = "met" if d["analysis"]["robust"] else "missed"
    out = ["# Would a different order of experience change the learning curve?","",
           f"The prefix mean **{status} the registered robustness criterion**. "
           "Each of 2,520 orders adds a pair of historical segments from every donor per round. "
           "The order within a pair is immaterial. All four-round fits receive exactly the same evidence. "
           "We retain the original chronology as the sole primary result.","",
           "## How many orders improve?","",
           "Positive requires three strict gains. Sustained also requires each gain to be at least as "
           "large as the preceding one. Endpoint counts a lower loss in round four than in round one. "
           "At least original compares that endpoint saving with the observed one, including ties. "
           "Brackets give the minimum and maximum count after dropping any one destination from scoring.","",
           "| Objective | Positive | Sustained | Endpoint | At least original |",
           "| --- | ---: | ---: | ---: | ---: |"]
    for label,r in zip(METRICS,rows,strict=True):
        cells = []
        for k in ("positive","nonshrinking","endpoint","as_large"):
            omit = [s[k] for s in r["omitted"]]
            cells.append(f"{r[k]:,} [{min(omit):,}, {max(omit):,}]")
        out.append("| "+" | ".join([label,*cells])+" |")
    out += ["","These are finite sensitivities. The observations overlap across schedules and real "
            "time segments may differ systematically. Counts describe the archived segments and fixed "
            "queries. They give no independent replication or significance level.","",
            "## Raw loss in bits per byte","",
            "Prefix mean gives the 25, 100 and 200-byte rates equal weight. The objective in each "
            "historical fit remains total wire loss. The other two rates isolate the complete query and "
            "its final half. Positive gains indicate lower cost. Each bracket here omits one destination.","",
            "| Objective | Order | R1 | R2 | R3 | R4 | R1 → R2 | R2 → R3 | R3 → R4 |",
            "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for name,r in zip(METRICS,rows,strict=True):
        for label,k,g in (("Original","original","orig_gains"),("Average","mean","gains")):
            cells = [name,label,*[f"{v:.6f}" for v in r[k]]]
            for i,x in enumerate(r[g]):
                omit = [s[g][i] for s in r["omitted"]]
                cells.append(f"{x:+.6f} [{min(omit):+.6f}, {max(omit):+.6f}]")
            out.append("| "+" | ".join(cells)+" |")
    out += ["","## Does retaining earlier evidence help?","",
            "The two controls retain only the newest two historical segments per donor or keep the "
            "first pair throughout. They encounter the same segments and discard data. This is a "
            "diagnostic about retained evidence. It cannot establish retention of old capabilities. "
            "The number after each mean saving counts strict wins by accumulation out of 2,520 schedules.","",
            "| Objective | Against | R1 | R2 | R3 | R4 |",
            "| --- | --- | ---: | ---: | ---: | ---: |"]
    for name,r in zip(METRICS,rows,strict=True):
        for key in ("last","first"):
            cells = [f"{x:+.6f} ({n:,})" for x,n in zip(r["over_"+key],r[key+"_wins"],strict=True)]
            out.append("| "+" | ".join([name,key.capitalize()+" pair",*cells])+" |")
    out += ["","Each pair appears equally often at each position, explaining why the two control "
            "means agree even when their individual schedules differ. The final fit is order-invariant. "
            "Below are its mean savings against three previous causal controls.","",
            "| Objective | Private validation | Separate | Local |","| --- | ---: | ---: | ---: |"]
    for name,r in zip(METRICS,rows,strict=True):
        out.append("| "+" | ".join([name,*[f"{x:+.6f}" for x in r["controls"]]])+" |")
    out += ["","## Repeated behavior","",
            "A joint rule is the ordered vector of nine fitted masks. A joint path is the corresponding "
            "vector of full forecast digests. Per-home counts sum distinct entries within each home.",
            "","| Round | Subsets | Masks | Joint rules | Joint paths | Per-home masks | Per-home paths |",
            "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for j,item in enumerate(d["analysis"]["aliases"],1):
        vals = [j,item["groups"],item["masks"],item["joint"],item["joint_paths"],
                sum(item["by_home"]),sum(item["paths"])]
        out.append("| "+" | ".join(map(str,vals))+" |")
    out += ["","## Computation and interpretation","",
            "The [plan](../ORDER.md) followed inspection of the chronological curve. The robustness "
            "check requires more than half the schedules to have sustained gains, positive average "
            "gains at all three transitions and a positive mean round-four advantage over the newest "
            "pair, including every single-home omission. The original gate remains fixed.","",
            "All 127 nonempty even subsets use the exact training price grid with wide integer sums. "
            "Each of 1,143 destination fits compares 256 rules. The 2,520 schedules and controls use "
            "lookup without additional forecast generation. Every comparison uses a common exact grid "
            "for the archived binary64 prefix costs. The 25, 100 and 200-byte prices have weights "
            f"8, 2 and 1 before division by 600. This calculation used {d['cpu_s']:.2f} CPU seconds "
            f"and {d['elapsed_s']:.2f} elapsed seconds including the public primary audit. No new "
            "native steps or observations. Recomputing all schedules requires only the public archive.","",
            "[Receipt](order.json) · [Code](../order.py) · [Tests](../../tests/test_merging_order.py)",""]
    return "\n".join(out)


def files():
    return {p:digest(Path(p)) for p in FILES}


def calculate():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        start,used = time.monotonic(),cpu()
        check(not OUT.exists(),"Order analysis already exists")
        pinned = files()
        _,a = home.audit(screen)
        result = analyze(a)
        check(pinned==files(),"Files changed")
        d = dict(files=pinned,analysis=result,elapsed_s=time.monotonic()-start,cpu_s=cpu()-used)
        tmp = OUT.with_suffix(".tmp")
        tmp.write_text(json.dumps(d,indent=2,allow_nan=False)+"\n")
        tmp.replace(OUT)
        return d


def verify():
    d = json.loads(OUT.read_text())
    _,a = home.audit(screen)
    check(files()==d["files"] and analyze(a)==d["analysis"],"Order audit failed")
    return d


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run",action="store_true")
    d = calculate() if parser.parse_args().run else verify()
    write(screen.DEST/"ORDER.md",render(d))
    print("Order analysis verified",d["analysis"]["robust"])
