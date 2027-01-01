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
from innovation.screen import sha,arrays_digest
from judge.coupled import CoupledSession
from judge.cycle import LOSS
from judge.plasticity import LABELS,paths
from judge.specialize import _price,_score,observe,wake
from plasticity.scales import adaptive,bank
from plasticity.score import summarize
from predictive.screen import restore,streams
from specialize.score import NATIVE

ROOT=Path("local/plasticity")
DEST=Path("plasticity/results")
FILES=("plasticity/SCREEN.md","plasticity/scales.py","plasticity/screen.py","plasticity/score.py",
       "judge/plasticity.py","judge/specialize.py","judge/coupled.py","judge/cycle.py",
       "judge/referee.py","specialize/score.py","predictive/screen.py","hiring/stats.py",
       "innovation/screen.py","innovation/score.py","tests/test_plasticity.py",
       "tests/test_scales.py","tests/test_plasticity_judge.py","worlds/manifest.tsv",
       "coupled/results/states.csv","build/coupled")
FIELDS=("costs","hashes","states","scales")
OFFSETS=(6025,6225)
STEPS=18*3*51200


def fragment(seed,state,data,weights):
    meta,packets,y=observe(seed,state,data)
    with CoupledSession(seed,arm="local") as worker:
        fresh=_score(worker,data)
        check(worker.prior==bytes(256) and not worker.replay,"Unexpected fresh prior")
    private,local,y2=_price(fresh,data)
    check(np.array_equal(y,y2),"Fragment drift")
    native=np.column_stack((packets[:,[0,14,7,8]],local[:,[0,14]]))
    q=paths(native,y,weights,adaptive(y))
    check(q.shape==(1600,175) and np.all((q>0)&(q<65536)) and
          np.array_equal(q[:,:6],native) and np.all(q[:,6]==32768),"Changed native prices")
    for j in (127,151):
        check(np.array_equal(q[:200,55:79],q[:200,j:j+24]),"Early ablation drift")
    terms=LOSS[np.where(y[:,None],q,65536-q)].T
    costs=np.array([[fsum(row[:n].tolist()) for n in (200,800,1600)] for row in terms])
    for i,k in enumerate((*NATIVE,"pool","ada_delay")):
        check(costs[i,2]==(meta if i<4 else private)[k],"Native price mismatch")
    hashes=[sha(row,"<u2") for row in q.T]
    check(meta["steps"]+fresh["steps"]==153600,"Budget drift")
    return costs,hashes,(meta["trace"],meta["state"],fresh["all_sha256"])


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
    c=np.empty((9,2,175,3),dtype="<f8")
    h=np.empty((9,2,175),dtype="S64")
    s=np.empty((9,2,3),dtype="S64")
    f=np.empty((9,3),dtype="S64")
    for w,stream in enumerate(data):
        weights=bank(data,w,seed)
        f[w]=[sha(a,"<f8") for a in weights]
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
        check(not (DEST/"summary.json").exists(),"Completed study exists. Run plasticity.verify")
        ROOT.mkdir(exist_ok=True)
        files={k:digest(Path(k)) for k in FILES}
        version=sha256(json.dumps(files,sort_keys=True).encode()).hexdigest()
        with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as pool:
            results=pool.map(measure,[(s,version) for s in SEEDS],chunksize=1)
            pool.close()
            pool.join()
        costs,hashes,states,scales=[np.stack(group) for group in zip(*(a for a,_,_ in results),strict=True)]
        doc=summarize(costs,hashes,scales)
        data=streams()
        support=data[0][6025:6225]
        meta=dict(zip(("trace","state"),[v.decode() for v in states[15,0,0,:2]],strict=True))
        restart=wake(16,restore(16)[0],support,meta)
        check(files=={k:digest(Path(k)) for k in FILES},"Study changed")
        DEST.mkdir(exist_ok=True)
        np.savez_compressed(DEST/"paths.npz",costs=costs,hashes=hashes,states=states,scales=scales)
        doc.update(files=files,evidence={"paths.npz":digest(DEST/"paths.npz")},
                   wake=restart,work=[v for _,v,_ in results],labels=list(LABELS),
                   reused=[v["seed"] for _,v,r in results if r],numpy=np.__version__,
                   steps_with_wake=16*STEPS+restart["steps"],
                   fits=2*16*9,fit_rows=896*8*2*16*9,shadow_predictions=288*1600*168,
                   evaluated_coordinates=288*1600*168*65,enabled_coordinate_updates=288*(1600*168-1400*24)*65,
                   elapsed_s=time.monotonic()-t,
                   cpu_s=cpu()-used+sum(v["cpu_s"] for _,v,r in results if r))
        tmp=DEST/"summary.tmp"
        tmp.write_text(json.dumps(doc,indent=2,allow_nan=False)+"\n")
        tmp.replace(DEST/"summary.json")
        print(doc["decision"],doc["pooled"]["opportunity_pct"],flush=True)


if __name__=="__main__":
    main()
