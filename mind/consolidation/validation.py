"""Measure whether delayed credit predicts the marginal value of a past vector."""
import argparse
from fractions import Fraction
from itertools import combinations
import json
from math import isfinite
import multiprocessing
import os
from pathlib import Path
import signal
import time

import numpy as np

from carry.prior import judge_check
from compare import cpu,digest,lock
from consolidation import probe
from hiring.controls import check
from hiring.run import interrupt,worker_start
from innovation.screen import arrays_digest,sha
from interleave import mix
from judge import extended,home
from merging.matching import load_cell,posterior_check
from merging.veto import fees
from pooling.tables import _UNIT
from renewal.report import write

ROOT = Path("local/consolidation/validation")
DEST = Path("consolidation/results")
ARCHIVE = DEST/"validation.npz"
RECEIPT = DEST/"validation.json"
FILES = ("consolidation/SCREEN.md","consolidation/VALIDATION.md","consolidation/probe.py",
         "consolidation/validation.py","consolidation/validation_report.py",
         "tests/test_consolidation_probe.py","tests/test_consolidation_validation.py",
         "consolidation/screen.py","consolidation/verify.py",
         "consolidation/results/summary.json","consolidation/results/paths.npz",
         "merging/matching.py","merging/veto.py","carry/prior.py","interleave/mix.py",
         "pooling/tables.py","judge/home.py","judge/extended.py")
N = 1600
WIDTHS = range(2,34)


def expected(a,w):
    masks = [0,240,255,int(a["grown_masks"][w,3])]
    return dict(masks=masks,credits=a["credits"][w,1],
                tags=np.r_[a["hashes"][0,w,1,91:92],a["tags"][w,1,masks]],
                trace=np.vstack((a["costs"][0,w,1,91],a["trace"][w,1,masks])))


