"""Shared, resumable paired home screen. No hypothetical choice enters a worker."""
from hashlib import sha256
import json
from math import fsum, isfinite
import multiprocessing
import os
from pathlib import Path
import signal
import time

import numpy as np

from compare import cpu, digest, lock
from hiring.controls import check
from hiring.run import interrupt, worker_start
from hiring.stats import SEEDS
from innovation.screen import sha, arrays_digest
from judge.coupled import CoupledSession
from judge.cycle import LOSS
from judge.specialize import _price, _score, observe, wake
from predictive.screen import restore, streams
from specialize.score import NATIVE

COMMON = ("judge/home.py","judge/specialize.py","judge/coupled.py","judge/cycle.py",
          "judge/referee.py","specialize/score.py","predictive/screen.py","hiring/stats.py",
          "innovation/screen.py","innovation/score.py","worlds/manifest.tsv",
          "coupled/results/states.csv","build/coupled")
STEPS = 18*3*51200


def price(y,q):
    costs = LOSS[np.where(y[:,None],q,65536-q)].T
    return np.array([[fsum(row[:k].tolist()) for k in (200,800,1600)] for row in costs])


def fragment(seed,state,data,probe):
    meta,packets,y = observe(seed,state,data)
    with CoupledSession(seed,arm="local") as worker:
        fresh = _score(worker,data)
        check(worker.prior==bytes(256) and not worker.replay,"Unexpected fresh prior")
    private,local,y2 = _price(fresh,data)
    check(np.array_equal(y,y2),"Raw stream mismatch")
    native = np.column_stack((packets[:,[0,14,7,8]],local[:,[0,14]]))
    extra,fields = probe(y,native.copy())
    q = np.column_stack((native,np.full(1600,32768),extra))
    check(q.dtype.kind in 'iu' and np.all((q>0)&(q<65536)),"Invalid wire forecasts")
    costs = price(y,q)
    for i,k in enumerate((*NATIVE,"pool","ada_delay")):
        check(costs[i,2]==(meta if i<4 else private)[k],"Native price mismatch")
    check(meta["steps"]+fresh["steps"]==153600,"Budget drift")
    hashes = np.array([sha(row,"<u2") for row in q.T],dtype='S64')
    states = np.array((meta["trace"],meta["state"],fresh["all_sha256"]),dtype='S64')
    return dict(costs=costs,hashes=hashes,states=states,**fields)


def stack(records):
    keys = tuple(records[0])
    check(all(tuple(r)==keys for r in records),"Changed record layout")
    return {k:np.stack([r[k] for r in records]) for k in keys}


def version(files):
    return sha256(json.dumps(files,sort_keys=True).encode()).hexdigest()


def receipt(path,seed,signature):
    with np.load(path,allow_pickle=False) as f:
        info = json.loads(f["receipt"].item())
        arrays = {k:f[k] for k in f.files if k!="receipt"}
    check(info["seed"]==seed and info["version"]==signature and info["steps"]==STEPS
          and info["sha256"]==arrays_digest(arrays.values()),"Changed seed receipt")
    return arrays,info


def start(study,prepared):
    global SCREEN, RECORDS
    worker_start()
    SCREEN, RECORDS = study, prepared


def measure(job):
    seed,signature = job
    t,used = time.monotonic(),cpu()
    path = SCREEN.ROOT/f"seed-{seed:02}.npz"
    state,_ = restore(seed)
    data = streams()
    if path.exists():
        return *receipt(path,seed,signature),True
    def home(w):
        bank = SCREEN.fit(RECORDS,w,seed)
        def one(j,offset):
            def probe(y,native):
                return SCREEN.probe(RECORDS,bank,w,j,seed,y,native)
            return fragment(seed,state,data[w][offset:offset+200],probe)
        return stack([one(j,offset) for j,offset in enumerate(SCREEN.OFFSETS)])
    arrays = stack([home(w) for w in range(9)])
    info = dict(seed=seed,steps=STEPS,version=signature,sha256=arrays_digest(arrays.values()),
                cpu_s=cpu()-used,elapsed_s=time.monotonic()-t)
    tmp = path.with_suffix(".tmp")
    with tmp.open("wb") as f:
        np.savez_compressed(f,**arrays,receipt=json.dumps(info))
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp,path)
    saved = receipt(path,seed,signature)
    print("Verified and saved seed",seed,flush=True)
    return *saved,False


