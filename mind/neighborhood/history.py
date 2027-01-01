"""Hold all inputs fixed except the accumulated learned distance in the external judge."""
import csv
from hashlib import sha256
import json
from pathlib import Path
import signal
import time

import numpy as np

from compare import cpu, digest, lock
from hiring.controls import check
from hiring.run import interrupt
from judge.cycle import LOSS
from judge.neighborhood import histogram
from neighborhood.retrieve import allocate, KERNEL, MASSES, normalize
from neighborhood.screen import DEST
from neighborhood.verify import verify
from predictive.screen import streams

STATES=Path("fusion/results/states.csv")
EXTRA=("neighborhood/history.py","neighborhood/HISTORY.md","fusion/results/states.csv",
       "neighborhood/results/summary.json","tests/test_history.py")
COSTS=DEST/"history.npz"
RECEIPT=DEST/"history.json"


def priors():
    with STATES.open() as f:
        rows=list(csv.DictReader(f))
    with (DEST/"visits.csv").open() as f:
        checks=list(csv.DictReader(f))
    mapping={(int(r["seed"]),int(r["generation"])):bytes.fromhex(r["pool"]) for r in rows}
    check(len(mapping)==len(rows)==64 and all(
        sha256(mapping[int(r["seed"]),4]).hexdigest()==r["prior"] for r in checks),
        "History disagrees with donor")
    values=np.array([[np.frombuffer(mapping[s,g],dtype="<f4") for g in range(1,5)]
                     for s in range(1,17)],dtype=np.float64)
    check(values.shape==(16,4,64),"Expected all learned weights")
    scaled=normalize(values)
    units=allocate(scaled.reshape(-1,64)).reshape(16,4,64)
    unique,index=np.unique(units.reshape(-1,64),axis=0,return_inverse=True)
    def movement(x):
        return (abs(np.diff(x,axis=1)).sum(axis=2).mean(axis=0)*.5).tolist()
    meta=dict(priors=[len(np.unique(v,axis=0)) for v in values.transpose(1,0,2)],
              metrics=[len(np.unique(v,axis=0)) for v in units.transpose(1,0,2)],
              schedules=len(np.unique(units,axis=0)),tv=movement(scaled),unit_tv=movement(units/256))
    return unique,index.reshape(16,4),meta


def kernel_costs(y,metric):
    n,k=histogram(y,np.broadcast_to(metric,(8,64)))
    m=np.array(MASSES)[None,None,:]
    values=((k@KERNEL)[:,:,None]+.5*m)/((n@KERNEL)[:,:,None]+m)
    q=np.clip(np.floor(65536*values+.5),1,65535).astype(np.int64).reshape(1600,32)
    costs=LOSS[np.where(y[:,None],q,65536-q)]
    return np.array([costs[:n].sum(axis=0) for n in (200,800,1600)])


def reconstruct(unique):
    data=streams()
    out=np.empty((len(unique),9,2,3,32))
    for i,metric in enumerate(unique):
        for w,stream in enumerate(data):
            for j,start in enumerate((4425,4625)):
                y=np.unpackbits(np.frombuffer(stream[start:start+200],dtype=np.uint8),bitorder="big")
                out[i,w,j]=kernel_costs(y,metric)
    return out


def analysis(costs,index):
    # Axes are seed, generation, home, phase, prefix and kernel.
    c=costs[index]
    support=c[:,:,:,0,-1,:]
    held=np.stack([sum(support[:,:,i] for i in range(9) if i!=w) for w in range(9)],axis=2)
    ranked=held.argmin(axis=-1)
    fixed=np.broadcast_to(ranked[:,:1],ranked.shape)
    scores={}
    for name,choice in (("fixed",fixed),("reselected",ranked)):
        rates=np.take_along_axis(c[:,:,:,1,:,:],choice[:,:,:,None,None],axis=-1)[...,0]/[25,100,200]
        mean=rates.mean(axis=3)
        gain=mean[:,:-1]-mean[:,1:]
        panel=gain.mean(axis=2)
        loo=np.stack([np.delete(gain,w,axis=2).mean(axis=(0,2)) for w in range(9)])
        scores[name]=dict(bpb=rates.mean(axis=(0,2)).tolist(),average=mean.mean(axis=(0,2)).tolist(),
            homes=mean.mean(axis=0).T.tolist(),adjacent=panel.mean(axis=0).tolist(),
            omit_min=loo.min(axis=0).tolist(),omit_max=loo.max(axis=0).tolist(),
            positive_nonshrinking=int(((panel>0).all(axis=1)&(np.diff(panel,axis=1)>=0).all(axis=1)).sum()),
            endpoints=rates[:,:,:,-1].mean(axis=0).T.tolist(),
            choices=choice[0].tolist() if np.all(choice==choice[0]) else choice.tolist(),
            unique_curves=len(np.unique(mean,axis=0)))
    return scores,fixed[:,0],c[:,3,:,:,-1,:]


def compare(costs,index):
    scores,choice,g4=analysis(costs,index)
    with np.load(DEST/"losses.npz",allow_pickle=False) as f:
        for j,phase in enumerate(("support","query")):
            base=f[phase].reshape(16,9,388)
            check(np.max(np.abs(base[:,:,133:196:2]-g4[:,:,j]))<1e-7,
                  "Generation four replication drift")
            if phase=="query":
                for name,a in (("uniform",5),("private",69)):
                    v=np.take_along_axis(base[:,:,a:a+64:2],choice[:,:,None],axis=2)
                    scores[name]=float(v.mean()/200)
    return scores


def main():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        start,used=time.monotonic(),cpu()
        verify()
        files={k:digest(Path(k)) for k in EXTRA}
        unique,index,meta=priors()
        count=len(unique)*18
        existed=RECEIPT.exists()
        if existed:
            doc=json.loads(RECEIPT.read_text())
            check(doc["files"]==files and doc["archive"]==digest(COSTS),"History receipt drift")
            with np.load(COSTS,allow_pickle=False) as f:
                costs=f["costs"]
        else:
            costs=reconstruct(unique)
        check(costs.shape==(len(unique),9,2,3,32) and np.isfinite(costs).all() and
              (costs>0).all(),"Invalid cumulative costs")
        scores=compare(costs,index)
        result=dict(files=files,**meta,scores=scores,unique_metrics=len(unique),visits=count,
                    used_pairs=count*1600*1599//2,computed_pairs=count*200*sum(range(199,1600,200)),
                    kernel_terms=count*2*1600*257*8,forecasts=count*1600*32)
        if existed:
            check(all(doc[k]==v for k,v in result.items()),"Changed history scores")
        else:
            np.savez_compressed(COSTS,costs=costs)
            result.update(archive=digest(COSTS),elapsed_s=time.monotonic()-start,cpu_s=cpu()-used)
            RECEIPT.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
        print(meta,scores["fixed"]["average"],scores["fixed"]["adjacent"])


if __name__=="__main__":
    main()
