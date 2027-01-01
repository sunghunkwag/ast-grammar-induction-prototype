"""Time intervention on the frozen delayed heads. Only home continuations."""
import csv
from hashlib import sha256
import json
from math import fsum
import multiprocessing
from pathlib import Path
import signal
import time

from checkpoint import load
from compare import lock, cpu, digest
from coupled.run import path, protocol
from hiring.controls import check
from hiring.run import interrupt, worker_start
from hiring.stats import SEEDS, _interval
from judge.lagcheck import ARMS, METHODS, PROGRAM_BITS, compare
from judge.oracle import _donors

DEST=Path("lagcheck/results")
FILES=("lagcheck/SCREEN.md","lagcheck/Makefile","lagcheck/observer.c","judge/lagcheck.py",
       "lagcheck/screen.py","coupled/results/states.csv","coupled/results/evidence.json",
       "worlds/manifest.tsv","build/lagcheck")


def measure(seed):
    with Path("coupled/results/states.csv").open() as f:
        row,=(r for r in csv.DictReader(f) if int(r["seed"])==seed and r["generation"]=="4")
    state,meta=load(path(seed))
    check(meta["files"]==protocol() and meta["seed"]==seed and len(meta["states"])==4 and
          meta["states"][-1]==sha256(state).hexdigest()==row["state_sha256"],"State mismatch")
    prefixes=_donors()
    with Path("worlds/manifest.tsv").open() as f:
        hashes={int(r["id"]):r["sha256"] for r in csv.DictReader(f,delimiter="\t")
                if r["split"]=="donor" and int(r["id"])<9}
    out=[]
    for w in range(9):
        data=Path(f"worlds/data/{w:02d}.bin").read_bytes()
        check(sha256(data).hexdigest()==hashes[w] and data.startswith(prefixes[w]),"Data mismatch")
        out.append(dict(seed=seed,world=w,**compare(seed,state,data[2424:2624])))
    print("Verified seed",seed,flush=True)
    return out


def summarize(rows):
    check(len(rows)==144 and {(int(r["seed"]),int(r["world"])) for r in rows}==
          {(s,w) for s in SEEDS for w in range(9)}, "Missing visits")
    check(all(int(r["steps"])==102400 and len(bytes.fromhex(r["trace"]))==32 and
              all(0<float(r[m+"_"+a])<=25600 for m in METHODS for a in ARMS)
              for r in rows),"Invalid path")
    stats={}
    for m in METHODS:
        def data(r,a):
            return float(r[m+"_"+a])
        def gain(rs):
            total=fsum(data(r,"lag64") for r in rs)
            oracle=fsum(min(data(r,a) for a in ARMS) for r in rs)
            return 100*(total-oracle)/(total+len(rs)*(PROGRAM_BITS+51200/65536))
        visits=[[r for r in rows if int(r["seed"])==s] for s in SEEDS]
        ci={a:_interval(fsum(data(r,a)-data(r,"lag64") for r in v)/1800 for v in visits)
            for a in ARMS[1:]}
        stats[m]=dict(oracle_pct=gain(rows),oracle_seed_95=_interval(map(gain,visits)),
                      saved_by_delay_bpb=ci,
                      raw_bpb={a:fsum(data(r,a) for r in rows)/(144*200) for a in ARMS})
    return dict(methods=stats,decision="implement" if max(v["oracle_pct"] for v in stats.values())>=2
                else "omit",steps=144*102400,readout_predictions=144*1600*6*15)


def verify():
    d=json.loads((DEST/"summary.json").read_text())
    check({p:digest(Path(p)) for p in FILES}==d["files"] and
          digest(DEST/"home.csv")==d["home_sha256"],"Study drift")
    with (DEST/"home.csv").open() as f:
        summary=summarize(list(csv.DictReader(f)))
    check(all(d[k]==v for k,v in summary.items()),"Decision drift")
    return d


def main():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        start,used=time.monotonic(),cpu()
        files={p:digest(Path(p)) for p in FILES}
        with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as pool:
            rows=sum(pool.map(measure,SEEDS),[])
            pool.close()
            pool.join()
        d=summarize(rows)
        DEST.mkdir(exist_ok=True)
        with (DEST/"home.csv").open("w",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        d.update(files=files,home_sha256=digest(DEST/"home.csv"),elapsed_s=time.monotonic()-start,
                 cpu_s=cpu()-used)
        (DEST/"summary.json").write_text(json.dumps(d,indent=2,allow_nan=False)+"\n")
        print(verify()["decision"],{k:v["oracle_pct"] for k,v in d["methods"].items()})


if __name__=="__main__":
    main()