def run(study):
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        t,used = time.monotonic(),cpu()
        dest = study.DEST
        check(not (dest/"summary.json").exists(),"Completed study already exists")
        study.ROOT.mkdir(exist_ok=True)
        files = {k:digest(Path(k)) for k in (*COMMON,*study.FILES)}
        signature = version(files)
        data = streams()
        check(min(map(len,data))>=max(study.OFFSETS)+200,"Short home")
        prepared = study.prepare(data)
        with multiprocessing.get_context("fork").Pool(4,initializer=start,initargs=(study,prepared)) as pool:
            results = pool.map(measure,[(s,signature) for s in SEEDS],chunksize=1)
            pool.close()
            pool.join()
        arrays = stack([a for a,_,_ in results])
        doc = study.summarize(arrays["costs"],arrays["hashes"])
        other = study.diagnostics(prepared)
        doc["history"] = study.history(other,arrays)
        offset = study.OFFSETS[0]
        meta = dict(zip(("trace","state"),[v.decode() for v in arrays["states"][15,0,0,:2]],strict=True))
        restart = wake(16,restore(16)[0],data[0][offset:offset+200],meta)
        check(files=={k:digest(Path(k)) for k in files},"Study changed")
        dest.mkdir(exist_ok=True)
        np.savez_compressed(dest/"paths.npz",**arrays,**other)
        doc.update(files=files,evidence={"paths.npz":digest(dest/"paths.npz")},
                   wake=restart,work=[v for _,v,_ in results],labels=list(study.LABELS),
                   reused=[v["seed"] for _,v,r in results if r],numpy=np.__version__,
                   fields=list(arrays),steps_with_wake=16*STEPS+restart["steps"],physical=study.work(),
                   elapsed_s=time.monotonic()-t,
                   cpu_s=cpu()-used+sum(v["cpu_s"] for _,v,r in results if r))
        tmp = dest/"summary.tmp"
        tmp.write_text(json.dumps(doc,indent=2,allow_nan=False)+"\n")
        tmp.replace(dest/"summary.json")
        print(doc["decision"],doc["pooled"]["opportunity_pct"],flush=True)


def audit(study,private=False):
    doc = json.loads((study.DEST/"summary.json").read_text())
    check(set(doc["files"])==set(COMMON+study.FILES),"File inventory changed")
    for name,expected in doc["files"].items():
        if name!="build/coupled" or Path(name).exists():
            check(digest(Path(name))==expected,f"Changed source {name}")
    path = study.DEST/"paths.npz"
    check(doc["evidence"]=={"paths.npz":digest(path)},"Changed evidence")
    with np.load(path,allow_pickle=False) as f:
        arrays = dict(f)
    check(doc["fields"]==list(study.FIELDS) and doc["labels"]==list(study.LABELS),"Changed layout")
    signature = version(doc["files"])
    check(len(doc["work"])==16 and doc["reused"]==sorted(set(doc["reused"])) and
          set(doc["reused"])<=set(SEEDS),"Changed seed list")
    for seed,record in enumerate(doc["work"],1):
        rows = [arrays[k][seed-1] for k in study.FIELDS]
        check(record["seed"]==seed and record["version"]==signature and record["steps"]==STEPS and
              record["sha256"]==arrays_digest(rows) and
              all(isfinite(record[k]) and record[k]>0 for k in ("elapsed_s","cpu_s")),"Seed drift")
        if private:
            restore(seed)
            a,r = receipt(study.ROOT/f"seed-{seed:02}.npz",seed,signature)
            check(r==record and all(np.array_equal(a[k],row) for k,row in zip(study.FIELDS,rows,strict=True)),
                  "Private checkpoint changed")
    restart = doc["wake"]
    sample = arrays["states"][15,0,0]
    check(restart["matched"] is True and restart["seed"]==16 and restart["next_predictions"]==952
          and restart["trace"]==sample[0].decode() and restart["state"]==sample[1].decode()
          and restart["steps"]==519*256 and doc["steps_with_wake"]==16*STEPS+519*256 and
          doc["physical"]==study.work(),"Restart or work changed")
    check(doc["history"]==study.history(arrays,arrays),"Changed history")
    check(all(doc[k]==v for k,v in study.summarize(arrays["costs"],arrays["hashes"]).items()),
          "Changed summary")
    return doc,arrays
