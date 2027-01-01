"""Measure the most a perfect decision between existing predictors can save."""
import csv
from hashlib import sha256
import json
import math
import multiprocessing
from pathlib import Path
import signal
import time

from compare import digest, lock, cpu
from hiring.controls import check
from hiring.run import protocol, worker_start, interrupt
from hiring.stats import SEEDS, _interval
from judge.hiring import Trial
from judge.oracle import _donors
from judge.referee import _BITS
from trust.observe import Voices

DEST = Path("trust/results")
HOME = Path("hiring/results")
N = 256
STEPS = 128*N
TARIFF = 1536+STEPS/65536


def cell(error, vt, vc, a, b):
    """Called before using the label. Equalities use the nonnegative bin."""
    return 4*int(error>=0)+2*int(vc>=vt)+int(abs(a-b)>=4096)


def reduce_trace(data, full, cold, local, fv, cv):
    groups = [[] for _ in range(8)]
    error = 0.
    bits = (bit for byte in data for bit in _BITS[byte])
    for (a,old_a),(b,old_b),(c,old_c),(ref_a,vt),(ref_b,vc),bit in zip(
            full,cold,local,fv,cv,bits,strict=True):
        check(old_a==old_c==ref_a and old_b==ref_b,"Vote observer mismatch")
        key = cell(error,vt,vc,a,b)
        la,lb,lc = (16-math.log2(p if bit else 65536-p) for p in (a,b,c))
        groups[key].append((la,lb,lc,min(la,lb),min(la,lc)))
        error += ((b/65536-bit)**2 - (a/65536-bit)**2 - error)/32
    return [dict(cell=i,count=len(items),**{k:math.fsum(x[j] for x in items)
            for j,k in enumerate(("full","cold","local","best","best_matrix"))})
            for i,items in enumerate(groups)]


def losses(rows):
    return {k:math.fsum(x[k] for x in rows) for k in
            ("full","cold","local","best","best_matrix")}


def measure(seed):
    started,used = time.monotonic(),cpu()
    streams = _donors()
    with (HOME/"donors.csv").open() as f:
        ref = {int(r["world"]):r for r in csv.DictReader(f)
               if int(r["seed"])==seed and r["generation"]=="1"}
    with (HOME/"states.csv").open() as f:
        snapshot, = [r["state_sha256"] for r in csv.DictReader(f)
                     if int(r["seed"])==seed and r["generation"]=="1"]
    rows, bins = [], []
    with Trial(seed) as run, Voices(seed,0) as vt, Voices(seed,1) as vc:
        for w,data in enumerate(streams):
            prev=run.snapshot()
            x=run.score(data,w,True)
            check(x["trace_sha256"]==ref[w]["trace_sha256"] and
                  x["raw_bits"]==float(ref[w]["raw_bits"]), "Prior trajectory drift")
            with Trial(seed,arm="cold") as cold, Trial(seed,prev,"local") as local:
                y=cold.score(data,w,True)
                z=local.score(data,w,True)
            if w==0:
                check(x==y==z,"First world must not have a donor")
            cells=reduce_trace(data,x["pairs"],y["pairs"],z["pairs"],
                               vt.trace(data,w),vc.trace(data,w))
            sums=losses(cells)
            for label,r in zip(("full","cold","local"),(x,y,z)):
                check(r["steps"]==STEPS and r["program_bits"]==1536 and
                      math.isclose(sums[label],r["raw_bits"],abs_tol=1e-10,rel_tol=0),
                      "Independent price mismatch")
            rows.append(dict(seed=seed,world=w,**sums,full_sha256=x["trace_sha256"],
                             cold_sha256=y["trace_sha256"],local_sha256=z["trace_sha256"]))
            bins.extend(dict(seed=seed,world=w,**item) for item in cells)
        check(sha256(run.snapshot()).hexdigest()==snapshot,"Final full state mismatch")
    return rows,bins,dict(seed=seed,matched_state=snapshot,cpu_seconds=cpu()-used,
                          wall_seconds=time.monotonic()-started)


