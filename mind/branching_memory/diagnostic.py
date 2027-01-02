"""Replay alternative histories and price an isolated assignment intervention."""
import argparse
from fractions import Fraction
import json
from itertools import combinations
from math import isfinite
import multiprocessing
import os
from pathlib import Path
import signal
import time

import numpy as np

from branching_memory import shadow,envelope
from carry.prior import MARGIN,judge_check
from compare import cpu,digest,lock
from hiring.controls import check
from hiring.run import interrupt,worker_start
from innovation.screen import arrays_digest,sha
from interleave import mix
from judge import extended,home
from merging.matching import load_cell,posterior_check
from merging.veto import ceiling,fees
from pooling.tables import _PRICES,_UNIT
from renewal.report import write
from specialize.score import CHARGE

ROOT = Path("local/branching_memory/diagnostic")
DEST = Path("branching_memory/results")
ARCHIVE = DEST/"diagnostic.npz"
RECEIPT = DEST/"diagnostic.json"
FILES = ("branching_memory/ENVELOPE.md","branching_memory/envelope.py",
         "branching_memory/SCREEN.md","branching_memory/diagnostic.py",
         "branching_memory/diagnostic_report.py","branching_memory/shadow.py",
         "tests/test_branching_memory_diagnostic.py","tests/test_branching_memory_shadow.py",
         "branching_memory/screen.py","branching_memory/verify.py",
         "branching_memory/results/summary.json","branching_memory/results/paths.npz",
         "merging/matching.py","merging/veto.py","carry/prior.py","interleave/mix.py",
         "pooling/tables.py","judge/home.py","judge/extended.py")
WIDTHS = range(2,34)
N = 1600


