"""Checked home-only trajectories for compact predictive states."""
import csv
from hashlib import sha256
import json
import multiprocessing
from pathlib import Path
import platform
import signal
import time

import numpy as np
import scipy

from checkpoint import load
from compare import cpu, digest, lock
from coupled.run import path, protocol
from hiring.controls import check
from hiring.run import interrupt, worker_start
from hiring.stats import SEEDS
from interaction.fit import fit, loss_grad
from judge.predictive import observe
from predictive.maps import delta, designs, shifted, transition
from predictive.restart import verify_wake
from predictive.score import ALL, summarize

DEST=Path("predictive/results")
FILES=("predictive/SCREEN.md","predictive/layout.c","build/predictive_layout","predictive/Makefile","predictive/maps.py","predictive/score.py",
       "predictive/screen.py","predictive/observer.c","predictive/restart.py","build/predictive",
       "judge/predictive.py","tests/test_predictive.py","interaction/fit.py","coupled/results/states.csv",
       "coupled/results/evidence.json","worlds/manifest.tsv","build/coupled")
OFFSETS=dict(support=2624*8,query=2824*8,shift=3024*8+3)


def streams():
    with Path("worlds/manifest.tsv").open() as f:
        hashes={int(r["id"]):r["sha256"] for r in csv.DictReader(f,delimiter="\t")
                if r["split"]=="donor" and int(r["id"]) in range(9)}
    out=[]
    for w in range(9):
        data=Path(f"worlds/data/{w:02d}.bin").read_bytes()
        check(sha256(data).hexdigest()==hashes[w],"Changed donor")
        out.append(data)
    return out


def restore(seed):
    with Path("coupled/results/states.csv").open() as f:
        expected=[r["state_sha256"] for r in csv.DictReader(f) if int(r["seed"])==seed]
    state,meta=load(path(seed))
    check(len(expected)==4 and expected==meta["states"] and meta["files"]==protocol() and
          meta["seed"]==seed and sha256(state).hexdigest()==expected[-1],"Changed generation")
    return state,meta


def trajectory(seed, state, data, w, phase):
    meta,x,q,y=observe(seed,state,shifted(data,OFFSETS[phase]))
    offset=np.log(q/(65536.-q))
    d=delta(x)
    return dict(seed=seed,world=w,phase=phase,**meta),d,offset,y


def evaluate(sample,A,limit,frozen=None):
    row,d,offset,y=sample
    row.update(map_sha256=sha256(A.astype("<f8").tobytes()).hexdigest(),
               rank=int(np.linalg.matrix_rank(A)),norm=float(np.linalg.norm(A,2)),
               sse=float(np.sum((d[1:]-d[:-1]@A.T)**2)),zero_sse=float(np.sum(d[1:]**2)))
    X=designs(d,A,row["seed"])
    check(abs(loss_grad(np.zeros(1),X["constant"],offset,y,0.)[0]-row["pool"])<1e-7,
          "Offset lost base probability")
    weights={}
    for k in ALL:
        if frozen is not None:
            row[k+"_forward"]=loss_grad(frozen[k],X[k],offset,y,0.)[0]
        res=fit(X[k],offset,y,penalty=1. if frozen is None else 0.,maxiter=limit)
        row.update({k+"_value":res["value"],k+"_lower":res["lower"],
                    k+"_calls":res["calls"],k+"_ok":int(res["converged"])})
        weights[k]=res["w"]
    return row,weights


def measure(job):
    seed,limit=job
    state,_=restore(seed)
    data=streams()
    support=[trajectory(seed,state,x,w,"support") for w,x in enumerate(data)]
    changes=[s[1] for s in support]
    out=[]
    for w,example in enumerate(support):
        A=transition(changes,w)
        r,weights=evaluate(example,A,limit)
        out.append(r)
        for phase in ("query","shift"):
            sample=trajectory(seed,state,data[w],w,phase)
            out.append(evaluate(sample,A,limit,weights)[0])
    print(f"Verified seed {seed}",flush=True)
    return out


def main():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        start,used=time.monotonic(),cpu()
        files={k:digest(Path(k)) for k in FILES}
        attempts=[]
        for limit in (500,2500,10000):
            with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as pool:
                rows=sum(pool.map(measure,[(s,limit) for s in SEEDS]),[])
                pool.close()
                pool.join()
            d=summarize(rows)
            attempts.append({k:d[k] for k in ("steps","decision","evaluations","fits")})
            if d["decision"]!="refine":
                break
        row,=(r for r in rows if r["seed"]==16 and r["world"]==0 and r["phase"]=="support")
        DEST.mkdir(exist_ok=True)
        Path("local/predictive-attempt.json").write_text(json.dumps(rows))
        wake=verify_wake(*restore(16),streams(),row)
        check(files=={k:digest(Path(k)) for k in FILES},"Inputs changed")
        DEST.mkdir(exist_ok=True)
        with (DEST/"visits.csv").open("w",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=rows[1].keys(),lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        d.update(files=files,visits_sha256=digest(DEST/"visits.csv"),attempts=attempts,wake=wake,
                 total_steps=sum(a["steps"] for a in attempts)+wake["steps"],cpu_s=cpu()-used,
                 elapsed_s=time.monotonic()-start,python=platform.python_version(),
                 numpy=np.__version__,scipy=scipy.__version__)
        (DEST/"summary.json").write_text(json.dumps(d,indent=2,allow_nan=False)+"\n")
        print(d["decision"],d["query"]["pooled"],flush=True)
        check(d["decision"]!="refine","Insufficient precision")


if __name__=="__main__":
    main()
