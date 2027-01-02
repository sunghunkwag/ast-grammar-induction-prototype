"""Exact order sensitivity of the registered partial change fits on the public archive."""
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
from merging.order import DEN,METRICS,ORIGINAL,objectives,rate,schedules,stats
from renewal.report import write

FILES = ("partial/SCREEN.md","partial/order.py","partial/order_check.py",
         "partial/verify.py","partial/report.py","partial/screen.py","tests/test_partial_order.py",
         "merging/ORDER.md","merging/order.py","merging/order_check.py","innovation/report.py",
         "partial/results/paths.npz","partial/results/summary.json")
DEST = Path("partial/results")
OUT = DEST/"order.json"
CONTROLS = [217,218,219]
SUBSETS = (*[1<<j for j in range(8)],*[m for m in range(1,256) if m.bit_count()%2==0],0)


def inventory(a):
    """Index the archived 127 even-subset refits by segment mask."""
    trace,tags,maps = a["trace"],a["tags"],a["policy"]
    check(maps.shape==(9,136) and maps.dtype==np.dtype("S64") and
          tags.shape==(9,136) and tags.dtype==np.dtype("S64") and
          trace.shape==(9,136,3) and trace.dtype==np.float64 and
          (np.diff(trace,axis=-1,prepend=0.)>0).all(),"Historical inventory")
    check(np.array_equal(trace[:,-1],a["costs"][0,:,1,218]) and
          np.array_equal(trace[:,np.arange(16)%8].transpose(1,0,2),a["costs"][:,:,1,220]),
          "Primary fit drift")
    fees = np.zeros((256,9,3),dtype=np.float64)
    fees[list(SUBSETS[8:-1])] = trace[:,8:-1].transpose(1,0,2)
    return objectives(fees)


def aliases(a,k):
    indices = [i for i,m in enumerate(SUBSETS) if m.bit_count()==k]
    policy = a["policy"][:,indices].T
    tags = a["tags"][:,indices].T
    return dict(groups=len(indices),tables=len({x for row in policy for x in row}),
                joint=len(set(map(tuple,policy))),by_home=[len(set(col)) for col in zip(*policy,strict=True)],
                paths=[len(set(col)) for col in tags.T],joint_paths=len(set(map(tuple,tags))))


def analyze(a):
    """Combine independently fitted subset forecasts without reading raw streams."""
    orders = schedules()
    cumulative = np.bitwise_or.accumulate(orders[0])
    check(orders.shape==(2520,4) and orders[0].tolist()==ORIGINAL and
          len(set(map(tuple,orders)))==2520,"Partition drift")
    w = np.arange(9)
    fees = inventory(a)
    controls = a["costs"][:,:,1][:,:,CONTROLS]
    check(np.all(controls==controls[:1]),"Seed-dependent reference")
    removed = a["final_no_disagreement"]
    check(removed.shape==(9,3) and removed.dtype==np.float64 and
          (np.diff(removed,axis=-1,prepend=0.)>0).all(),"Missing final disagreement control")
    targets = objectives(np.concatenate((controls[0],removed[:,None]),axis=1))
    primary = a["costs"][:,:,1]
    # Removal must use the same donor evidence as the unmodified fit.
    paired = objectives(primary[:,:,[*CONTROLS,224]])[2]-objectives(primary[:,:,220])[2,:,:,None]
    by_home = paired.sum(axis=0)
    paired_sum = by_home.sum(axis=0)
    paired_controls = [[rate(x,16*9*DEN[2]) for x in paired_sum]]
    paired_controls += [[rate(x,16*8*DEN[2]) for x in row] for row in paired_sum-by_home]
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
    return dict(scores=results,aliases=[aliases(a,k) for k in (2,4,6,8)],
                chronological=bool(0<x<=y<=z),
                paired_controls=paired_controls,
                paired_late=bool((paired_sum>0).all() and (paired_sum-by_home>0).all()),
                late=bool((saved>0).all() and (saved-late>0).all()),
                robust=all(r["robust"] for r in [results[0],*results[0]["omitted"]]))


