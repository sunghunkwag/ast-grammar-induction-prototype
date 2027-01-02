"""Exact order sensitivity of the registered branching fits on the public archive."""
import argparse
import json
from pathlib import Path
import signal
import time

import numpy as np

from compare import cpu,digest,lock
from hiring.controls import check
from hiring.run import interrupt
from innovation.report import HOMES
from duration.order import render as render_history
from merging.order import DEN,METRICS,ORIGINAL,objectives,rate,schedules,stats
from renewal.report import write

FILES = ("duration/order.py","regimes/report.py","branching_memory/SCREEN.md","branching_memory/order.py","branching_memory/order_check.py",
         "branching_memory/verify.py","branching_memory/report.py","branching_memory/screen.py","tests/test_branching_memory_order.py",
         "merging/ORDER.md","merging/order.py","merging/order_check.py","innovation/report.py",
         "branching_memory/results/paths.npz","branching_memory/results/summary.json")
DEST = Path("branching_memory/results")
OUT = DEST/"order.json"
CONTROLS = [117,115,120]


def refit(training):
    """Rows index 256 subsets of historical segments. Each fit compares 16 masks."""
    check(training.shape==(9,8,16) and training.dtype==np.uint64,"Historical inventory")
    masks = np.zeros((256,9),dtype=np.uint8)
    for w in range(9):
        other = training[np.arange(9)!=w].astype(object).sum(axis=0)
        for group in range(1,256):
            if group.bit_count()%2==0:
                active = (group>>np.arange(8))&1
                masks[group,w] = other[active.astype(bool)].sum(axis=0).argmin()
    return masks


def analyze(a):
    """Keep controls fixed while every allowable historical subset is refitted."""
    orders = schedules()
    cumulative = np.bitwise_or.accumulate(orders[0])
    check(orders.shape==(2520,4) and orders[0].tolist()==ORIGINAL and
          len(set(map(tuple,orders)))==2520,"Partition drift")
    masks = refit(a["training"])
    check(np.array_equal(masks[cumulative].T,a["grown_masks"]),"Primary fit drift")
    w = np.arange(9)
    fees = objectives(a["trace"][w,1,masks])
    controls = a["costs"][:,:,1][:,:,CONTROLS]
    check(np.all(controls==controls[:1]),"Seed-dependent reference")
    targets = objectives(controls[0])
    results = []
    for data,ref,den in zip(fees,targets,DEN,strict=True):
        totals = data.sum(axis=1)
        contrasts = ref-data[255,:,None]
        total = contrasts.sum(axis=0)
        full = stats(totals,orders,9,den)
        full["controls"] = [rate(x,9*den) for x in total]
        full["omitted"] = []
        for i in w:
            row = stats(totals-data[:,i],orders,8,den)
            row["controls"] = [rate(x,8*den) for x in total-contrasts[i]]
            full["omitted"].append(row)
        results.append(full)
    x,y,z = -np.diff(fees[0,cumulative].sum(axis=1))
    late = targets[2]-fees[2,255,:,None]
    saved = late.sum(axis=0)
    aliases = []
    for k in (2,4,6,8):
        subset = [x for x in range(1,256) if x.bit_count()==k]
        policy = masks[subset]
        tags = a["tags"][w,1,policy]
        aliases.append(dict(groups=len(subset),masks=len(set(policy.flat)),
            joint=len(set(map(tuple,policy))),by_home=[len(set(col)) for col in policy.T],
            paths=[len(set(col)) for col in tags.T],joint_paths=len(set(map(tuple,tags)))))
    return dict(scores=results,aliases=aliases,chronological=bool(0<x<=y<=z),
                late=bool((saved>0).all() and (saved-late>0).all()),
                robust=all(r["robust"] for r in [results[0],*results[0]["omitted"]]))


def render(d):
    """Use the shared schedule tables, with the current protocol and control names."""
    text = render_history(d)
    for old,new in (("Private hazard","Private branch"),("Memoryless age","Always branch"),
                    ("Local duration","Local branch"),("three previous causal controls","three causal controls"),
                    ("both private and local controls","all three controls"),("256 rules","16 rules"),
                    ("../ORDER.md","../../merging/ORDER.md"),("test_duration_order","test_branching_memory_order")):
        text = text.replace(old,new)
    # The template compares two final-window controls. This screen requires all three.
    head = text[:text.index("### Last 100 bytes by omitted destination")]
    tail = text[text.index("## Repeated behavior"):]
    rows = d["analysis"]["scores"]
    out = ["### Last 100 bytes by omitted destination","",
           "R4 must improve on private adaptation, unconditional branching and local fitting "
           "with all destinations present and on every row below.","",
           "| Omitted | R4 vs private branch | R4 vs always branch | R4 vs local branch |",
           "| --- | ---: | ---: | ---: |"]
    for name,item in zip(HOMES,rows[2]["omitted"],strict=True):
        out.append(f"| {name} | "+" | ".join(f"{v:+.6f}" for v in item["controls"])+" |")
    out.extend(["","### Without weather as a destination","",
                "Omit the recipient on the reserved period and retain original training histories. "
                "Gains average over all orders. The final fit is identical across orders.","",
                "| Objective | Sustained | R1 → R2 | R2 → R3 | R3 → R4 | R4 vs private | R4 vs always | R4 vs local |",
                "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"])
    for name,row in zip(METRICS,rows,strict=True):
        omit = row["omitted"][3]
        values = [*omit["gains"],*omit["controls"]]
        out.append(f"| {name} | {omit['nonshrinking']:,} | "+" | ".join(f"{v:+.6f}" for v in values)+" |")
    return head+"\n".join([*out,"",tail])


def files():
    return {p:digest(Path(p)) for p in FILES}


def load():
    from branching_memory.verify import verify as audit
    audit(private=False)
    with np.load(DEST/"paths.npz",allow_pickle=False) as f:
        return dict(f)


def calculate():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        start,used = time.monotonic(),cpu()
        check(not OUT.exists(),"Order analysis already exists")
        pinned = files()
        a = load()
        result = analyze(a)
        check(pinned==files(),"Files changed")
        d = dict(files=pinned,analysis=result,elapsed_s=time.monotonic()-start,cpu_s=cpu()-used)
        tmp = OUT.with_suffix(".tmp")
        tmp.write_text(json.dumps(d,indent=2,allow_nan=False)+"\n")
        tmp.replace(OUT)
        return d


def verify():
    d = json.loads(OUT.read_text())
    a = load()
    check(files()==d["files"] and analyze(a)==d["analysis"] and
          all(0<d[key]<float("inf") for key in ("cpu_s","elapsed_s")),"Order audit failed")
    return d


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run",action="store_true")
    d = calculate() if parser.parse_args().run else verify()
    write(DEST/"ORDER.md",render(d))
    print("Order analysis verified",d["analysis"]["robust"])
