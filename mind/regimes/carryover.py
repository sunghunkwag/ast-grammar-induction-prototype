"""Separate forecasts that read dormant profiles from effects after a return."""
import argparse
import json
from math import isfinite
import multiprocessing
import os
from pathlib import Path
import signal
import time

import numpy as np

from compare import cpu,digest,lock
from hiring.controls import check
from hiring.run import interrupt,worker_start
from hiring.stats import _interval
from innovation.score import group
from innovation.screen import arrays_digest,sha
from interleave.mix import mixture
from judge import extended,home
from merging.matching import load_cell
from regimes import screen,shadow,verify
from renewal.report import write

ROOT = screen.ROOT/"carryover"
DEST = screen.DEST
ARCHIVE = DEST/"carryover.npz"
RECEIPT = DEST/"carryover.json"
FILES = ("regimes/CARRYOVER.md","regimes/carryover.py","regimes/shadow.py","regimes/carry_report.py",
         "tests/test_regimes_carryover.py","tests/test_regimes_shadow.py","regimes/verify.py",
         "regimes/bound.py","regimes/results/summary.json","regimes/results/paths.npz")
COLS = (90,96,91,97)
LABELS = ("Deny","Foreign","Allow","Shuffle")
CONTRASTS = (
    "Read with retention","Keep counts with denial","Both vs neither","Interaction",
    "Read with erasure","Keep counts with reads","Allow vs deny, retain","Allow vs deny, erase",
    "Foreign vs allow, retain","Foreign vs allow, erase","Foreign vs shuffle, retain",
    "Foreign vs shuffle, erase","Keep counts with allow","Keep counts with shuffle")
WINDOWS = ("1–25","26–100","101–200","1–200")


def arms(rule):
    return 0,int(rule[0]),255,int(rule[1])


def replay(data,expected):
    y = np.unpackbits(np.frombuffer(data,dtype=np.uint8)).astype(np.int64)
    check(len(y)==1600,"Missing query")
    bank = shadow.replay(y)
    check(np.array_equal(bank["stats"],expected["stats"]) and
          np.array_equal(screen.access(bank),expected["access"]),"Archive or access drift")
    restart = mixture(y,np.ascontiguousarray(bank["extra"]))
    check(sha(restart,"<u2").encode()==expected["restart"],"Reset counts diverged")
    fitted = np.array([arms(m) for m in expected["masks"]])
    masks = np.unique(fitted)
    fee,hashes = [],[]
    for k in ("erased","codes"):
        # Apply identical permissions to both archives. Each width posterior starts empty.
        predictions = []
        for m in masks:
            cells = bank["cells"].astype(np.int16)
            read = (int(m)>>cells)&1
            heads = read[:,:,0]+2*read[:,:,1]
            q = bank[k][np.arange(len(y))[:,None],np.arange(32),heads]
            predictions.append(mixture(y,np.ascontiguousarray(q)))
        table = np.column_stack(predictions)
        fee.append(home.price(y,table))
        hashes.append(np.array([sha(q,"<u2") for q in predictions],dtype="S64"))
    select = np.searchsorted(masks,fitted)
    prices = np.stack(fee,axis=1)[select]
    tags = np.stack(hashes,axis=1)[select]
    check(np.array_equal(prices[:,:,1],expected["prices"]) and
          np.array_equal(tags[:,:,1],expected["tags"]),"Independent chronological replay drift")
    return dict(prices=prices,tags=tags,unique=np.int64(len(masks)),
                resets=np.int64(bank["stats"][:,2:4].sum()))


def expected(a,w):
    return dict(masks=a["masks"][:,w,1],prices=a["costs"][:,w,1][:,COLS],
                tags=a["hashes"][:,w,1][:,COLS],restart=a["hashes"][0,w,1,93],
                stats=a["stats"][w,1],access=a["access"][w,1])


def validate(x,a):
    layout = dict(prices=((16,4,2,3),"<f8"),tags=((16,4,2),"S64"),unique=((),"<i8"),resets=((),"<i8"))
    check(set(x)==set(layout),"Changed archive")
    for k,(shape,dtype) in layout.items():
        check(x[k].shape==(9,*shape) and x[k].dtype==np.dtype(dtype),f"Bad {k}")
    increments = np.diff(x["prices"],axis=-1,prepend=0.)
    check(np.isfinite(increments).all() and np.all((increments>0)&(increments<=[3200,9600,12800])),
          "Invalid prices")
    for w in range(9):
        e = expected(a,w)
        check(e["stats"][:,2:4].sum()==x["resets"][w],"Reset count drift")
        check(np.array_equal(x["prices"][w,:,:,1],e["prices"]) and
              np.array_equal(x["tags"][w,:,:,1],e["tags"]),"Original paths changed")
        seen,duplicates = {},{}
        for i,rules in enumerate(e["masks"]):
            for j,m in enumerate(arms(rules)):
                tags = tuple(x["tags"][w,i,j])
                check(seen.setdefault(m,tags)==tags and (x["resets"][w] or tags[0]==tags[1]),
                      "Mask aliases changed")
                for k,h in enumerate(tags):
                    row = x["prices"][w,i,j,k]
                    check(len(bytes.fromhex(h.decode()))==32 and np.array_equal(duplicates.setdefault(h,row),row),
                          "Inconsistent path")
        check(len(seen)==x["unique"][w],"Unique mask drift")