def render(d):
    rows = d["analysis"]["scores"]
    def status(key):
        return "met" if d["analysis"][key] else "missed"
    out = ["# Would a different order of experience change the learning curve?","",
           f"The mean prefix loss **{status('robust')} the registered robustness criterion**. "
           f"The original order {status('chronological')} the requirement for three sustained gains. "
           f"The final fit {status('late')} the late control requirement. "
           f"The paired foreign fit {status('paired_late')} the same requirement. "
           "Each of 2,520 orders adds a pair of historical segments from every donor per round. "
           "The order within a pair is immaterial. All four-round fits receive exactly the same evidence. "
           "No order can change eligibility or replace the original chronology.","",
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
            "Prefix mean gives the 25, 100 and 200-byte rates equal weight. Each historical fit pools the prices "
            "of 17 possible weights over the eligible segments. The penalty for moving away from an even "
            "blend grows in proportion to the number of segments. "
            "The other two rates isolate the complete query and "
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
    out += ["","Every pair appears equally often at each position, explaining why the two control "
            "means agree even when their individual schedules differ. The final fit is order-invariant. "
            "Below are its mean savings against private online fitting, local history, an even blend and "
            "a rule that cannot distinguish how much the two private forecasts disagree. That intervention "
            "pools the historical action prices across all three disagreement bins before fitting. Local uses one eighth of the final fit’s historical volume.","",
            "| Objective | Online | Local | Half | No disagreement |","| --- | ---: | ---: | ---: | ---: |"]
    for name,r in zip(METRICS,rows,strict=True):
        out.append("| "+" | ".join([name,*[f"{x:+.6f}" for x in r["controls"]]])+" |")
    out.extend(["","### Last 100 bytes by omitted destination","",
           "R4 must improve on all four controls "
           "with all destinations present and on every row below. The paired test "
           "uses the [16 paired visits per home](RESULTS.md#standalone-adaptation-over-disjoint-windows) and their "
           "own fits without disagreement, requiring positive mean savings overall and after each omission.","",
           "| Omitted | R4 vs online | R4 vs local | R4 vs half | R4 vs no disagreement |",
           "| --- | ---: | ---: | ---: | ---: |"])
    for name,item in zip(HOMES,rows[2]["omitted"],strict=True):
        out.append(f"| {name} | "+" | ".join(f"{v:+.6f}" for v in item["controls"])+" |")
    out.extend(["","The paired figures below average over 16 seeds. The row labelled None includes all nine destinations.","",
           "| Omitted | Paired vs online | Paired vs local | Paired vs half | Paired vs no disagreement |",
           "| --- | ---: | ---: | ---: | ---: |"])
    for name,item in zip(("None",*HOMES),d["analysis"]["paired_controls"],strict=True):
        out.append(f"| {name} | "+" | ".join(f"{v:+.6f}" for v in item)+" |")
    out.extend(["","### Without weather as a destination","",
                "Omit the recipient on the reserved period and retain original training histories. "
                "Gains average over all orders. The final fit is identical across orders.","",
                "| Objective | Sustained | R1 → R2 | R2 → R3 | R3 → R4 | R4 vs online | R4 vs local | R4 vs half | R4 vs no disagreement |",
                "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"])
    for name,row in zip(METRICS,rows,strict=True):
        omit = row["omitted"][3]
        values = [*omit["gains"],*omit["controls"]]
        out.append(f"| {name} | {omit['nonshrinking']:,} | "+" | ".join(f"{v:+.6f}" for v in values)+" |")
    out += ["","## Repeated behavior","",
            "A joint rule is the ordered vector of nine fitted table digests. A joint path is the corresponding "
            "vector of full forecast digests. Per-home counts sum distinct entries within each home.",
            "","| Round | Subsets | Tables | Joint rules | Joint paths | Per-home tables | Per-home paths |",
            "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for j,item in enumerate(d["analysis"]["aliases"],1):
        vals = [j,item["groups"],item["tables"],item["joint"],item["joint_paths"],
                sum(item["by_home"]),sum(item["paths"])]
        out.append("| "+" | ".join(map(str,vals))+" |")
    out += ["","## Computation and interpretation","",
            "The [screen](../SCREEN.md) adopts the [original schedules](../../merging/ORDER.md). The robustness "
            "check requires more than half the schedules to have sustained gains, positive average "
            "gains at all three transitions and a positive mean round-four advantage over the newest "
            "pair, including every single-home omission. The original gate remains fixed.","",
            "The primary receipt includes 1,143 destination fits for 127 even subsets. "
            "Every subset contributes the same number of segments from each of the eight donors. The 2,520 schedules and controls use "
            "lookup without additional forecast generation. Every comparison uses a common exact grid "
            "for the archived binary64 prefix costs. The 25, 100 and 200-byte prices have weights "
            f"8, 2 and 1 before division by 600. This calculation used {d['cpu_s']:.2f} CPU seconds "
            f"and {d['elapsed_s']:.2f} elapsed seconds including the public primary audit. No new "
            "native steps or observations. Recomputing all schedules requires only the public archive.","",
            "[Receipt](order.json) · [Code](../order.py) · [Tests](../../tests/test_partial_order.py)",""]
    return "\n".join(out)


def files():
    return {p:digest(Path(p)) for p in FILES}


def load():
    from partial.verify import verify as audit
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
