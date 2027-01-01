"""Evaluate source subsets while keeping the destination's complete training history out."""
import csv
from hashlib import sha256
import json
import multiprocessing
from pathlib import Path
import signal
import time

import numpy as np

from coalition.metrics import batch, weights
from coalition.score import assess, summarize
from coalition.source import recover, mean
from compare import cpu, digest, lock
from hiring.controls import check
from hiring.run import interrupt, worker_start
from hiring.stats import SEEDS
from judge.coupled import CoupledSession
from judge.specialize import observe, wake
from predictive.screen import restore, streams

DEST=Path("coalition/results")
FILES=("coalition/SCREEN.md","coalition/source.py","coalition/score.py","coalition/screen.py",
       "coalition/metrics.py","judge/neighborhood.py","judge/coupled.py","judge/specialize.py",
       "neighborhood/retrieve.py","predictive/screen.py","specialize/score.py",
       "tests/test_coalition.py","tests/test_coalition_source.py","worlds/manifest.tsv",
       "fusion/results/states.csv","coupled/results/states.csv","build/coupled")


def native(job):
    seed,prior=job
    state,_=restore(seed)
    with CoupledSession(seed,state,arm="pool") as donor:
        check(donor.policies()[0]==prior,"Reconstructed donor differs")
    rows=[]
    for w,stream in enumerate(streams()):
        earlier=observe(seed,state,stream[4825:5025])[0]
        meta=observe(seed,state,stream[5025:5225])[0]
        rows.append(dict(seed=seed,world=w,**meta,**{"support_"+k:v for k,v in earlier.items()}))
    print("Native verified",seed,flush=True)
    return rows


def tasks(data,sources):
    todo,indices=[],[]
    for w,stream in enumerate(data):
        u,idx=np.unique(weights(sources,w),axis=0,return_inverse=True)
        # Assign the private, time-varying metric the last local identifier.
        indices.append(np.insert(idx,1,len(u)))
        items=list(enumerate([*u,None]))
        for i in range(0,len(items),12):
            todo.append((w,items[i:i+12],stream[4825:5225]))
    return todo,indices


def search(pool,data,sources):
    jobs,indices=tasks(data,sources)
    records=[{} for _ in data]
    paths=[[set(),set()] for _ in data]
    for j,answers in enumerate(pool.imap_unordered(batch,jobs),1):
        for w,i,prices,traces in answers:
            records[w][i]=prices
            for side,ids in zip(paths[w],traces,strict=True):
                side.update(ids)
        if j%60==0 or j==len(jobs):
            print("Completed batches",j,"of",len(jobs),flush=True)
    costs=np.array([[r[i] for i in index] for r,index in zip(records,indices,strict=True)])
    return costs,[len(r) for r in records],[[len(s) for s in pair] for pair in paths]


def main():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        t,used=time.monotonic(),cpu()
        files={p:digest(Path(p)) for p in FILES}
        data=streams()
        sources=recover(data)
        prior=mean(sources).astype("<f4").tobytes()
        with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as workers:
            rows=sum(workers.map(native,[(s,prior) for s in SEEDS]),[])
            prices,metrics,distinct=search(workers,data,sources)
            workers.close()
            workers.join()
        rows=[assess(row,prices[row["world"]]) for row in rows]
        d=summarize(rows)
        sample=rows[15*9]
        base={k.removeprefix("support_"):v for k,v in sample.items() if k.startswith("support_")}
        restart=wake(16,restore(16)[0],data[0][4825:5025],base)
        check(files=={p:digest(Path(p)) for p in FILES},"Study changed during measurement")
        DEST.mkdir(exist_ok=True)
        with (DEST/"visits.csv").open("w",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        np.savez_compressed(DEST/"subsets.npz",prices=prices)
        count=sum(metrics)*2
        d.update(files=files,evidence={k:digest(DEST/k) for k in ("visits.csv","subsets.npz")},
                 wake=restart,steps_with_wake=sum(r["steps"]+r["support_steps"] for r in rows)+restart["steps"],
                 prior_sha256=sha256(prior).hexdigest(),unique_schedules=metrics,distinct=distinct,
                 used_pairs=count*1600*1599//2,computed_pairs=count*200*sum(range(199,1600,200)),
                 kernel_terms=count*2*1600*257*8,retrieval_forecasts=count*32*1600,
                 numpy=np.__version__,elapsed_s=time.monotonic()-t,cpu_s=cpu()-used)
        (DEST/"summary.json").write_text(json.dumps(d,indent=2,allow_nan=False)+"\n")
        print(d["decision"],d["pooled"]["opportunity_pct"],flush=True)


if __name__=="__main__":
    main()
