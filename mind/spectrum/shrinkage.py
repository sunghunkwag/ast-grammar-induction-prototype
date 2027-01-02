"""Disentangle a finer historical partition from the induced change in smoothing."""
import argparse
import json
from math import isfinite
from pathlib import Path
import signal
import time

import numpy as np

from compare import cpu,digest,lock
from hiring.controls import check
from hiring.run import interrupt
from influence.screen import checkpoint
from innovation.screen import arrays_digest
from interleave.mix import mixture
from judge import extended,home,spectrum
from spectrum import analysis,diagnostic,screen,verify
from renewal.report import write

ROOT = screen.ROOT/"shrinkage"
DEST = screen.DEST
ARCHIVE = DEST/"shrinkage.npz"
RECEIPT = DEST/"shrinkage.json"
FILES = ("spectrum/SHRINKAGE.md","spectrum/shrinkage.py","tests/test_spectrum_shrinkage.py",
         "influence/screen.py",*diagnostic.FILES)
OBSERVED = [183,187,185]
PERIODS = ("First 25","Next 75","Last 100","Whole query")
STAGES = ("Long","Short")


def policies(a,w):
    """Three locked estimates and two projections on the same donor histories."""
    fits = verify.refits(a,w)
    train = a["training"].astype(np.int64)
    donor = train.sum(axis=0)-train[w]
    groups = [fits[:8],fits[156:164],fits[140:148]]
    for k in ("long","movement"):
        tied = spectrum.normalize(donor,volume=3,omit=k)
        # Collapse by an independent index mapping before integer division.
        check(all(np.array_equal(v,verify.estimate(r,3,k)) for v,r in zip(tied,donor,strict=True)),
              "Different tied factors")
        groups.append(tied)
    return np.stack(groups,axis=1)


def original(a,w,key):
    row = a[key][:8,w,1]
    return row[:,OBSERVED]


def sample(y,a,w):
    tables = policies(a,w)
    bank = spectrum.members(spectrum.features(y),tables.reshape(40,16,162))
    q = np.column_stack([mixture(y,np.ascontiguousarray(b)) for b in bank.transpose(1,0,2)])
    costs = home.price(y,q).reshape(8,5,3)
    tags = diagnostic.hashes(q).reshape(8,5)
    check(np.array_equal(tags[:,:3],original(a,w,"hashes")) and
          np.array_equal(costs[:,:3],original(a,w,"costs")),"Archived contrast changed")
    return dict(prices=costs,tags=tags)


def collect(a,files,private):
    data,_ = extended.verify_inputs(screen.OFFSETS)
    offset = screen.OFFSETS[1]
    rows,infos,reused = [],[],[]
    for w,buf in enumerate(data):
        path = ROOT/f"{w:02}.npz"
        if path.exists():
            reused.append(w)
        def build():
            return sample(screen.bits(buf[offset:offset+200]),a,w)
        saved = checkpoint(path,[home.version(files),w],None if private else build)
        if private:
            fresh = build()
            check(all(np.array_equal(saved[k],v) for k,v in fresh.items()),"Private drift")
        with np.load(path,allow_pickle=False) as f:
            infos.append(json.loads(f["info"].item()))
        rows.append(saved)
    return home.stack(rows),infos,reused


def contrasts(a,x):
    p,h = x["prices"],x["tags"]
    delta = np.diff(p,axis=-1,prepend=0.)
    check(set(x)=={"prices","tags"} and p.dtype==np.float64 and p.shape==(9,8,5,3) and
          h.dtype==np.dtype("S64") and h.shape==p.shape[:-1] and
          all(len(bytes.fromhex(t.decode()))==32 for t in h.flat) and (delta>0).all()
          and (delta<=[3200,9600,12800]).all(),"Bad shrinkage archive")
    for w in range(9):
        check(np.array_equal(p[w,:,:3],original(a,w,"costs")) and
              np.array_equal(h[w,:,:3],original(a,w,"hashes")),"Archived contrast drift")
        copies = {}
        for tag,prices in zip(h[w].flat,p[w].reshape(-1,3),strict=True):
            check(np.array_equal(copies.setdefault(tag,prices),prices),"Repeated trajectory changed")
    v = np.concatenate((delta,p[...,2:]),axis=-1)/[25,75,100,200]
    coarse,tied,detailed = v[:,:,[1,2]],v[:,:,[3,4]],v[:,:,[0,1]]
    out = np.stack((coarse-tied,tied-detailed,coarse-detailed),axis=-1)
    check(np.allclose(out[...,0]+out[...,1],out[...,2],atol=1e-13,rtol=0),"Split mismatch")
    return out


def verdict(values):
    return bool(analysis.passes(values[:,:,:,2,1]*[-1,1]))