def price_probe(y,s,row):
    cells = row["cells"]
    check(len(cells)==len(y)//s-1 and np.all((0<=cells)&(cells<=8))
          and cells[0]==8,"Invalid verdicts")
    # The first assignment scores group 1 (zero-based). Its probe starts at group 2.
    where = np.full(len(y),8,dtype=np.int8)
    where[2*s:len(y)//s*s] = np.repeat(cells[:-1],s)
    q = np.column_stack((row["immediate"],row["removed"]))
    check(q.shape==(len(y),2) and np.all((0<q)&(q<65536)),"Invalid probe codes")
    changed = q[:,0]!=q[:,1]
    check(not changed[where==8].any(),"Intervention outside eligible group")
    counts = np.bincount(cells[:-1],minlength=9)[:8]
    delta = np.bincount(where[changed],minlength=8)
    prices = np.stack([fees(y[where==j],q[where==j]) for j in range(8)])
    check(np.array_equal(prices.sum(axis=0),fees(y[where<8],q[where<8])),
          "Incomplete price partition")
    return counts,delta,prices,cells[-1]


def replay(data,reference):
    y = np.unpackbits(np.frombuffer(data,dtype=np.uint8)).astype(np.int64)
    check(len(y)==N,"Unexpected query length")
    bank = np.empty((N,32,5),dtype=np.int32)
    rows = []
    for i,s in enumerate(WIDTHS):
        row = probe.replay(y,s,reference["masks"])
        check(np.array_equal(np.bincount(row["cells"],minlength=9),reference["credits"][i]),
              "Changed validation cells")
        rows.append(price_probe(y,s,row))
        bank[:,i,0] = row["immediate"]
        bank[:,i,1:] = row["codes"]
    out = dict(zip(("counts","changed","prices","last"),
                   (np.stack(v) for v in zip(*rows,strict=True)),strict=True))
    table = np.empty((N,5),dtype=np.int32)
    for j in range(5):
        raw = np.ascontiguousarray(bank[:,:,j])
        table[:,j] = mix.mixture(y,raw)
        posterior_check(y,raw,table[:,j])
    out["tags"] = np.array([sha(p,"<u2") for p in table.T],dtype="S64")
    out["trace"] = home.price(y,table)
    for k in ("tags","trace"):
        check(np.array_equal(out[k],reference[k]),"Independent replay drift")
    return out


def validate(x,a):
    layout = dict(counts=((32,8),"<i8"),changed=((32,8),"<i8"),prices=((32,8,2),"<u8"),
                  last=((32,),"i1"),tags=((5,),"S64"),trace=((5,3),"<f8"))
    check(set(x)==set(layout),"Unexpected probe members")
    for k,(shape,dtype) in layout.items():
        check(x[k].shape==(9,*shape) and x[k].dtype==np.dtype(dtype),f"Changed array {k}")
    p,c,h,last = (x[k] for k in ("prices","counts","changed","last"))
    original = a["credits"][:,1]
    excluded = (last[:,:,None]==np.arange(9))
    check(np.all((last>=0)&(last<=8)) and np.all(original>=excluded)
          and np.array_equal(c,(original-excluded)[:,:,:8]),"Invalid probe inventory")
    ticks = c*np.arange(2,34)[None,:,None]
    check(np.all((0<=h)&(h<=ticks)) and np.all((p>0)==(ticks[:,:,:,None]>0))
          and np.all(p<=ticks[:,:,:,None].astype(np.uint64)*16*_UNIT)
          and np.all((h>0)|(p[:,:,:,0]==p[:,:,:,1])),"Invalid probe price or contrast")
    for w in range(9):
        ref = expected(a,w)
        for k in ("trace","tags"):
            check(np.array_equal(x[k][w],ref[k]),"Changed independent replay")


def summary(x):
    """Aggregate prices before normalization, using Python integers across widths."""
    c = x["counts"]
    ticks = (c*np.arange(2,34)[None,:,None]).sum(axis=1)
    groups = c.sum(axis=1)
    prices = x["prices"].astype(object).sum(axis=1)
    value = prices[:,:,1]-prices[:,:,0]

    def rates(rows,cells=range(8)):
        ids = np.ix_(rows,list(cells))
        n = int(groups[ids].sum())
        totals = ticks[ids].sum(axis=0)
        savings = value[ids].sum(axis=0)
        positive = np.array(list(cells))>=4
        total = int(totals.sum())
        good = int(totals[positive].sum())
        pos,neg = int(savings[positive].sum()),int(savings[~positive].sum())
        def per(v,n):
            return Fraction(v,n*_UNIT) if n else None
        high,low = per(pos,good),per(neg,total-good)
        gap = high-low if high is not None and low is not None else None
        return n,total,good,high,low,gap,per(-neg,total),per(pos,total)

    all_rows = list(range(9))
    full = rates(all_rows)
    homes = [rates([i]) for i in all_rows]
    def omit(k):
        return [rates([w for w in all_rows if w not in skip]) for skip in combinations(all_rows,k)]
    single,pairs = omit(1),omit(2)
    passed = (full[5] is not None and full[5]>0 and min(full[6:])>=Fraction(1,1000)
              and all(r[6] is not None and min(r[6:])>0 for r in single))
    return full,homes,single,pairs,rates(all_rows,[0,1,4,5]),rates(all_rows,[2,3,6,7]),passed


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
    from consolidation import screen,verify
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        start,used = time.monotonic(),cpu()
        check(not RECEIPT.exists(),"Completed validation")
        ROOT.mkdir(exist_ok=True)
        pinned = files()
        version = home.version(pinned)
        verify.verify(True)
        with np.load(DEST/"paths.npz",allow_pickle=False) as f:
            a = dict(f)
        data = extended.supplied()
        offset = screen.OFFSETS[1]
        jobs = [(w,version,stream[offset:offset+200],expected(a,w))
                for w,stream in enumerate(data)]
        with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as pool:
            rows = pool.map(cell,jobs,chunksize=1)
            pool.close()
            pool.join()
        judge_check()
        x = home.stack([r for r,_,_ in rows])
        validate(x,a)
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
    from consolidation import verify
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
        from consolidation.validation_report import render
        write(DEST/"VALIDATION.md",render(*audit(args.private)))
        print("Verified third-group probes")
