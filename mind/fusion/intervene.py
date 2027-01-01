"""Exploratory decomposition on the same public generation-four streams."""
import csv
from hashlib import sha256
import json
from math import fsum, isclose
import multiprocessing
from pathlib import Path
from statistics import fmean
import time
import signal

from checkpoint import load
from compare import cpu,digest,inputs,lock
from fusion.run import path,protocol
from fusion.screen import DEST
from fusion.stats import WORLDS,METHODS,SEEDS,_interval
from hiring.controls import check
from hiring.run import worker_start,interrupt
from judge.intervene import Intervention,BINARY


def measure(args):
    seed,version = args
    start = cpu()
    state,m = load(path(seed))
    check(m["files"]==version and len(m["states"])==4 and
          sha256(state).hexdigest()==m["states"][3],"Wrong checkpoint")
    traces = {(r["world"],r["arm"]):r for r in m["traces"] if r["generation"]==4}
    targets = {(r["world"],r["arm"]):r["raw_bits"] for r in m["targets"] if r["generation"]==4}
    streams = inputs()
    rows = []
    for w in WORLDS:
        for i,method in enumerate(METHODS):
            studies = []
            for live in (0,1):
                with Intervention(seed,state,i,live) as run:
                    studies.append(run.record(streams[w][:200],w))
            control,actual = studies
            reference = traces[w,method]
            check(actual["birth"]==control["birth"]==reference["addresses"] and
                  control["prefix"]==actual["prefix"] and actual["sha"]==reference["trace_sha256"]
                  and actual["bits"]==targets[w,method] and actual["proposals"]==42
                  and control["proposals"]==0, "Intervention changed birth, budget or main path")
            rows.append(dict(seed=seed,world=w,method=method,original=targets[w,"joint"],
                             birth_only=control["bits"],live=actual["bits"],
                             promotions=actual["promoted"],original_promotions=control["promoted"],
                             main_sha256=actual["sha"],control_sha256=control["sha"]))
    return rows,cpu()-start


def analyze(rows):
    index = {(int(r["seed"]),int(r["world"]),r["method"]):r for r in rows}
    check(len(index)==len(rows)==288,"Missing diagnostic cells")
    result = {}
    for method in METHODS:
        def difference(a,b):
            def delta(r):
                return (float(r[a])-float(r[b]))/200
            return _interval(fmean(delta(index[s,w,method]) for w in WORLDS) for s in SEEDS)
        birth = difference("original","birth_only")
        rewrite = difference("birth_only","live")
        total = difference("original","live")
        check(all(isclose(a+b,c,abs_tol=1e-12) for a,b,c in
                  zip(birth["pairs"],rewrite["pairs"],total["pairs"])), "Decomposition mismatch")
        counts = [int(index[s,w,method]["promotions"]) for s in SEEDS for w in WORLDS]
        check(all(0<=n<=35 for n in counts),"Promotion count")
        result[method] = dict(birth=birth,rewrite=rewrite,total=total,promoted=sum(counts),
                              eligible=35*len(counts),none=counts.count(0))
    return result


def main():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        start = time.monotonic()
        spec = protocol()
        with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as pool:
            results = pool.map(measure,[(s,spec) for s in SEEDS])
        rows = [x for group,_ in results for x in group]
        out = DEST/"intervention.csv"
        with out.open("w",newline="") as f:
            writer = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        names = [out,BINARY,Path("fusion/intervene.c"),Path("fusion/DIAGNOSTIC.md"),
                 Path("fusion/intervene.py"),Path("judge/intervene.py")]
        d = dict(results=analyze(rows),steps=len(rows)*2*51200,elapsed=time.monotonic()-start,
                 files={str(p):digest(p) for p in names},cpu_seconds=fsum(u for _,u in results))
        (DEST/"intervention.json").write_text(json.dumps(d,indent=2,allow_nan=False)+"\n")
        print("Reproduced",len(rows),"generation four recipients")


if __name__=="__main__":
    main()