def effects(prices):
    # [destination, seed, rule, retain, prefix] -> one saving per query and window
    raw = np.concatenate((np.diff(prices,axis=-1,prepend=0.),prices[...,2:]),axis=-1)/[25,75,100,200]
    (d0,d1),(f0,f1),(a0,a1),(s0,s1) = raw.transpose(2,3,1,0,4)
    results = [d1-f1,d0-d1,d0-f1,(d1-f1)-(d0-f0),d0-f0,f0-f1,d1-a1,d0-a0,
               a1-f1,a0-f0,s1-f1,s0-f0,a0-a1,s0-s1]
    return dict(zip(CONTRASTS,results,strict=True))


def describe(values):
    check(values.shape==(16,9),"Missing pairs")
    seed = _interval(values.mean(axis=1).tolist())
    panel = group(seed["pairs"])
    homes = values.mean(axis=0)
    omitted = (homes.sum()-homes)/8
    return dict(seed=seed,panel=panel,homes=homes.tolist(),omit=omitted.tolist(),
                robust=bool(seed["mean"]>=.01 and panel["lower"]>0 and omitted.min()>0))


def summarize(x):
    return {name:[describe(v) for v in row.transpose(2,0,1)] for name,row in effects(x["prices"]).items()}


def cell(job):
    w,version,data,expected = job
    key = [version,w]
    target = ROOT/f"{w:02}.npz"
    if target.exists():
        return *load_cell(target,key),True
    t,used = time.monotonic(),cpu()
    row = replay(data,expected)
    d = dict(key=key,sha256=arrays_digest(row.values()),elapsed_s=time.monotonic()-t,cpu_s=cpu()-used)
    tmp = target.with_suffix(".tmp")
    with tmp.open("wb") as f:
        np.savez_compressed(f,**row,receipt=json.dumps(d))
        f.flush()
        os.fsync(f.fileno())
    tmp.replace(target)
    return *load_cell(target,key),False


def files():
    return {k:digest(Path(k)) for k in FILES}


def run():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        start,used = time.monotonic(),cpu()
        check(not RECEIPT.exists(),"Completed carryover study")
        ROOT.mkdir(exist_ok=True)
        pinned = files()
        version = home.version(pinned)
        verify.verify(True)
        with np.load(DEST/"paths.npz",allow_pickle=False) as f:
            a = dict(f)
        data = extended.supplied()
        offset = screen.OFFSETS[1]
        jobs = [(w,version,stream[offset:offset+200],expected(a,w)) for w,stream in enumerate(data)]
        with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as pool:
            rows = pool.map(cell,jobs,chunksize=1)
            pool.close()
            pool.join()
        x = home.stack([r for r,_,_ in rows])
        validate(x,a)
        analysis = summarize(x)
        check(pinned==files(),"Source drift")
        tmp = ARCHIVE.with_suffix(".tmp")
        with tmp.open("wb") as f:
            np.savez_compressed(f,**x)
        tmp.replace(ARCHIVE)
        d = dict(analysis=analysis,files=pinned,sha256=digest(ARCHIVE),bytes=ARCHIVE.stat().st_size,numpy=np.__version__,
                 work=[info for _,info,_ in rows],reused=[w for w,(_,_,r) in enumerate(rows) if r],
                 elapsed_s=time.monotonic()-start,cpu_s=cpu()-used+sum(i["cpu_s"] for _,i,r in rows if r))
        tmp = RECEIPT.with_suffix(".tmp")
        tmp.write_text(json.dumps(d,indent=2,allow_nan=False)+"\n")
        tmp.replace(RECEIPT)


def audit(private=False):
    verify.verify(private)
    with np.load(DEST/"paths.npz",allow_pickle=False) as f:
        a = dict(f)
    d = json.loads(RECEIPT.read_text())
    check(d["files"]==files() and digest(ARCHIVE)==d["sha256"] and
          ARCHIVE.stat().st_size==d["bytes"] and len(d["work"])==9
          and d["reused"]==sorted(set(d["reused"])&set(range(9))),"Changed evidence")
    with np.load(ARCHIVE,allow_pickle=False) as f:
        x = dict(f)
    validate(x,a)
    check(d["analysis"]==summarize(x),"Changed effect estimates")
    for w,receipt in enumerate(d["work"]):
        key = [home.version(d["files"]),w]
        check(receipt["key"]==key and receipt["sha256"]==arrays_digest(r[w] for r in x.values()),
              "Receipt mismatch")
        if private:
            _,r = load_cell(ROOT/f"{w:02}.npz",key)
            check(r==receipt,"Private receipt drift")
    check(all(isfinite(info[k]) and info[k]>0 for info in [d,*d["work"]]
              for k in ("cpu_s","elapsed_s")),"Invalid timing")
    return d,a,x


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    flags = cli.add_mutually_exclusive_group()
    flags.add_argument("--run",action="store_true")
    flags.add_argument("--private",action="store_true")
    args = cli.parse_args()
    if args.run:
        run()
    else:
        from regimes.carry_report import render
        write(DEST/"CARRYOVER.md",render(*audit(args.private)))
        print("Verified profile carryover effects")