def isolate(y,s,row):
    """A decision after group j applies to group j+1 regardless of its winner."""
    cells = row["cells"][:,0]
    check(cells.shape==(len(y)//s-1,) and cells[0]==4
          and np.all((0<=cells)&(cells<=4)),"Wrong decision sequence")
    where = np.full(len(y),4,dtype=np.int8)
    where[2*s:len(y)//s*s] = np.repeat(cells[:-1],s)
    q = np.column_stack((row["codes"][:,0],row["probe"]))
    check(q.shape==(len(y),3) and np.all((0<q)&(q<65536)),"Invalid probe")
    changed = q[:,1:]!=q[:,:1]
    check(not changed[where==4].any(),"Probe changed an ineligible tick")
    prices = np.stack([fees(y[where==j],q[where==j]) for j in range(4)])
    check(np.array_equal(prices.sum(axis=0),fees(y[where<4],q[where<4])),"Missed probe")
    deltas = np.stack([changed[where==j].sum(axis=0) for j in range(4)])
    return np.bincount(cells[:-1],minlength=5)[:4],prices,deltas,cells[-1]


def choices(y,codes,s):
    """Select one whole saved history per group. The decision never affects later counts."""
    check(1<=len(y)<=N and codes.shape==(len(y),16) and codes.dtype.kind in "iu"
          and np.all((0<codes)&(codes<65536)) and s in WIDTHS,"Invalid paths")
    assigned = np.where(y[:,None],codes,65536-codes)
    groups = np.add.reduceat(_PRICES[assigned],np.arange(0,len(y),s),axis=0)
    winners = groups.argmin(axis=1)
    path = codes[np.arange(len(y)),winners[np.arange(len(y))//s]]
    cost = groups.min(axis=1).sum()
    check(cost==fees(y,path[:,None])[0],"Group replay drift")
    return winners,path,cost,groups.sum(axis=0),assigned.min(axis=1)


def expected(a,w):
    return dict(private_tag=a["hashes"][0,w,1,117],private_price=a["costs"][0,w,1,117],
                **{k:a[k][w,1] for k in ("grid","trace","tags","stats","cells")})


def replay(data,reference):
    y = np.unpackbits(np.frombuffer(data,dtype=np.uint8)).astype(np.int64)
    check(len(y)==N,"Wrong query length")
    bank = np.empty((N,32,16),dtype=np.int32)
    selected = np.empty((N,32),dtype=np.int32)
    minima = np.empty_like(selected)
    totals = np.empty((32,2),dtype=np.uint64)
    frequencies = np.empty((32,16),dtype=np.uint16)
    fixed = np.empty((32,16),dtype=np.uint64)
    probes = []
    for i,s in enumerate(WIDTHS):
        row = shadow.replay(y,s)
        hist = np.stack([np.bincount(r,minlength=5) for r in row["cells"].T])
        check(np.array_equal(hist,reference["cells"][i])
              and np.array_equal(row["stats"],reference["stats"][i]),"History drift")
        probes.append(isolate(y,s,row))
        bank[:,i] = row["codes"]
        winners,selected[:,i],totals[i,1],fixed[i],minima[:,i] = choices(y,row["codes"],s)
        totals[i,0] = fixed[i].min()
        frequencies[i] = np.bincount(winners,minlength=16)
    table = np.empty((N,16),dtype=np.int32)
    for m in range(16):
        raw = np.ascontiguousarray(bank[:,:,m])
        table[:,m] = mix.mixture(y,raw)
        posterior_check(y,raw,table[:,m])
    tags = np.array([sha(p,"<u2") for p in table.T],dtype="S64")
    for k,v in dict(grid=fees(y,table),tags=tags,trace=home.price(y,table)).items():
        check(np.array_equal(reference[k],v),f"Replayed {k} drift")
    mixed = mix.mixture(y,selected)
    posterior_check(y,selected,mixed)
    emitted = np.column_stack((selected[:,totals[:,1].argmin()],mixed))
    out = dict(zip(("counts","prices","changed","last"),
                   (np.stack(v) for v in zip(*probes,strict=True)),strict=True))
    return dict(**out,envelope=envelope.certify(y,table,reference),totals=totals,fixed=fixed,frequencies=frequencies,
                costs=fees(y,emitted),rounding=np.int64(ceiling(minima)),
                hashes=np.array([sha(p,"<u2") for p in emitted.T],dtype="S64"))


def validate(x,a):
    layout = dict(envelope=((2,),"<i8"),totals=((32,2),"<u8"),fixed=((32,16),"<u8"),counts=((32,4),"<i8"),
                  prices=((32,4,3),"<u8"),frequencies=((32,16),"<u2"),
                  changed=((32,4,2),"<i8"),last=((32,),"i1"),rounding=((),"<i8"),
                  hashes=((2,),"S64"),costs=((2,),"<u8"))
    check(set(x)==set(layout),"Wrong diagnostic inventory")
    for k,(shape,dtype) in layout.items():
        check(x[k].shape==(9,*shape) and x[k].dtype==np.dtype(dtype),f"Changed array {k}")
    envelope.verify(a,x)
    t,c,p,f,z = (x[k] for k in ("totals","counts","prices","frequencies","fixed"))
    last,h = x["last"],x["changed"]
    s = np.arange(2,34)
    cells = a["cells"][:,1,:,0]
    excluded = last[:,:,None]==np.arange(5)
    check(np.all((last>=0)&(last<=4)) and np.all(cells>=excluded)
          and np.array_equal(c,(cells-excluded)[:,:,:4]),"Invalid probe inventory")
    ticks = c*s[None,:,None]
    check(np.all((0<=h)&(h<=ticks[:,:,:,None])) and np.all((p>0)==(ticks[:,:,:,None]>0))
          and np.all(p<=ticks[:,:,:,None].astype(np.uint64)*16*_UNIT)
          and np.all((h>0)|(p[:,:,:,1:]==p[:,:,:,:1]))
          and np.all(p[:,:,:,0].sum(axis=2)<=z[:,:,0]),"Invalid probe price")
    check(np.all(t[:,:,1]>=s*_UNIT) and np.all(z<=N*16*_UNIT)
          and np.array_equal(t[:,:,0],z.min(axis=2)) and np.all(t[:,:,1]<=t[:,:,0]),
          "Invalid relaxation")
    check(np.all(f[:,:,0]>=2) and np.all(f.sum(axis=2)==(N+s-1)//s)
          and np.array_equal(t[:,:,1]<z[:,:,0],f[:,:,1:].sum(axis=2)>0),
          "Bad group inventory")
    check(all(len(bytes.fromhex(b.decode()))==32 for b in x["hashes"].flat),"Bad witness hash")
    for w in range(9):
        k = int(x["rounding"][w])
        fixed,mixed = map(int,x["costs"][w])
        check(1<=k<=N and fixed==t[w,:,1].min() and mixed+k*_UNIT>=fixed
              and 0<mixed<=fixed+(6+k)*_UNIT,"Inconsistent mixture")


def strata(a,x):
    """Compare fixed and learned actions under a common, greedy assignment prefix."""
    groups = x["counts"].sum(axis=1)
    ticks = (x["counts"]*np.arange(2,34)[None,:,None]).sum(axis=1)
    p = x["prices"].astype(object).sum(axis=1)
    runner = p[:,:,0]-p[:,:,1]
    mix_gain = p[:,:,0]-p[:,:,2]
    def admitted(k):
        masks = a["masks"][:,:,1,k]
        return ((masks[:,:,None]>>np.arange(4))&1).sum(axis=0).astype(object)
    transferred = admitted(0)*mix_gain
    local = admitted(2)*mix_gain
    values = np.stack((16*runner,16*mix_gain,transferred,transferred-16*mix_gain,
                       transferred-local),axis=2)

    def rates(rows):
        savings = values[rows].sum(axis=0)
        units = ticks[rows].sum(axis=0)
        counts = groups[rows].sum(axis=0)
        def cell(n,t,sums):
            return (int(n),int(t),*(Fraction(int(v),16*int(t)*_UNIT) if t else None for v in sums))
        return [cell(*r) for r in zip(counts,units,savings,strict=True)]+[
            cell(counts.sum(),units.sum(),savings.sum(axis=0))]
    rows = list(range(9))
    full = rates(rows)
    homes = [rates([w]) for w in rows]
    def omit(n):
        return [rates([w for w in rows if w not in drop]) for drop in combinations(rows,n)]
    single,pairs = omit(1),omit(2)
    passed = (full[2][3] is not None and full[3][3] is not None and
              full[2][3]>=Fraction(1,1000) and full[2][3]>full[3][3]
              and all(r[2][3] is not None and r[2][3]>0 for r in single))
    return full,homes,single,pairs,passed


def ratios(a,x):
    """Always retain the original per-visit fallback and charged denominator."""
    visits = []
    for w in range(9):
        restricted = Fraction(int(x["totals"][w,:,0].min()),_UNIT)
        fixed,mixed = [Fraction(int(v),_UNIT) for v in x["costs"][w]]
        options = (restricted,fixed,mixed,fixed-int(x["rounding"][w])-MARGIN)
        def visit(row):
            ref = Fraction(float(row[:118].min()))
            return [Fraction(float(row[0]))+Fraction(CHARGE),
                    *[max(0,ref-fee) for fee in options]]
        visits.append([visit(row) for row in a["costs"][:,w,1,:,2]])
    def summarize(group):
        d,*gains = map(sum,zip(*sum(group,[]),strict=True))
        return [100*g/d for g in gains]
    return summarize(visits),[summarize(visits[:i]+visits[i+1:]) for i in range(9)]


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
    from branching_memory import screen,verify
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        start,used = time.monotonic(),cpu()
        check(not RECEIPT.exists(),"Completed diagnostic")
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
    from branching_memory import verify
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
        from branching_memory.diagnostic_report import render
        result = audit(args.private)
        write(DEST/"DIAGNOSTIC.md",render(*result))
        write(DEST/"ENVELOPE.md",envelope.render(*result))
        print("Verified single-decision probes and group switching bound")
