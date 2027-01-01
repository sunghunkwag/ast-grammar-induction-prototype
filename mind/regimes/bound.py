"""Answer-aware upper bound on granting dormant reads once per group."""
import argparse
from fractions import Fraction
import json
from math import isfinite
import multiprocessing
import os
from pathlib import Path
import signal
import time

import numpy as np

from carry.prior import MARGIN,judge_check
from compare import cpu,digest,lock
from hiring.controls import check
from hiring.run import interrupt,worker_start
from innovation.screen import arrays_digest,sha
from interleave import mix
from judge import extended,home,regimes
from merging.matching import load_cell,posterior_check
from merging.veto import ceiling,fees
from pooling.tables import _PRICES,_UNIT
from renewal.report import write
from specialize.score import CHARGE

ROOT = Path("local/regimes/bound")
DEST = Path("regimes/results")
ARCHIVE = DEST/"bound.npz"
RECEIPT = DEST/"bound.json"
FILES = ("regimes/SCREEN.md","regimes/bound.py","regimes/bound_report.py",
         "tests/test_regimes_bound.py","regimes/screen.py","regimes/verify.py",
         "regimes/results/summary.json","regimes/results/paths.npz","judge/regimes.py",
         "merging/matching.py","merging/veto.py","carry/prior.py","interleave/mix.py",
         "pooling/tables.py","judge/home.py","judge/extended.py")
NAMES = ("Best mask and width","Group choices, best width",
         "Group choices, uniform mixture","Arbitrary starting weights, ceiling")
WIDTHS = range(2,34)
N = 1600


