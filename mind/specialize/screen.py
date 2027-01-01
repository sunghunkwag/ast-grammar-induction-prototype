"""Run the predeclared home-only split and reuse opportunity experiment."""
import csv
from hashlib import sha256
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
from judge.specialize import observe, wake
from predictive.screen import restore, streams
from specialize.score import KINDS, PATHS, summarize
from specialize.tree import adapt, apply, costs, design, raw, solve

DEST=Path("specialize/results")
FILES=("specialize/SCREEN.md","specialize/tree.py","specialize/score.py","specialize/screen.py",
       "judge/cycle.py","judge/specialize.py","judge/coupled.py","predictive/screen.py",
       "tests/test_specialize.py","worlds/manifest.tsv","coupled/results/states.csv",
       "build/coupled")


def assess(seed,state,data,w,support):
    meta,packets,y=observe(seed,state,data[w][3825:4025])
    earlier,own= support[w]
    row=dict(seed=seed,world=w,**meta,**{"support_"+k:v for k,v in earlier.items()})
    panels={k:design(packets,y,seed,k) for k in KINDS}
    p=panels["win"]
    table=costs(p)
    distinct={packets[:,j].astype("<u2").tobytes() for j in (0,14,7,8)}

    def record(name,output,expected=None):
        q,choice=output
        row[name]=raw(q,y)
        row[name+"_shared"]=int((choice==0).sum())
        row[name+"_local_count"]=int((choice==2).sum())
        distinct.add(q.astype("<u2").tobytes())
        if expected is not None:
            check(abs(expected-row[name])<1e-8,"Plan and realized trajectory differ")

    for label,kind,private in (("oracle","win",False),("private","win",True),
                               ("raw","raw",False),("random","random",False)):
        value,actions=solve(table if kind=="win" else costs(panels[kind]),private)
        record(label,apply(panels[kind],actions),value)
    root=table[0].argmin()
    record("root",apply(p,np.full(len(table),root)),table[0,root])
    donors={k:sum(other[k] for i,(_,other) in enumerate(support) if i!=w)
            for k in ("win","random")}
    for label,source,private in (("held",donors["win"],False),
                                 ("held_private",donors["win"],True),
                                 ("shuffled",donors["random"],False),
                                 ("local",own["win"],False)):
        record(label,apply(p,solve(source,private)[1]))
    record("adaptive",adapt(p,donors["win"]/8))
    record("scratch",adapt(p,np.zeros_like(table)))
    row["distinct"]=len(distinct)
    return row,table


def measure(seed):
    state,_=restore(seed)
    data=streams()
    support=[]
    for stream in data:
        r,packets,y=observe(seed,state,stream[3625:3825])
        support.append((r,{k:costs(design(packets,y,seed,k)) for k in ("win","random")}))
    results=[assess(seed,state,data,w,support) for w in range(9)]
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
        rows,tables=zip(*jobs)
        d=summarize(rows)
        sample,=(r for r in rows if r["seed"]==16 and r["world"]==0)
        base={k.removeprefix("support_"):v for k,v in sample.items() if k.startswith("support_")}
        restart=wake(16,restore(16)[0],streams()[0][3625:3825],base)
        check(files=={p:digest(Path(p)) for p in FILES},"Study mutated during measurement")
        DEST.mkdir(exist_ok=True)
        with (DEST/"visits.csv").open("w",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        np.savez_compressed(DEST/"node_costs.npz",costs=np.asarray(tables,dtype="<f8"))
        d.update(files=files,evidence={k:digest(DEST/k) for k in ("visits.csv","node_costs.npz")},
                 wake=restart,steps_with_wake=d["steps"]+restart["steps"],
                 tree_solves=144*(4+4+16),node_visits=144*5*8*1600,
                 compared_paths=144*(4+len(PATHS)),numpy=np.__version__,
                 elapsed_s=time.monotonic()-t,cpu_s=cpu()-used)
        (DEST/"summary.json").write_text(json.dumps(d,indent=2,allow_nan=False)+"\n")
        print(d["decision"],d["pooled"],flush=True)


if __name__=="__main__":
    main()
