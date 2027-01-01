"""Opportunity over recurring pairs of private addresses on nine familiar streams."""
import csv
import gzip
from hashlib import sha256
import json
from math import fsum
import multiprocessing
from pathlib import Path
import signal
import time

import numpy as np

from compare import cpu, digest, lock
from hiring.controls import check
from hiring.run import interrupt, worker_start
from hiring.stats import SEEDS, _interval
from interaction.screen import restore, BILL
from judge.oracle import _donors
from judge.recall import alternatives, observe

DEST = Path("recall/results")
FILES = ("recall/SCREEN.md","recall/Makefile","recall/screen.py","recall/observer.c",
         "judge/recall.py","build/recall","worlds/manifest.tsv","fusion/results/states.csv",
         "coupled/results/evidence.json")
SETS = {"single":tuple(range(17)), "pair":tuple(range(137)),
        "delay":tuple(range(17))+tuple(range(137,257))}


def measure(seed):
    state, base = restore(seed), _donors()
    with Path("worlds/manifest.tsv").open() as f:
        hashes = {int(r["id"]):r["sha256"] for r in csv.DictReader(f,delimiter="\t")
                  if r["split"]=="donor" and int(r["id"])<9}
    rows=[]
    for w in range(9):
        stream=Path(f"worlds/data/{w:02d}.bin").read_bytes()
        check(sha256(stream).hexdigest()==hashes[w] and stream.startswith(base[w]),
              "Unrecognized home")
        for phase,pos in (("support",2024),("query",2224)):
            data=stream[pos:pos+200]
            meta,keys,q=observe(seed,state,data)
            y=np.unpackbits(np.frombuffer(data,dtype=np.uint8)).astype(np.int64)
            costs=[meta["neutral"],*alternatives(keys,q,y)]
            rows.append(dict(seed=seed, world=w, phase=phase, **meta,
                             **{f"loss{i}":v for i,v in enumerate(costs)}))
    print("Verified seed",seed,flush=True)
    return rows


def stats(pairs):
    neutral=fsum(q[0] for _,q in pairs)
    paid=neutral+len(pairs)*BILL
    out=dict(neutral=neutral, paid=paid)
    for tag in ("query","support"):
        costs=[]
        for name,ids in SETS.items():
            chosen=[min(ids,key=(s if tag=="support" else q).__getitem__) for s,q in pairs]
            total=fsum(q[i] for (_,q),i in zip(pairs,chosen,strict=True))
            out[tag+"_"+name+"_bits"]=total
            out[tag+"_"+name+"_pairs"]=sum(i>=17 for i in chosen)
            costs.append(total)
        a,b,c=costs
        out[tag+"_incremental_pct"]=100*(a-b)/paid
        out[tag+"_raw_incremental_pct"]=100*(a-b)/neutral
        out[tag+"_vs_pool_pct"]=100*(neutral-b)/paid
        out[tag+"_vs_delay_pct"]=100*(c-b)/paid
    return out


def summarize(rows):
    cells={}
    for r in rows:
        k=int(r["seed"]),int(r["world"]),r["phase"]
        v=[float(r[f"loss{i}"]) for i in range(257)]
        check(k not in cells and v[0]==float(r["neutral"]) and int(r["steps"])==102400
              and all(0<x<=25600 for x in v) and len(bytes.fromhex(r["trace"]))==32,
              "Unexpected receipt")
        cells[k]=v
    check(len(cells)==288, "Invalid panel")
    pairs={(s,w):(cells[s,w,"support"],cells[s,w,"query"]) for s in SEEDS for w in range(9)}
    overall=stats(list(pairs.values()))
    homes={str(w):stats([pairs[s,w] for s in SEEDS]) for w in range(9)}
    seed=[stats([pairs[s,w] for w in range(9)]) for s in SEEDS]
    ci={k:_interval([v[k] for v in seed]) for k in overall if k.endswith("_pct")}
    return dict(pooled=overall,homes=homes,paired_seed_95=ci,physical_steps=288*102400,
                scored_paths=288*257,decision="implement" if overall["query_incremental_pct"]>=2 else "omit")


def verify():
    d=json.loads((DEST/"summary.json").read_text())
    check(d["files"]=={p:digest(Path(p)) for p in FILES} and
          d["trials"]==digest(DEST/"losses.csv.gz"),"Drifted input or evidence")
    with gzip.open(DEST/"losses.csv.gz","rt") as f:
        summary=summarize(list(csv.DictReader(f)))
    check(all(d[k]==v for k,v in summary.items()), "Inconsistent decision")
    return d


def main():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        start,used=time.monotonic(),cpu()
        check(json.loads(Path(FILES[-1]).read_text())["results"]["qualified"]==[],
              "Prior methods qualified")
        files={p:digest(Path(p)) for p in FILES}
        with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as pool:
            rows=sum(pool.map(measure,SEEDS),[])
            pool.close()
            pool.join()
        d=summarize(rows)
        DEST.mkdir(exist_ok=True)
        with gzip.open(DEST/"losses.csv.gz","wt",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        d.update(files=files, trials=digest(DEST/"losses.csv.gz"),cpu_s=cpu()-used,
                 elapsed_s=time.monotonic()-start)
        (DEST/"summary.json").write_text(json.dumps(d,indent=2,allow_nan=False)+"\n")
        print(verify()["pooled"],d["decision"])


if __name__=="__main__":
    main()
