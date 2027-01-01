"""Run the paired home-only screen without exposing any decisions to workers."""
import csv
import json
from math import fsum
import multiprocessing
from pathlib import Path
import signal
import time

import numpy as np

from compare import cpu, digest, lock
from graft.masks import choose, online, panel, SHARED, table
from graft.score import summarize
from hiring.controls import check
from hiring.run import interrupt, worker_start
from hiring.stats import SEEDS
from judge.graft import observe
from judge.specialize import wake
from predictive.screen import restore, streams

DEST=Path("graft/results")
FILES=("graft/SCREEN.md","graft/masks.py","graft/score.py","graft/screen.py",
       "graft/observer.c","graft/Makefile","judge/graft.py","judge/coupled.py",
       "judge/specialize.py","predictive/screen.py","specialize/score.py",
       "tests/test_graft.py","worlds/manifest.tsv","coupled/results/states.csv",
       "build/coupled","build/graft-observer")


def visit(seed,state,stream,offset):
    record,packets,y,p,w=observe(seed,state,stream[offset:offset+200])
    q,keys,loss=panel(packets,y,p,w,seed)
    return record,q,keys,loss


def assess(seed,state,stream,w,support):
    record,q,keys,loss=visit(seed,state,stream,4225)
    earlier,own=support[w]
    row=dict(seed=seed,world=w,**record,**{"support_"+k:v for k,v in earlier.items()})
    key=keys["win"]
    t=table(key,loss)
    totals=t.sum(axis=0)
    row["occupied"]=int(np.unique(key).size)
    row["unique"]=len({a.tobytes() for a in q.T.astype("<u2")})
    def price(label,policy,expected=None):
        row[label]=fsum(loss[np.arange(len(key)),policy].tolist())
        row[label+"_shared"]=int(SHARED[policy].sum())
        if expected is not None:
            check(abs(expected-row[label])<1e-8,"Plan and realized trajectory differ")
    for j,k in ((0,"transfer"),(255,"cold")):
        check(abs(totals[j]-row[k])<1e-8,"Unexpected bank cost")
    price("oracle",choose(t)[key],t.min(axis=1).sum())
    price("global_mask",np.full(len(key),totals.argmin()),totals.min())
    price("bank",choose(t,True)[key],t[:,[0,255]].min(axis=1).sum())
    for k in ("raw","random"):
        u=table(keys[k],loss)
        price(k,choose(u)[keys[k]],u.min(axis=1).sum())
    donors={k:sum(other[k] for i,(_,other) in enumerate(support) if i!=w)
            for k in ("win","random")}
    for label,source,bank in (("held",donors["win"],False),("held_bank",donors["win"],True),
                              ("shuffled",donors["random"],False),("local",own["win"],False)):
        price(label,choose(source,bank)[key])
    price("adaptive",online(key,loss,donors["win"]/8))
    price("scratch",online(key,loss,np.zeros_like(t)))
    return row,np.stack([t[:,0],t[:,255],t.min(axis=1)],axis=1),totals


def measure(seed):
    state,_=restore(seed)
    data=streams()
    support=[]
    for stream in data:
        r,_,keys,loss=visit(seed,state,stream,4025)
        support.append((r,{k:table(keys[k],loss) for k in ("win","random")}))
    results=[assess(seed,state,stream,w,support) for w,stream in enumerate(data)]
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
        rows,branches,totals=zip(*jobs)
        d=summarize(rows)
        sample,=(r for r in rows if r["seed"]==16 and r["world"]==0)
        base={k.removeprefix("support_"):v for k,v in sample.items() if k.startswith("support_")}
        restart=wake(16,restore(16)[0],streams()[0][4025:4225],base)
        check(files=={p:digest(Path(p)) for p in FILES},"Study mutated during measurement")
        DEST.mkdir(exist_ok=True)
        with (DEST/"visits.csv").open("w",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        np.savez_compressed(DEST/"costs.npz",branches=np.asarray(branches,dtype="<f8"),
                            totals=np.asarray(totals,dtype="<f8"))
        d.update(files=files,evidence={k:digest(DEST/k) for k in ("visits.csv","costs.npz")},
                 wake=restart,steps_with_wake=d["steps"]+restart["steps"],
                 mask_forecasts=288*1600*256,mask_context_additions=144*1600*256*7,
                 numpy=np.__version__,elapsed_s=time.monotonic()-t,cpu_s=cpu()-used)
        (DEST/"summary.json").write_text(json.dumps(d,indent=2,allow_nan=False)+"\n")
        print(d["decision"],d["pooled"],flush=True)


if __name__=="__main__":
    main()
