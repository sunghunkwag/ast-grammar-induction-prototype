"""Exact order sensitivity of the registered duration fits on the public archive."""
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
from merging.order import DEN,METRICS,ORIGINAL,objectives,rate,refit,schedules,stats
from renewal.report import write

FILES = ("duration/ORDER.md","duration/SCREEN.md","duration/order.py","duration/order_check.py",
         "duration/verify.py","duration/screen.py","tests/test_duration_order.py",
         "merging/ORDER.md","merging/order.py","merging/order_check.py","innovation/report.py",
         "duration/results/paths.npz","duration/results/summary.json")
DEST = Path("duration/results")
OUT = DEST/"order.json"
CONTROLS = [83,77,86]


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
    late = targets[2][:,[0,2]]-fees[2,255,:,None]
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
    rows = d["analysis"]["scores"]
    def status(key):
        return "met" if d["analysis"][key] else "missed"
    out = ["# Would a different order of experience change the learning curve?","",
           f"The [chronological fit](RESULTS.md) **{status('chronological')}** the three-gain "
           f"requirement. The prefix mean **{status('robust')}** the order robustness criterion. "
           f"R4 **{status('late')}** the final-window requirement against both private and local controls "
           "including every single-destination omission.","",
           "## Original chronology","",
           "The figures give the three adjacent savings in bits per byte, using exact differences "
           "before rounding. The prefix mean is primary.","",
           "| Objective | R1 → R2 | R2 → R3 | R3 → R4 |","| --- | ---: | ---: | ---: |"]
    for name,r in zip(METRICS,rows,strict=True):
        out.append(f"| {name} | "+" | ".join(f"{x:+.6f}" for x in r["orig_gains"])+" |")
    out += ["","Each of 2,520 orders adds a pair of historical segments from every donor per round. "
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
            "Brackets give the range after dropping each destination in turn.","",
            "| Objective | Private hazard | Memoryless age | Local duration |","| --- | ---: | ---: | ---: |"]
    for name,r in zip(METRICS,rows,strict=True):
        cells = [name]
        for j,v in enumerate(r["controls"]):
            omission = [other["controls"][j] for other in r["omitted"]]
            cells.append(f"{v:+.6f} [{min(omission):+.6f}, {max(omission):+.6f}]")
        out.append("| "+" | ".join(cells)+" |")
    out += ["","### Last 100 bytes by omitted destination","",
            "The advantage of R4 must remain positive against both fixed controls on every row.","",
            "| Omitted | R4 vs private hazard | R4 vs local duration |","| --- | ---: | ---: |"]
    for name,item in zip(HOMES,rows[2]["omitted"],strict=True):
        private,_,local = item["controls"]
        out.append(f"| {name} | {private:+.6f} | {local:+.6f} |")
    out += ["","### Without weather as a destination","",
            "The omission removes the recipient on the reserved period, retaining original training histories. "
            "Gains are averages over all orders. R4 savings cover the identical fit across all orders.","",
            "| Objective | Sustained | R1 → R2 | R2 → R3 | R3 → R4 | R4 vs private | R4 vs local |",
            "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for name,r in zip(METRICS,rows,strict=True):
        omitted = r["omitted"][3]
        v = [*omitted["gains"],omitted["controls"][0],omitted["controls"][2]]
        out.append(f"| {name} | {omitted['nonshrinking']:,} | "+" | ".join(f"{x:+.6f}" for x in v)+" |")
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
            "The [order test](../ORDER.md) was specified in the [screen](../SCREEN.md). The robustness "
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
            "[Receipt](order.json) · [Code](../order.py) · [Tests](../../tests/test_duration_order.py)",""]
    return "\n".join(out)


def files():
    return {p:digest(Path(p)) for p in FILES}


def load():
    from duration.verify import verify as audit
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
