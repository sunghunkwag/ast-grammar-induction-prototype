"""Home-only paired trials, with independent local workers and bounded seed receipts."""
from hashlib import sha256
import json
from math import fsum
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
from innovation.filters import bank,switches
from innovation.score import NATIVE,summarize
from judge import innovation,specialize
from judge.cycle import LOSS
from predictive.screen import restore,streams

ROOT=Path("local/innovation")
DEST=Path("innovation/results")
FILES=("innovation/SCREEN.md","innovation/filters.py","innovation/screen.py","innovation/score.py",
       "judge/innovation.py","judge/specialize.py","judge/coupled.py","judge/cycle.py",
       "judge/referee.py","specialize/score.py","predictive/screen.py","hiring/stats.py",
       "tests/test_innovation.py","tests/test_innovation_filters.py","tests/test_innovation_judge.py",
       "worlds/manifest.tsv","coupled/results/states.csv","build/coupled")
FIELDS=("costs","hashes","states","filters")
OFFSETS=(5225,5425)
STEPS=18*12*51200


def sha(a,fmt):
    return sha256(a.astype(fmt).tobytes()).hexdigest()


def fragment(seed,state,data,weights):
    meta,packets,y=specialize.observe(seed,state,data)
    totals=np.empty((24,3))
    hashes=[]
    steps=meta["steps"]
    for i,slot in enumerate((0,14,7,8)):
        q=packets[:,slot]
        terms=LOSS[np.where(y,q,65536-q)].tolist()
        totals[i]=[fsum(terms[:n]) for n in (200,800,1600)]
        hashes.append(sha(q,"<u2"))
        check(totals[i,2]==meta[NATIVE[i]],"Reference price mismatch")
    for j,coefficients in enumerate(weights):
        mask=switches(data,coefficients)
        costs,ids,work=innovation.observe(seed,data,mask)
        totals[4+j*2:6+j*2]=costs
        hashes.extend(ids)
        steps+=work
    check(len(hashes)==24 and steps==12*51200,"Budget drift")
    return totals,hashes,(meta["trace"],meta["state"])


def arrays_digest(arrays):
    h=sha256()
    for value in arrays:
        h.update(value.tobytes())
    return h.hexdigest()


def write_seed(path,arrays,receipt):
    tmp=path.with_suffix(".tmp")
    with tmp.open("wb") as f:
        np.savez_compressed(f,**dict(zip(FIELDS,arrays,strict=True)),receipt=json.dumps(receipt))
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp,path)


def read_seed(path,seed,version):
    with np.load(path,allow_pickle=False) as f:
        info=json.loads(f["receipt"].item())
        arrays=[f[k] for k in FIELDS]
    check(info["seed"]==seed and info["version"]==version and info["steps"]==STEPS
          and info["sha256"]==arrays_digest(arrays),"Changed seed receipt")
    return arrays,info


def measure(job):
    seed,version=job
    t,used=time.monotonic(),cpu()
    path=ROOT/f"seed-{seed:02}.npz"
    state,_=restore(seed)
    data=streams()
    if path.exists():
        arrays,info=read_seed(path,seed,version)
        print("Reused complete seed",seed,flush=True)
        return arrays,info,True
    c=np.empty((9,2,24,3),dtype="<f8")
    h=np.empty((9,2,24),dtype="S64")
    s=np.empty((9,2,2),dtype="S64")
    f=np.empty((9,10),dtype="S64")
    for w,stream in enumerate(data):
        weights=bank(data,w,seed)
        f[w]=[sha(a,"<i8") for a in weights]
        for j,start in enumerate(OFFSETS):
            c[w,j],h[w,j],s[w,j]=fragment(seed,state,stream[start:start+200],weights)
    arrays=[c,h,s,f]
    info=dict(seed=seed,steps=STEPS,version=version,sha256=arrays_digest(arrays),
              cpu_s=cpu()-used,elapsed_s=time.monotonic()-t)
    write_seed(path,arrays,info)
    arrays,info=read_seed(path,seed,version)
    print("Verified and saved seed",seed,flush=True)
    return arrays,info,False


def main():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        t,used=time.monotonic(),cpu()
        check(not (DEST/"summary.json").exists(),"Completed study exists. Run innovation.verify")
        ROOT.mkdir(exist_ok=True)
        files={k:digest(Path(k)) for k in FILES}
        version=sha256(json.dumps(files,sort_keys=True).encode()).hexdigest()
        with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as pool:
            results=pool.map(measure,[(s,version) for s in SEEDS],chunksize=1)
            pool.close()
            pool.join()
        costs,hashes,states,filters=[np.stack(group) for group in zip(*(a for a,_,_ in results),strict=True)]
        doc=summarize(costs,hashes,filters)
        data=streams()
        support=data[0][5225:5425]
        meta=dict(zip(("trace","state"),[v.decode() for v in states[15,0,0]],strict=True))
        check1=specialize.wake(16,restore(16)[0],support,meta)
        weights=bank(data,0,16)[6]
        check(sha(weights,"<i8")==filters[15,0,6].decode(),"Wrong restart transform")
        ids=[v.decode() for v in hashes[15,0,0,16:18]]
        check2=innovation.wake(16,support,switches(support,weights),ids)
        check(files=={k:digest(Path(k)) for k in FILES},"Study changed")
        DEST.mkdir(exist_ok=True)
        np.savez_compressed(DEST/"paths.npz",costs=costs,hashes=hashes,states=states,filters=filters)
        doc.update(files=files,evidence={"paths.npz":digest(DEST/"paths.npz")},
                   wake=check1,transformed_wake=check2,work=[v for _,v,_ in results],
                   reused=[v["seed"] for _,v,r in results if r],numpy=np.__version__,
                   steps_with_wake=16*STEPS+check1["steps"]+check2["steps"],
                   fits=2*(16*9+1),fit_rows=7680*2*(16*9+1),
                   switches=(16*9*2*10+1)*1600,elapsed_s=time.monotonic()-t,
                   cpu_s=cpu()-used+sum(v["cpu_s"] for _,v,r in results if r))
        tmp=DEST/"summary.tmp"
        tmp.write_text(json.dumps(doc,indent=2,allow_nan=False)+"\n")
        tmp.replace(DEST/"summary.json")
        print(doc["decision"],doc["pooled"]["opportunity_pct"],flush=True)


if __name__=="__main__":
    main()
