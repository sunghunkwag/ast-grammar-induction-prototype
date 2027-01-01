"""Exact counterfactual fits over the original 4,096 schedules. Never opens newcomers."""
import argparse
import json
import multiprocessing
import os
from pathlib import Path
import signal
import time

import numpy as np

from causes import policies,screen
from compare import cpu,digest,lock
from hiring.controls import check
from hiring.run import interrupt,worker_start
from innovation.screen import arrays_digest,sha
from interleave import mix
from judge import causes,home
from pooling.tables import _PRICES,_UNIT

DEST = screen.DEST
ARCHIVE = DEST/"objectives.npz"
RECEIPT = DEST/"objectives.json"
ROOT = screen.ROOT/"objectives"
FILES = ("causes/GENERALIZATION.md","causes/generalization.py","tests/test_causes_generalization.py",
         "causes/results/paths.npz","causes/results/summary.json")


def vectors(bins):
    """First birth in chronological order, grouped in lexicographic vector order."""
    check(bins.shape==(32,4) and bins.dtype==np.int8 and ((bins>=0)&(bins<=3)).all(),"Bins")
    masks = np.arange(4096)[:,None]
    ids = np.zeros((4096,32),dtype=np.uint8)
    for t in range(4):
        # At the unavailable stage use bit 12, zero for every 12-bit mask.
        cells = np.where(bins[:,t]==3,12,3*t+bins[:,t])
        ids[(ids==0)&(((masks>>cells)&1)==1)] = t+1
    distinct,inverse = np.unique(ids,axis=0,return_inverse=True)
    return distinct,inverse.ravel()


def unit_price(y,q):
    return _PRICES[np.where(y,q,65536-q)].sum(dtype=np.uint64)


def restore(path,key):
    with np.load(path,allow_pickle=False) as f:
        info = json.loads(f["receipt"].item())
        arrays = {k:f[k] for k in f.files if k!="receipt"}
    check(info["key"]==key and info["digest"]==arrays_digest(arrays.values()),"Changed replay cell")
    return arrays,info


def cell(job):
    i,data,bins,grid,chosen,winner,signature = job
    start,used = time.monotonic(),cpu()
    key = [signature,i]
    dest = ROOT/f"{i:02}.npz"
    if dest.exists():
        return *restore(dest,key),True
    y = np.unpackbits(np.frombuffer(data,dtype=np.uint8)).astype(np.int64)
    codes,b,_ = causes.bank(y,training=True)
    check(np.array_equal(b,bins),"Birth bin drift")
    check(np.array_equal(policies.prices(y,codes),grid),"Fixed path drift")
    actions,index = vectors(b)
    def path(ids):
        return mix.mixture(y,screen.choose(codes,ids))
    units = np.array([unit_price(y,path(row)) for row in actions],dtype=np.uint64)
    arrays = dict(units=units)
    if chosen is not None:
        best = int(units[index].argmin())
        check(best==winner[0] and len(units)==winner[1],"Changed retrospective optimum")
        q = np.column_stack([path(actions[index[m]]) for m in chosen.flat])
        arrays.update(costs=home.price(y,q).reshape(8,4,3),
                      hashes=np.array([sha(x,"<u2") for x in q.T],dtype="S64").reshape(8,4))
    info = dict(key=key,digest=arrays_digest(arrays.values()),elapsed_s=time.monotonic()-start,cpu_s=cpu()-used)
    tmp = dest.with_suffix(".tmp")
    with tmp.open("wb") as f:
        np.savez_compressed(f,**arrays,receipt=json.dumps(info))
        f.flush()
        os.fsync(f.fileno())
    tmp.replace(dest)
    return *restore(dest,key),False


def objectives(bins,prices,units):
    """Expand one segment's exact costs. The sum over widths exceeds uint64."""
    actions,index = vectors(bins)
    check(units.shape==(len(actions),) and units.dtype==np.uint64 and (units>0).all(),"Price table")
    width = prices[np.arange(32),actions].astype(object).sum(axis=1)
    return np.column_stack((width[index],units[index].astype(object)))


def fit(a,tables):
    # This function consumes historical prices and the original historical fits only.
    check(len(tables)==72,"Training inventory")
    panel = np.array([objectives(b,p,u) for b,p,u in zip(a["train_bins"].reshape(72,32,4),
                      a["training"].reshape(72,32,5),tables,strict=True)]).reshape(9,8,4096,2)
    masks = np.empty((9,8,4),dtype=np.uint16)
    history = np.empty((9,8,3,2),dtype=np.float64)
    for w in range(9):
        local = panel[w,:,:,1].sum(axis=0).argmin()
        foreign = panel[np.arange(9)!=w].sum(axis=0)
        for k,row in enumerate(foreign):
            stage = int(a["rules"][k,w,0,0] @ (1<<np.arange(12)))
            joint,mixture = row.argmin(axis=0)
            masks[w,k] = stage,joint,mixture,local
            history[w,k] = row[[stage,joint,mixture]].astype(float)/_UNIT/(128*8)/[32,1]
    return masks,history


