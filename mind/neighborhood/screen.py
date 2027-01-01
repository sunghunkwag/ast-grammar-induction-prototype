"""Paired screening of shared distances on strictly private home memories."""
import csv
import json
import multiprocessing
from pathlib import Path
import signal
import time

import numpy as np

from compare import cpu, digest, lock
from hiring.controls import check
from hiring.run import interrupt, worker_start
from hiring.stats import SEEDS
from judge.specialize import wake
from neighborhood.retrieve import evaluate, LABELS
from neighborhood.score import summarize, visit
from predictive.screen import restore, streams

DEST=Path("neighborhood/results")
FILES=("neighborhood/SCREEN.md","neighborhood/retrieve.py","neighborhood/score.py",
       "neighborhood/screen.py","neighborhood/verify.py","judge/neighborhood.py","judge/coupled.py",
       "judge/specialize.py","predictive/screen.py","specialize/score.py",
       "tests/test_neighborhood_metric.py","tests/test_neighborhood.py",
       "worlds/manifest.tsv","coupled/results/states.csv","build/coupled")


def measure(seed):
    state,_=restore(seed)
    data=streams()
    support=[evaluate(seed,state,b,4425) for b in data]
    histories=[blocks.sum(axis=0) for _,blocks in support]
    results=[]
    for w,stream in enumerate(data):
        meta,blocks=evaluate(seed,state,stream,4625)
        earlier={f"support_{k}":v for k,v in support[w][0].items()}
        row=dict(seed=seed,world=w,**meta,**earlier)
        other=sum(t for i,t in enumerate(histories) if i!=w)
        results.append((visit(row,blocks,histories[w],other),histories[w],blocks.sum(axis=0)))
    print("Verified seed",seed,flush=True)
    return results


def main():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        t,used=time.monotonic(),cpu()
        files={p:digest(Path(p)) for p in FILES}
        with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as workers:
            jobs=sum(workers.map(measure,SEEDS),[])
            workers.close()
            workers.join()
        rows,support,query=zip(*jobs)
        d=summarize(rows)
        sample,=(r for r in rows if r["seed"]==16 and r["world"]==0)
        base={k.removeprefix("support_"):v for k,v in sample.items() if k.startswith("support_")}
        restart=wake(16,restore(16)[0],streams()[0][4425:4625],base)
        check(files=={p:digest(Path(p)) for p in FILES},"Study mutated during measurement")
        DEST.mkdir(exist_ok=True)
        with (DEST/"visits.csv").open("w",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        np.savez_compressed(DEST/"losses.npz",support=np.asarray(support,dtype="<f8"),
                            query=np.asarray(query,dtype="<f8"))
        d.update(files=files,evidence={k:digest(DEST/k) for k in ("visits.csv","losses.npz")},
                 wake=restart,steps_with_wake=d["steps"]+restart["steps"],labels=LABELS,
                 used_pairs=288*6*1600*1599//2,computed_pairs=288*6*200*sum(range(199,1600,200)),
                 kernel_terms=288*6*2*1600*257*8,retrieval_forecasts=288*6*64*1600,
                 numpy=np.__version__,elapsed_s=time.monotonic()-t,cpu_s=cpu()-used)
        (DEST/"summary.json").write_text(json.dumps(d,indent=2,allow_nan=False)+"\n")
        print(d["decision"],d["pooled"]["opportunity_pct"],flush=True)


if __name__=="__main__":
    main()