def render(d,values):
    status = "passed" if verdict(values) else "failed"
    out = ["# What did splitting the movement history change?", "",
           f"The [post hoc hypothesis](../SHRINKAGE.md) **{status}**. At equal total prior "
           "mass it predicts a cost from the long sign and a saving from the short sign in "
           "the final 100 bytes, including after each single destination omission.","",
           "The short split goes from no signs to the eight-group sign. The long split adds "
           "the 32-group sign to the eight-group sign. The comparison first triples the "
           "coarse prior from two to six hits and the equivalent exposure. It then lets each "
           "sign have its own factor with two prior hits. Thus the second step holds total "
           "prior mass fixed. The two steps sum to the original contrast. All recipients use "
           "the original private base masses and online width mixing.","",
           "Positive entries are raw bits saved per byte by each step. Intervals describe "
           "paired variation across eight donor panels. The nine queries recur in every "
           "panel. The last column omits one destination at a time."]
    for k,name in enumerate(STAGES):
        out += ["",f"## {name} split","","| Window | Step | Savings | Panel 95% | Drop one home |",
                "| --- | --- | ---: | ---: | ---: |"]
        for j,period in enumerate(PERIODS):
            for r,label in enumerate(("Increase prior","Split signs","Combined")):
                out.append(f"| {period} | {label} | {analysis.summary(values[:,:,k,j,r])} |")
        out += ["","### Last 100 bytes"]
        analysis.observations(out,values[:,:,k,2],("Increase prior","Split signs","Combined"))
    out += ["","The intermediate estimate ties the three detailed rates before clipping "
            "and rounding using their smoothed exposures. Splitting can also affect clipping "
            "and rounding. This order of attribution is one possible decomposition. "
            "It cannot authorize implementation or count as an independent replication.","",
            f"The calculation took {d['cpu_s']:.2f} CPU seconds in {d['elapsed_s']:.2f} "
            "elapsed seconds including a public primary audit. It verified 216 existing "
            "query paths and priced 144 tied interventions. Each of the 360 paths uses "
            "16 widths and 1,600 bits. [Prices](shrinkage.npz) · [Receipt](shrinkage.json) · "
            "[Code](../shrinkage.py)",""]
    return "\n".join(out)


def pin():
    return {p:digest(Path(p)) for p in FILES}


def main(args):
    start,used = time.monotonic(),cpu()
    files = pin()
    verify.verify()
    with np.load(DEST/"paths.npz",allow_pickle=False) as f:
        a = dict(f)
    if args.run:
        check(not RECEIPT.exists(),"Completed diagnosis")
        ROOT.mkdir(exist_ok=True)
        x,work,reused = collect(a,files,False)
        passed = verdict(contrasts(a,x))
        tmp = ARCHIVE.with_suffix(".tmp")
        with tmp.open("wb") as f:
            np.savez_compressed(f,**x)
        check(files==pin(),"Source drift")
        tmp.replace(ARCHIVE)
        d = dict(files=files,work=work,reused=reused,passed=passed,numpy=np.__version__,
                 sha256=digest(ARCHIVE),elapsed_s=time.monotonic()-start,
                 cpu_s=cpu()-used+sum(work[w]["cpu_s"] for w in reused))
        tmp = RECEIPT.with_suffix(".tmp")
        tmp.write_text(json.dumps(d,indent=2,allow_nan=False)+"\n")
        tmp.replace(RECEIPT)
    else:
        d = json.loads(RECEIPT.read_text())
        check(d["files"]==files and d["sha256"]==digest(ARCHIVE) and len(d["work"])==9 and
              d["reused"]==sorted(set(d["reused"])&set(range(9))) and
              all(isfinite(d[k]) and d[k]>0 for k in ("cpu_s","elapsed_s")),"Receipt drift")
        with np.load(ARCHIVE,allow_pickle=False) as f:
            x = dict(f)
        for w,r in enumerate(d["work"]):
            check(r["key"]==[home.version(files),w] and
                  r["sha256"]==arrays_digest(col[w] for col in x.values()) and
                  0<r["cpu_s"]<float("inf"),"Cell drift")
        values = contrasts(a,x)
        check(d["passed"]==verdict(values),"Decision drift")
        if args.private:
            exact,work,_ = collect(a,files,True)
            check(all(np.array_equal(x[k],v) for k,v in exact.items()) and work==d["work"],"Replay drift")
        write(DEST/"SHRINKAGE.md",render(d,values))
        print(render(d,values).splitlines()[2])
if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    flags = cli.add_mutually_exclusive_group()
    flags.add_argument("--run",action="store_true")
    flags.add_argument("--private",action="store_true")
    args = cli.parse_args()
    if args.run or args.private:
        with lock():
            signal.signal(signal.SIGTERM,interrupt)
            main(args)
    else:
        main(args)