def validate(a,x):
    expected = dict(vectors=((90,),np.int64),masks=((9,8,4),np.uint16),history=((9,8,3,2),np.float64),
                    costs=((9,8,2,4,3),np.float64),hashes=((9,8,2,4),"S64"))
    check(set(x)==set(expected)|{"units"},"Unexpected archive")
    for name,(shape,dtype) in expected.items():
        check(x[name].shape==shape and x[name].dtype==np.dtype(dtype),name)
    counts,units = x["vectors"],x["units"]
    check(((counts>0)&(counts<=4096)).all() and units.shape==(counts.sum(),) and
          units.dtype==np.uint64 and (units>0).all(),"Invalid units")
    tables = np.split(units,counts.cumsum()[:-1])
    masks,history = fit(a,tables[:72])
    check(np.array_equal(masks,x["masks"]) and np.array_equal(history,x["history"]),"Historical fits")
    costs = x["costs"]
    check((np.diff(costs,axis=-1,prepend=0.)>0).all() and np.isfinite(costs).all(),"Nonpositive cost")
    for w in range(9):
        for j in range(2):
            part = tables[72+2*w+j]
            _,index = vectors(a["bins"][w,j])
            winner,n,_ = a["search"][w,j]
            check(len(part)==n and part[index].argmin()==winner and
                  int(part[index[winner]])/_UNIT==a["costs"][0,w,j,63,2],"Best mask")
            for m,col in ((0,52),(sum(1<<k for k in (2,5,8,11)),54)):
                check(int(part[index[m]])/_UNIT==a["costs"][0,w,j,col,2],"Private control")
            fees = part[index[masks[w]]].astype(float)/_UNIT
            check(np.array_equal(costs[w,:,j,:,2],fees),"Repriced proposal")
            check(np.array_equal(costs[w,:,j,0],a["costs"][:8,w,j,55]) and
                  np.array_equal(x["hashes"][w,:,j,0],a["hashes"][:8,w,j,55]),"Stage drift")
            by_vector = {}
            for k,m in np.ndindex(8,4):
                key = index[masks[w,k,m]]
                pair = (x["hashes"][w,k,j,m],tuple(costs[w,k,j,m]))
                check(len(pair[0])==64 and by_vector.setdefault(key,pair)==pair,"Alias drift")
    return True


def source():
    return {p:digest(Path(p)) for p in FILES}


def collect(a,signature):
    data = home.streams()
    jobs = [(8*w+k,data[w][128*k:128*(k+1)],a["train_bins"][w,k],a["training"][w,k],
             None,None,signature) for w,k in np.ndindex(9,8)]
    with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as pool:
        training = pool.map(cell,jobs,chunksize=1)
        print("Verified 72 historical price tables",flush=True)
        masks,history = fit(a,[x["units"] for x,_,_ in training])
        jobs = [(72+2*w+j,data[w][off:off+200],a["bins"][w,j],a["grid"][w,j,4:].T,
                 masks[w],a["search"][w,j],signature) for w in range(9)
                for j,off in enumerate(screen.OFFSETS)]
        recipients = pool.map(cell,jobs,chunksize=1)
        pool.close()
        pool.join()
    cells = training+recipients
    prices = [x["units"] for x,_,_ in cells]
    x = dict(masks=masks,history=history,vectors=np.array(list(map(len,prices)),dtype=np.int64),
             units=np.concatenate(prices))
    for k in ("costs","hashes"):
        x[k] = np.stack([r[k] for r,_,_ in recipients]).reshape(9,2,8,4,-1).swapaxes(1,2)
    x["hashes"] = x["hashes"][...,0]
    return x,[info for _,info,_ in cells],[j for j,(_,_,r) in enumerate(cells) if r]


def run():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        start,used = time.monotonic(),cpu()
        check(not RECEIPT.exists(),"Completed objective study exists")
        ROOT.mkdir(exist_ok=True)
        files = source()
        _,a = home.audit(screen,True)
        x,work,reused = collect(a,home.version(files))
        validate(a,x)
        check(files==source(),"Changed replay sources")
        tmp = ARCHIVE.with_suffix(".tmp")
        with tmp.open("wb") as f:
            np.savez_compressed(f,**x)
        tmp.replace(ARCHIVE)
        meta = dict(files=files,sha256=digest(ARCHIVE),bytes=ARCHIVE.stat().st_size,
                    elapsed_s=time.monotonic()-start,cpu_s=cpu()-used+sum(work[j]["cpu_s"] for j in reused),
                    work=work,reused=reused)
        tmp = RECEIPT.with_suffix(".tmp")
        tmp.write_text(json.dumps(meta,allow_nan=False,indent=2)+"\n")
        tmp.replace(RECEIPT)
        print("Verified all 18 recipient fragments",flush=True)


def audit(private=False):
    doc,a = home.audit(screen,private)
    meta = json.loads(RECEIPT.read_text())
    check(meta["files"]==source() and meta["sha256"]==digest(ARCHIVE) and
          meta["bytes"]==ARCHIVE.stat().st_size,"Changed objective evidence")
    with np.load(ARCHIVE,allow_pickle=False) as f:
        x = dict(f)
    validate(a,x)
    signature = home.version(meta["files"])
    check(len(meta["work"])==90 and meta["reused"]==sorted(set(meta["reused"])) and
          set(meta["reused"])<=set(range(90)),"Cell inventory")
    for i,t in enumerate(np.split(x["units"],x["vectors"].cumsum()[:-1])):
        portions = [t]
        if i>=72:
            w,j = divmod(i-72,2)
            portions += [x[k][w,:,j] for k in ("costs","hashes")]
        item = meta["work"][i]
        check(item["key"]==[signature,i] and item["digest"]==arrays_digest(portions),"Changed fragment")
        if private:
            _,receipt = restore(ROOT/f"{i:02}.npz",[signature,i])
            check(item==receipt,"Changed local receipt")
    return doc,a,x,meta


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    flags = parser.add_mutually_exclusive_group()
    flags.add_argument("--run",action="store_true")
    flags.add_argument("--private",action="store_true")
    args = parser.parse_args()
    if args.run:
        run()
    else:
        from causes.contrast import render
        report = render(*audit(args.private))
        (DEST/"GENERALIZATION.md").write_text(report)
        print("Verified 90 cells and regenerated the objective report")
