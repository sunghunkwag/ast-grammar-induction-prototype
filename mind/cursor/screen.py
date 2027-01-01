"""One locked, resumable opportunity measurement. No candidate enters the worker."""
from hashlib import sha256
import json
import multiprocessing
import os
from pathlib import Path
import signal
import time

import numpy as np

from compare import cpu, digest, lock
from cursor.probe import (AGES, OFFSETS, estimates, growing, history_summary, mixed, prepare,
                          price, scenarios)
from cursor.score import LABELS, summarize
from hiring.controls import check
from hiring.run import interrupt, worker_start
from hiring.stats import SEEDS
from innovation.screen import sha, arrays_digest
from judge.coupled import CoupledSession
from judge.specialize import _price, _score, observe, wake
from predictive.screen import restore, streams
from specialize.score import NATIVE

ROOT = Path("local/cursor")
DEST = Path("cursor/results")
FILES = ("cursor/SCREEN.md","cursor/probe.py","cursor/screen.py","cursor/score.py",
         "judge/cursor.py","judge/specialize.py","judge/coupled.py","judge/cycle.py",
         "judge/referee.py","specialize/score.py","predictive/screen.py","hiring/stats.py",
         "innovation/screen.py","innovation/score.py","tests/test_cursor.py",
         "tests/test_cursor_score.py","tests/test_cursor_probe.py","worlds/manifest.tsv",
         "coupled/results/states.csv","build/coupled")
FIELDS = ("costs","hashes","states","rates","usage")
STEPS = 18*3*51200


def work():
    return dict(training_segments=72, recipient_segments=18,
                training_trials=72*sum(1023-a for a in AGES),
                recipient_trials=18*sum(1599-a for a in AGES),
                suffix_searches=72*1023+18*1599,
                panel_fits=144, local_fits=144, growing_fits=36,
                copy_predictions=288*8*1600, copy_paths_with_mixtures=288*56*1600,
                history_predictions=36*2*1600, age_entries=(288*8+36*2)*1600*8,
                native_visits=288*3, compared_packets=288*1600)


def fragment(seed,state,data,record,bank):
    meta,packets,y = observe(seed,state,data)
    with CoupledSession(seed,arm="local") as worker:
        fresh = _score(worker,data)
        check(worker.prior==bytes(256) and not worker.replay,"Unexpected fresh prior")
    private,local,y2 = _price(fresh,data)
    check(np.array_equal(y,y2) and np.array_equal(y,record[0]),"Changed fragment")
    native = np.column_stack((packets[:,[0,14,7,8]],local[:,[0,14]]))
    predictions,usage = scenarios(record,bank)
    q = mixed(native,predictions)
    check(q.shape==(1600,63) and np.all((q>0)&(q<65536)) and
          np.array_equal(q[:,:6],native) and np.all(q[:,6]==32768),"Bad native paths")
    costs = price(y,q)
    for i,k in enumerate((*NATIVE,"pool","ada_delay")):
        check(costs[i,2]==(meta if i<4 else private)[k],"Native price mismatch")
    check(meta["steps"]+fresh["steps"]==153600,"Budget drift")
    hashes = [sha(row,"<u2") for row in q.T]
    return costs,hashes,(meta["trace"],meta["state"],fresh["all_sha256"]),usage


def receipt(path,seed,version):
    with np.load(path,allow_pickle=False) as f:
        info = json.loads(f["receipt"].item())
        arrays = [f[k] for k in FIELDS]
    check(info["seed"]==seed and info["version"]==version and info["steps"]==STEPS
          and info["sha256"]==arrays_digest(arrays),"Changed seed receipt")
    return arrays,info


def start(training,records):
    global TRAINING, RECORDS
    worker_start()
    TRAINING, RECORDS = training, records


def measure(job):
    seed,version = job
    t,used = time.monotonic(),cpu()
    path = ROOT/f"seed-{seed:02}.npz"
    state,_ = restore(seed)
    data = streams()
    if path.exists():
        return *receipt(path,seed,version),True
    c = np.empty((9,2,63,3),dtype="<f8")
    h = np.empty((9,2,63),dtype="S64")
    s = np.empty((9,2,3),dtype="S64")
    r = np.empty((9,3),dtype="S64")
    a = np.empty((9,2,8,5),dtype="<i8")
    for w,stream in enumerate(data):
        bank = estimates(TRAINING,w,seed)
        r[w] = [sha(v,"<f8") for v in bank]
        for j,offset in enumerate(OFFSETS):
            c[w,j],h[w,j],s[w,j],a[w,j] = fragment(
                seed,state,stream[offset:offset+200],RECORDS[w][j],bank)
    arrays = [c,h,s,r,a]
    info = dict(seed=seed,steps=STEPS,version=version,sha256=arrays_digest(arrays),
                cpu_s=cpu()-used,elapsed_s=time.monotonic()-t)
    tmp = path.with_suffix(".tmp")
    with tmp.open("wb") as f:
        np.savez_compressed(f,**dict(zip(FIELDS,arrays,strict=True)),receipt=json.dumps(info))
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp,path)
    saved = receipt(path,seed,version)
    print("Verified and saved seed",seed,flush=True)
    return *saved,False


def main():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        t,used = time.monotonic(),cpu()
        check(not (DEST/"summary.json").exists(),"Completed study exists. Run cursor.verify")
        ROOT.mkdir(exist_ok=True)
        files = {k:digest(Path(k)) for k in FILES}
        version = sha256(json.dumps(files,sort_keys=True).encode()).hexdigest()
        data = streams()
        training,records = prepare(data)
        with multiprocessing.get_context("fork").Pool(4,initializer=start,initargs=(training,records)) as pool:
            results = pool.map(measure,[(s,version) for s in SEEDS],chunksize=1)
            pool.close()
            pool.join()
        arrays = [np.stack(group) for group in zip(*(a for a,_,_ in results),strict=True)]
        costs,hashes,states,rates,usage = arrays
        doc = summarize(costs,hashes)
        grown,gh,gr = growing(training,records)
        doc["history"] = history_summary(grown,costs)
        support = data[0][OFFSETS[0]:OFFSETS[0]+200]
        meta = dict(zip(("trace","state"),[v.decode() for v in states[15,0,0,:2]],strict=True))
        restart = wake(16,restore(16)[0],support,meta)
        check(files=={k:digest(Path(k)) for k in FILES},"Study changed")
        DEST.mkdir(exist_ok=True)
        np.savez_compressed(DEST/"paths.npz",**dict(zip(FIELDS,arrays,strict=True)),
                            grown=grown,grown_hashes=gh,grown_rates=gr)
        doc.update(files=files,evidence={"paths.npz":digest(DEST/"paths.npz")},
                   wake=restart,work=[v for _,v,_ in results],labels=list(LABELS),
                   reused=[v["seed"] for _,v,r in results if r],numpy=np.__version__,
                   steps_with_wake=16*STEPS+restart["steps"],physical=work(),
                   elapsed_s=time.monotonic()-t,
                   cpu_s=cpu()-used+sum(v["cpu_s"] for _,v,r in results if r))
        tmp = DEST/"summary.tmp"
        tmp.write_text(json.dumps(doc,indent=2,allow_nan=False)+"\n")
        tmp.replace(DEST/"summary.json")
        print(doc["decision"],doc["pooled"]["opportunity_pct"],flush=True)


if __name__=="__main__":
    main()
