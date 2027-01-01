"""Registered opportunity from temporal partitioning, restricted to public home data."""
import csv
from hashlib import sha256
import json
import multiprocessing
from pathlib import Path
import signal
import time

import numpy as np

from compare import cpu, digest, lock
from cycle.score import NAMES, summarize
from hiring.controls import check
from hiring.run import interrupt, worker_start
from hiring.stats import SEEDS
from judge.coupled import CoupledSession
from judge.cycle import price
from predictive.screen import restore, streams

DEST=Path("cycle/results")
FILES=("cycle/SCREEN.md","cycle/score.py","cycle/screen.py","judge/cycle.py",
       "tests/test_cycle.py","predictive/screen.py","predictive/results/summary.json",
       "coupled/results/states.csv","worlds/manifest.tsv","build/coupled","judge/coupled.py")
NATIVE=("joint","ada_self","ada_delay")


def evaluate(seed,state,data):
    with CoupledSession(seed,state,arm="pool") as reference, CoupledSession(seed,state,arm="pool") as copy:
        scored=reference.score(data,9,trace=True)
        other=copy.score(data,9,trace=True,pipelined=False)
        final=reference.snapshot()
        check(scored==other and copy.snapshot()==final and scored["steps"]==51200 and
              scored["program_bits"]==14752, "Original trajectories diverged")
    y=np.unpackbits(np.frombuffer(data,dtype=np.uint8)).astype(np.int64)
    native=np.asarray(scored["packets"])[:,[0,13,14]].T
    costs,unique=price(y,seed,native)
    raw=[scored["rates"][k]["raw_bits"] for k in NATIVE]
    return dict(trace=scored["all_sha256"],state=sha256(final).hexdigest(),
                steps=2*scored["steps"],unique=unique),raw+costs


def measure(seed):
    state,_=restore(seed)
    rows=[]
    for w,stream in enumerate(streams()):
        for tag,off in (("support",3225),("query",3425)):
            meta,costs=evaluate(seed,state,stream[off:off+200])
            rows.append((dict(seed=seed,world=w,phase=tag,**meta),costs))
    print("Verified seed",seed,flush=True)
    return rows


def wake(row):
    state,_=restore(16)
    data=streams()[0][3225:3425]
    with CoupledSession(16,state,arm="pool") as live:
        prefix=live.score(data[:81],9,trace=True)
        middle=live.snapshot()
        suffix=live.score(data[81:],9,trace=True)
        final=live.snapshot()
        live.start(9)
        synced=live.snapshot()
    with CoupledSession(16,middle) as restored:
        again=restored.score(data[81:],9,trace=True,pipelined=False)
        check(again==suffix and restored.snapshot()==final,"Split restart mismatch")
    with CoupledSession(16,state,arm="pool") as single:
        whole=single.score(data,9,trace=True)
        check(whole["all_sha256"]==row["trace"] and whole["packets"]==prefix["packets"]+suffix["packets"]
              and sha256(single.snapshot()).hexdigest()==row["state"],"Unsplit forecast drift")
        single.start(9)
        check(single.snapshot()==synced,"Changed final state after synchronized entry")
    return dict(seed=16,steps=sum(r["steps"] for r in (prefix,suffix,again,whole)),
                suffix=again["all_sha256"],next_predictions=len(again["packets"]),
                synchronized=sha256(synced).hexdigest(),matched=True)


def verify():
    d=json.loads((DEST/"summary.json").read_text())
    check({k:digest(Path(k)) for k in FILES}==d["files"] and d["labels"]==list(NAMES)
          and d["evidence"]=={k:digest(DEST/k) for k in ("visits.csv","losses.npz")},"Drifted inputs")
    with (DEST/"visits.csv").open() as f, np.load(DEST/"losses.npz",allow_pickle=False) as archive:
        result=summarize(list(csv.DictReader(f)),archive["losses"])
    check(all(d[k]==v for k,v in result.items()) and d["wake"]["matched"] and
          d["wake"]["next_predictions"]==952 and d["total_steps"]==d["steps"]+d["wake"]["steps"]
          and d["wake"]["steps"]==256*(400+119),"Bad cycle decision or work")
    return d


def main():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        start,used=time.monotonic(),cpu()
        check(json.loads(Path("predictive/results/summary.json").read_text())["decision"]=="omit",
              "Complete the qualifying predictive state study first")
        files={p:digest(Path(p)) for p in FILES}
        with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as pool:
            batch=sum(pool.map(measure,SEEDS),[])
            pool.close()
            pool.join()
        rows,raw=zip(*batch)
        losses=np.array(raw,dtype="<f8")
        result=summarize(rows,losses)
        record,=(r for r in rows if r["seed"]==16 and r["world"]==0 and r["phase"]=="support")
        restart=wake(record)
        DEST.mkdir(exist_ok=True)
        with (DEST/"visits.csv").open("w",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        np.savez_compressed(DEST/"losses.npz",losses=losses)
        result.update(files=files,evidence={k:digest(DEST/k) for k in ("visits.csv","losses.npz")},
                      labels=NAMES,wake=restart,total_steps=result["steps"]+restart["steps"],
                      elapsed_s=time.monotonic()-start,cpu_s=cpu()-used,numpy=np.__version__)
        (DEST/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
        print(verify()["decision"],result["pooled"])


if __name__=="__main__":
    main()