def prices(rows):
    v=losses(rows)
    charge=len(rows)*TARIFF
    paid=v["full"]+charge
    check(0<v["best"]<=min(v["full"],v["cold"]) and
          0<v["best_matrix"]<=min(v["full"],v["local"]),"Infeasible loss")
    gain=v["full"]-v["best"]
    return dict(**v,full_charged=paid,matched_best_charged=v["best"]+charge,
                saved_bits=gain,raw_pct=100*gain/v["full"],matched_pct=100*gain/paid,
                matrix_only_pct=100*(v["full"]-v["best_matrix"])/paid,
                two_program_pct=100*(gain-charge)/paid)


def summarize(rows,bins):
    expected={(s,w) for s in SEEDS for w in range(9)}
    check(len(rows)==144 and {(r["seed"],r["world"]) for r in rows}==expected,
          "Incomplete home comparison")
    check(len(bins)==1152 and {(r["seed"],r["world"],r["cell"]) for r in bins}==
          {(s,w,c) for s,w in expected for c in range(8)},"Incomplete group comparison")
    by_pair={(r["seed"],r["world"]):[] for r in rows}
    for r in bins:
        by_pair[r["seed"],r["world"]].append(r)
    for r in rows:
        parts=by_pair[r["seed"],r["world"]]
        check(sum(x["count"] for x in parts)==2048 and
              all(r[k]==v for k,v in losses(parts).items()),"Groups disagree")
    overall=prices(rows)
    per_seed=[prices([r for r in rows if r["seed"]==s]) for s in SEEDS]
    groups=[]
    for i in range(8):
        part=[r for r in bins if r["cell"]==i]
        groups.append(dict(cell=i,count=sum(r["count"] for r in part),**losses(part)))
    gap = math.fsum(max(0,r["full"]-r["cold"]) for r in groups)
    check(gap<=overall["saved_bits"]+1e-9,"Conditional bound exceeds hindsight")
    return dict(overall=overall,seed_pct=_interval(r["matched_pct"] for r in per_seed),
                by_world={w:prices([r for r in rows if r["world"]==w]) for w in range(9)},
                groups=groups,pooled_cell_pct=100*gap/overall["full_charged"],
                eligible=overall["matched_pct"]>=2,threshold_pct=2,
                steps=5*144*STEPS,matched_full_forecasts=144*2048,matched_states=16)


def files():
    hashes = protocol()
    check(hashes==json.loads((HOME/"summary.json").read_text())["files"],
          "Run original hiring proof on the frozen build first")
    check(digest(Path("build/trace"))==json.loads(Path("results/oracle.json").read_text())["trace_sha256"],
          "Unexpected vote observer")
    paths=[HOME/"states.csv",HOME/"donors.csv",Path("trust/SCREEN.md"),
           Path("trust/screen.py"),Path("trust/observe.py"),Path("build/trace"),Path("judge/oracle.py")]
    return {**hashes,**{str(p):digest(p) for p in paths}}


def main():
    with lock():
        spec=files()
        signal.signal(signal.SIGTERM,interrupt)
        t=time.monotonic()
        with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as pool:
            samples=pool.map(measure,SEEDS)
        rows=[r for obs,_,_ in samples for r in obs]
        bins=[r for _,obs,_ in samples for r in obs]
        result=summarize(rows,bins)
        check(spec==files(),"Frozen sources changed during measurement")
        result.update(files=spec,wall_seconds=time.monotonic()-t,
                      cpu_seconds=math.fsum(r["cpu_seconds"] for _,_,r in samples),
                      work=[r for _,_,r in samples])
        DEST.mkdir(exist_ok=True)
        for name,values in (("home.csv",rows),("groups.csv",bins)):
            with (DEST/name).open("w",newline="") as f:
                writer=csv.DictWriter(f,fieldnames=list(values[0]),lineterminator="\n")
                writer.writeheader()
                writer.writerows(values)
            result.setdefault("evidence",{})[name]=digest(DEST/name)
        (DEST/"screen.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
        print({k:v for k,v in result.items() if k not in ("files","work","groups","by_world")})


if __name__=="__main__":
    main()