def choices(y,codes,s):
    """A single decision for the entire group, including any partial last one."""
    check(1<=len(y)<=N and codes.shape==(len(y),4) and codes.dtype.kind in 'iu'
          and np.all((0<codes)&(codes<65536)) and s in WIDTHS,"Invalid head bank")
    assigned = np.where(y[:,None],codes,65536-codes)
    # The most expensive possible width costs 1,600 * 16 * 2^49 < 2^64.
    groups = np.add.reduceat(_PRICES[assigned],np.arange(0,len(y),s),axis=0)
    winners = groups.argmin(axis=1)
    path = codes[np.arange(len(y)),winners[np.arange(len(y))//s]]
    cost = groups.min(axis=1).sum()
    check(cost==fees(y,path[:,None])[0],"Group replay drift")
    return winners,path,cost,groups.sum(axis=0)


def reconstruct(y,bank,expected):
    """Decode each mask independently, checking all query prices and hashes."""
    cells,codes = bank["cells"].astype(np.int16),bank["codes"]
    check(cells.shape==(len(y),32,2) and np.all((0<=cells)&(cells<=8))
          and codes.shape==(len(y),32,4) and codes.dtype==np.int32
          and np.all((0<codes)&(codes<65536)),"Wrong group inventory")
    check(np.array_equal(expected["stats"],bank["stats"]),"Changed profile assignments")
    fixed = np.empty((32,256),dtype=np.uint64)
    table = np.empty((len(y),256),dtype=np.int32)
    t = np.arange(len(y))[:,None]
    for m in range(256):
        read = (m>>cells)&1
        q = codes[t,np.arange(32),read[:,:,0]+2*read[:,:,1]]
        fixed[:,m] = fees(y,q)
        table[:,m] = mix.mixture(y,np.ascontiguousarray(q))
        if m in (0,255):
            posterior_check(y,q,table[:,m])
    tags = np.array([sha(p,"<u2") for p in table.T],dtype="S64")
    for k,v in dict(grid=fees(y,table),tags=tags,trace=home.price(y,table)).items():
        check(np.array_equal(expected[k],v),f"Changed query {k}")
    return fixed


def replay(data,expected):
    y = np.unpackbits(np.frombuffer(data,dtype=np.uint8)).astype(np.int64)
    check(len(y)==N,"Wrong query size")
    bank = regimes.bank(y)
    fixed = reconstruct(y,bank,expected)
    q = np.empty((N,32),dtype=np.int32)
    totals = np.empty((32,6),dtype=np.uint64)
    counts = np.empty((32,4),dtype=np.int64)
    partial = np.zeros((32,2),dtype=np.int64)
    masks = fixed.argmin(axis=1).astype(np.uint8)
    totals[:,4] = fixed.min(axis=1)
    for i,s in enumerate(WIDTHS):
        cells = bank["cells"][:,i]
        codes = bank["codes"][:,i]
        check(np.all(cells==cells[::s][np.arange(N)//s]) and np.all(cells[:s]==8)
              and np.all(codes[:s]==32768),"Invalid group boundary")
        winners,q[:,i],totals[i,5],totals[i,:4] = choices(y,codes,s)
        counts[i] = np.bincount(winners,minlength=4)
        if N%s:
            partial[i] = cells[-1]<8
    check(np.array_equal(totals[:,[0,3]],fixed[:,[0,255]]),"Missing profile changed forecast")
    mixed = mix.mixture(y,q)
    posterior_check(y,q,mixed)
    emitted = np.column_stack((q[:,totals[:,5].argmin()],mixed))
    codes = bank["codes"].reshape(N,128)
    k = ceiling(np.where(y[:,None],codes,65536-codes))
    return dict(totals=totals,masks=masks,counts=counts,partial=partial,
                costs=fees(y,emitted),rounding=np.int64(k),
                hashes=np.array([sha(p,"<u2") for p in emitted.T],dtype="S64"))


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


def validate(x,stats):
    layout = dict(totals=((32,6),"<u8"),masks=((32,),"u1"),counts=((32,4),"<i8"),
                  partial=((32,2),"<i8"),rounding=((),"<i8"),hashes=((2,),"S64"),costs=((2,),"<u8"))
    check(set(x)==set(layout),"Changed bound archive")
    for k,(shape,dtype) in layout.items():
        check(x[k].shape==(9,*shape) and x[k].dtype==np.dtype(dtype),f"Changed array {k}")
    t,c,p,m = (x[k] for k in ("totals","counts","partial","masks"))
    s = np.arange(2,34)
    check(np.all(t[:,:,5]>=s*_UNIT) and np.all(t<=N*16*_UNIT)
          and np.all(t[:,:,4]<=t[:,:,0]) and np.all(t[:,:,4]<=t[:,:,3])
          and np.all(t[:,:,5]<=t[:,:,:5].min(axis=2))
          and np.array_equal(t[:,:,4]==t[:,:,0],m==0)
          and np.all((m!=255)|(t[:,:,4]==t[:,:,3])),"Invalid price relaxation")
    check(np.all(c>=0) and np.all(c[:,:,0]>=2) and np.all(c.sum(axis=2)==(N+s-1)//s)
          and np.all((p>=0)&(p<2)) and np.all(p[:,:,1]<=p[:,:,0]) and np.all(p[:,N%s==0]==0)
          and np.all(c[:,:,1:].sum(axis=2)<=stats[:,:,6]+p[:,:,0])
          and np.all(c[:,:,2:].sum(axis=2)<=stats[:,:,7]+p[:,:,1])
          and np.array_equal(t[:,:,5]<t[:,:,0],c[:,:,1:].sum(axis=2)>0),"Bad group inventory")
    check(all(len(bytes.fromhex(h.decode()))==32 for h in x["hashes"].flat),"Bad witness hash")
    for w in range(9):
        k = int(x["rounding"][w])
        fixed,mixed = map(int,x["costs"][w])
        check(1<=k<=N and fixed==t[w,:,5].min() and mixed+k*_UNIT>=fixed
              and 0<mixed<=fixed+(6+k)*_UNIT,"Inconsistent mixture")


def ratios(a,x):
    """Always retain the original per-visit fallback and charged denominator."""
    visits = []
    for w in range(9):
        restricted = Fraction(int(x["totals"][w,:,4].min()),_UNIT)
        fixed,mixed = [Fraction(int(v),_UNIT) for v in x["costs"][w]]
        options = (restricted,fixed,mixed,fixed-int(x["rounding"][w])-MARGIN)
        def visit(row):
            ref = Fraction(float(row[:96].min()))
            return [Fraction(float(row[0]))+Fraction(CHARGE),
                    *[max(0,ref-fee) for fee in options]]
        visits.append([visit(row) for row in a["costs"][:,w,1,:,2]])
    def summarize(group):
        d,*gains = map(sum,zip(*sum(group,[]),strict=True))
        return [100*g/d for g in gains]
    return summarize(visits),[summarize(visits[:i]+visits[i+1:]) for i in range(9)]


def files():
    return {k:digest(Path(k)) for k in FILES}


def run():
    from regimes import screen,verify
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        start,used = time.monotonic(),cpu()
        check(not RECEIPT.exists(),"Completed permission bound")
        ROOT.mkdir(exist_ok=True)
        pinned = files()
        version = home.version(pinned)
        verify.verify(True)
        with np.load(DEST/"paths.npz",allow_pickle=False) as f:
            a = {k:f[k] for k in ("grid","tags","trace","stats")}
        data = extended.supplied()
        offset = screen.OFFSETS[1]
        jobs = [(w,version,stream[offset:offset+200],{k:v[w,1] for k,v in a.items()})
                for w,stream in enumerate(data)]
        with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as pool:
            rows = pool.map(cell,jobs,chunksize=1)
            pool.close()
            pool.join()
        judge_check()
        x = home.stack([r for r,_,_ in rows])
        validate(x,a["stats"][:,1])
        check(pinned==files(),"Source drift")
        tmp = ARCHIVE.with_suffix(".tmp")
        with tmp.open("wb") as f:
            np.savez_compressed(f,**x)
        tmp.replace(ARCHIVE)
        d = dict(files=pinned,sha256=digest(ARCHIVE),bytes=ARCHIVE.stat().st_size,numpy=np.__version__,
                 work=[info for _,info,_ in rows],reused=[w for w,(_,_,r) in enumerate(rows) if r],
                 elapsed_s=time.monotonic()-start,cpu_s=cpu()-used+sum(i["cpu_s"] for _,i,r in rows if r))
        tmp = RECEIPT.with_suffix(".tmp")
        tmp.write_text(json.dumps(d,indent=2,allow_nan=False)+"\n")
        tmp.replace(RECEIPT)


def audit(private=False):
    from regimes import verify
    verify.verify(private)
    with np.load(DEST/"paths.npz",allow_pickle=False) as f:
        a = dict(costs=f["costs"],stats=f["stats"][:,1])
    d = json.loads(RECEIPT.read_text())
    check(d["files"]==files() and digest(ARCHIVE)==d["sha256"] and
          ARCHIVE.stat().st_size==d["bytes"] and len(d["work"])==9
          and d["reused"]==sorted(set(d["reused"])&set(range(9))),"Changed evidence")
    with np.load(ARCHIVE,allow_pickle=False) as f:
        x = dict(f)
    validate(x,a["stats"])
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
        from regimes.bound_report import render
        write(DEST/"BOUND.md",render(*audit(args.private)))
        print("Verified group read bound")
