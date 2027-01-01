"""Distinguish time order from the correlation induced by differencing."""
import csv
from hashlib import sha256
import json
from math import fsum, isfinite
import multiprocessing
from pathlib import Path
import signal
import time

import numpy as np

from compare import cpu, digest, lock
from hiring.controls import check
from hiring.run import interrupt, worker_start
from hiring.stats import SEEDS, _interval
from judge.predictive import observe
from predictive.maps import delta, shifted, transition
from predictive.screen import DEST, OFFSETS, restore, streams
from predictive.verify import verify as primary

FILES=("predictive/null.py","predictive/NULL.md","predictive/results/summary.json",
       "predictive/results/visits.csv","predictive/maps.py","build/predictive")
COSTS=("zero","learned","analytic","scalar","permuted")


def replay(seed):
    with (DEST/"visits.csv").open() as f:
        old={(int(r["world"]),r["phase"]):r for r in csv.DictReader(f) if int(r["seed"])==seed}
    state,_=restore(seed)
    data=streams()
    support,shuffled=[],[]

    def signals(w,phase):
        r,x,_,_=observe(seed,state,shifted(data[w],OFFSETS[phase]))
        expected=old[w,phase]
        check(all(str(v)==expected[k] for k,v in r.items()),"Native trajectory mismatch")
        return x

    for w in range(9):
        x=signals(w,"support")
        support.append(delta(x))
        indices=np.random.default_rng(1000*seed+w).permutation(len(x))
        shuffled.append(delta(x[indices]))
    rows=[]
    for w in range(9):
        a,b=transition(support,w),transition(shuffled,w)
        source=[d for i,d in enumerate(support) if i!=w]
        scalar=fsum(float((s[:-1]*s[1:]).sum()) for s in source)/(1+fsum(
            float((s[:-1]**2).sum()) for s in source))
        d=delta(signals(w,"query"))
        prev,nxt=d[:-1],d[1:]
        models=(0.,prev@a.T,-.5*prev,scalar*prev,prev@b.T)
        errors={k:float(((nxt-v)**2).sum()) for k,v in zip(COSTS,models,strict=True)}
        original=old[w,"query"]
        check(sha256(a.astype("<f8").tobytes()).hexdigest()==original["map_sha256"]
              and errors["learned"]==float(original["sse"]) and
              errors["zero"]==float(original["zero_sse"]),"Changed internal objective")
        rows.append(dict(seed=seed,world=w,coefficient=scalar,steps=204800,**errors))
    print("Verified seed",seed,flush=True)
    return rows


def stats(rows):
    totals={k:fsum(float(r[k]) for r in rows) for k in COSTS}
    z=totals["zero"]
    res={k:100*(1-v/z) for k,v in totals.items() if k!="zero"}
    res.update({"gain_over_"+k:100*(totals[k]-totals["learned"])/z for k in COSTS[2:]})
    return res


def summarize(rows):
    check(len(rows)==144 and {(int(r["seed"]),int(r["world"])) for r in rows}==
          {(s,w) for s in SEEDS for w in range(9)} and
          all(int(r["steps"])==204800 and all(isfinite(float(r[k])) and float(r[k])>=0
              for k in COSTS) for r in rows),"Invalid panel")
    overall=stats(rows)
    seeds=[stats([r for r in rows if int(r["seed"])==s]) for s in SEEDS]
    homes={str(w):stats([r for r in rows if int(r["world"])==w]) for w in range(9)}
    return dict(pooled=overall,paired_95={k:_interval([x[k] for x in seeds]) for k in overall},
                homes=homes,steps=144*204800)


def verify():
    doc=json.loads((DEST/"null.json").read_text())
    check(doc["files"]=={p:digest(Path(p)) for p in FILES} and
          doc["csv_digest"]==digest(DEST/"null.csv"),"Null result changed")
    with (DEST/"null.csv").open() as f:
        summary=summarize(list(csv.DictReader(f)))
    check(all(doc[k]==v for k,v in summary.items()),"Unexpected null arithmetic")
    return doc


def main():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        t,c=time.monotonic(),cpu()
        primary()
        files={p:digest(Path(p)) for p in FILES}
        with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as pool:
            rows=sum(pool.map(replay,SEEDS),[])
            pool.close()
            pool.join()
        summary=summarize(rows)
        with (DEST/"null.csv").open("w",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        summary.update(files=files,csv_digest=digest(DEST/"null.csv"),elapsed_s=time.monotonic()-t,
                       cpu_s=cpu()-c)
        (DEST/"null.json").write_text(json.dumps(summary,indent=2,allow_nan=False)+"\n")
        print(verify()["pooled"])


if __name__=="__main__":
    main()
