"""How much can finer age partitions buy, even with a different fit per query?"""
import argparse
from fractions import Fraction
import json
import multiprocessing
import os
from pathlib import Path
import signal
import time

import numpy as np

from carry.prior import MARGIN,judge_check
from compare import cpu,digest,lock
from duration import intervals,screen,verify
from hiring.controls import check
from hiring.run import interrupt,worker_start
from innovation.screen import arrays_digest,sha
from interleave import mix
from judge import duration,extended,home
from merging.matching import load_cell,posterior_check
from merging.veto import ceiling,fees
from pooling.tables import _UNIT
from renewal.report import write
from specialize.score import CHARGE

ROOT = screen.ROOT/"partition"
DEST = screen.DEST
ARCHIVE = DEST/"partition.npz"
RECEIPT = DEST/"partition.json"
FILES = ("duration/PARTITION.md","duration/partition.py","duration/intervals.py",
         "tests/test_duration_intervals.py","tests/test_duration_partition.py",
         "duration/verify.py","duration/results/summary.json","duration/results/paths.npz",
         "merging/matching.py","merging/veto.py","carry/prior.py")
NAMES = ("Nine groups, fixed width","Common, fixed width","Common, uniform mixture",
         "Common, arbitrary prior ceiling","Separate, fixed width","Separate, uniform mixture",
         "Separate, arbitrary prior ceiling")


def replay(data,expected):
    y = np.unpackbits(np.frombuffer(data,dtype=np.uint8)).astype(np.int64)
    bank = duration.bank(y)
    verify_grid(y,bank,expected)
    rows = [intervals.solve(y,s) for s in duration.WIDTHS]
    restricted = np.stack([r["restricted"] for r in rows])
    for k in range(256):
        q = duration.member(bank,k)
        check(np.array_equal(fees(y,q),restricted[:,k]),"Restricted width replay drift")
    minima = np.column_stack([r["minimum"] for r in rows])
    totals = [restricted.min(axis=1)]
    emitted = []
    for name in ("common","separate"):
        q = np.column_stack([r[name+"_path"] for r in rows])
        cost = np.array([r[name] for r in rows])
        check(np.array_equal(cost,fees(y,q)) and
              np.all(np.where(y[:,None],q,65536-q)>=minima),"Bad witness price")
        mixed = mix.mixture(y,q)
        posterior_check(y,q,mixed)
        totals.append(cost)
        emitted.extend((q[:,cost.argmin()],mixed))
    return dict(totals=np.column_stack(totals),restricted=restricted,
                common=np.array([r["common_mask"] for r in rows],dtype=np.uint64),
                separate=np.concatenate([r["separate_masks"] for r in rows]),
                rounding=np.int64(ceiling(minima)),terms=np.int64(sum(r["terms"] for r in rows)),
                hashes=np.array([sha(p,"<u2") for p in emitted],dtype="S64"),
                costs=fees(y,np.column_stack(emitted)))


def verify_grid(y,bank,expected):
    q = bank["table"]
    tags = np.array([sha(p,"<u2") for p in q.T],dtype="S64")
    for k,v in dict(grid=fees(y,q),tags=tags,trace=home.price(y,q),
                    stats=bank["stats"],tails=bank["tails"]).items():
        check(np.array_equal(expected[k],v),f"Query replay drift in {k}")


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


def validate(x):
    layout = dict(totals=((32,3),"<u8"),restricted=((32,256),"<u8"),common=((32,),"<u8"),
                  separate=((560,),"<u8"),rounding=((),"<i8"),terms=((),"<i8"),
                  hashes=((4,),"S64"),costs=((4,),"<u8"))
    check(set(x)==set(layout),"Changed partition archive")
    for k,(shape,dtype) in layout.items():
        check(x[k].shape==(9,*shape) and x[k].dtype==np.dtype(dtype),f"Bad partition array {k}")
    t = x["totals"]
    check(np.array_equal(x["restricted"].min(axis=2),t[:,:,0]) and
          np.all(t[:,:,:2]>=t[:,:,1:]) and np.all(t[:,:,2]>=np.arange(2,34)*_UNIT),
          "Invalid relaxation")
    for w in range(9):
        k = int(x["rounding"][w])
        check(1<=k<=1600 and 65*50640<=x["terms"][w]<=1089*50640,"Impossible interval count")
        for j in range(2):
            fixed,mixed = map(int,x["costs"][w,2*j:2*j+2])
            check(fixed==t[w,:,j+1].min() and mixed+k*_UNIT>=fixed and
                  mixed<=fixed+(6+k)*_UNIT,"Inconsistent mixture")


def ratios(a,x):
    """Compute fallback savings as fractions of the original per-visit charge."""
    visits = []
    for w in range(9):
        coarse = Fraction(int(x["totals"][w,:,0].min()),int(_UNIT))
        options = [coarse]
        for i in (0,2):
            fixed,mixed = [Fraction(int(v),int(_UNIT)) for v in x["costs"][w,i:i+2]]
            options.extend((fixed,mixed,fixed-int(x["rounding"][w])-MARGIN))
        def visit(row):
            ref = Fraction(float(row[:84].min()))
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
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        start,used = time.monotonic(),cpu()
        check(not RECEIPT.exists(),"Completed partition replay")
        ROOT.mkdir(exist_ok=True)
        pinned = files()
        version = home.version(pinned)
        verify.verify(True)
        with np.load(DEST/"paths.npz",allow_pickle=False) as f:
            a = {k:f[k] for k in ("grid","tags","trace","stats","tails")}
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
        validate(x)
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
    verify.verify(private)
    with np.load(DEST/"paths.npz",allow_pickle=False) as f:
        a = dict(costs=f["costs"])
    d = json.loads(RECEIPT.read_text())
    check(d["files"]==files() and digest(ARCHIVE)==d["sha256"] and
          ARCHIVE.stat().st_size==d["bytes"] and len(d["work"])==9,"Changed evidence")
    with np.load(ARCHIVE,allow_pickle=False) as f:
        x = dict(f)
    validate(x)
    for w,receipt in enumerate(d["work"]):
        key = [home.version(d["files"]),w]
        check(receipt["key"]==key and receipt["sha256"]==arrays_digest(r[w] for r in x.values()),
              "Receipt mismatch")
        if private:
            _,r = load_cell(ROOT/f"{w:02}.npz",key)
            check(r==receipt,"Private receipt drift")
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
        from duration.partition_report import render
        write(DEST/"PARTITION.md",render(*audit(args.private)))
        print("Verified age partition report")
