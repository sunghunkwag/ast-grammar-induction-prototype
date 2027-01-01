"""Resumable home runner for the already registered weather continuation.

The seed receipt format, scoring and auditing remain those of judge.home.
An independent data adapter gives all workers the same logical offsets.
"""
import json
import multiprocessing
import os
from pathlib import Path
import signal
import time

import numpy as np

from compare import cpu,digest,lock
from hiring.controls import check
from hiring.run import interrupt,worker_start
from hiring.stats import SEEDS
from innovation.screen import arrays_digest
from judge.home import COMMON,STEPS,fragment,receipt,stack,version
from judge.specialize import wake
from predictive.screen import restore,streams
from worlds import continuation

START = 11625
SOURCES = ("judge/extended.py","worlds/continuation.py","worlds/HOME_EXTENSION.md",
           "worlds/CONTINUATION.md","tests/test_continuation.py","tests/test_extended.py")


def splice(original,extra):
    check(len(original)==9 and len(original[3])==11688,"Wrong weather home")
    check(continuation.identity(extra)==continuation.STREAM,"Weather digest drift")
    data = list(original)
    data[3] = data[3][:START]+extra
    return data


def supplied():
    """Check all original digests, then the physically separate weather cache."""
    return splice(streams(),continuation.OUTPUT.read_bytes())


def verify_inputs(offsets):
    i,j = offsets
    check(i>=START and (i-START)%400==0 and j==i+200,"Unregistered continuation offsets")
    extra,info = continuation.checked(continuation.SOURCE.read_bytes())
    check(continuation.OUTPUT.read_bytes()==extra,"Different continuation on disk")
    data = supplied()
    check(min(map(len,data))>=j+200 and data[3][i:j+200]==extra[i-START:j+200-START],
          "Incomplete or crossed support/query pair")
    return data,dict(source=info["source"],historical=info["months"],stream=info["stream"],
                     exact_snapshot=info["exact_snapshot"],years=list(continuation.YEARS),
                     logical=[i,j,j+200],weather=[i-START,j-START,j+200-START])


def start(study,prepared):
    global SCREEN, RECORDS
    worker_start()
    SCREEN, RECORDS = study, prepared


def measure(job):
    seed,signature = job
    t,used = time.monotonic(),cpu()
    path = SCREEN.ROOT/f"seed-{seed:02}.npz"
    state,_ = restore(seed)
    data = supplied()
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
        data,source = verify_inputs(study.OFFSETS)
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
        doc.update(continuation=source,files=files,evidence={"paths.npz":digest(dest/"paths.npz")},
                   wake=restart,work=[v for _,v,_ in results],labels=list(study.LABELS),
                   reused=[v["seed"] for _,v,r in results if r],numpy=np.__version__,
                   fields=list(arrays),steps_with_wake=16*STEPS+restart["steps"],physical=study.work(),
                   elapsed_s=time.monotonic()-t,
                   cpu_s=cpu()-used+sum(v["cpu_s"] for _,v,r in results if r))
        tmp = dest/"summary.tmp"
        tmp.write_text(json.dumps(doc,indent=2,allow_nan=False)+"\n")
        tmp.replace(dest/"summary.json")
        print(doc["decision"],doc["pooled"]["opportunity_pct"],flush=True)
