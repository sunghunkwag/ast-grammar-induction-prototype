"""Reprice disjoint collections of the registered pair forecasts on spent queries."""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from math import fsum,log2
import multiprocessing
import os
from pathlib import Path
import signal
import time

import numpy as np
import scipy

from compare import cpu,digest,lock
from hiring.controls import check
from hiring.run import interrupt,worker_start
from innovation.screen import arrays_digest
from interleave.mix import mixture
from judge import extended,home,metastep
from merging.matching import load_cell
from merging.order import schedules
from metastep import direct,screen,verify


ROOT = screen.ROOT/"blend"
ARCHIVE = screen.DEST/"blend.npz"
RECEIPT = screen.DEST/"blend.json"
FILES = ("metastep/AVERAGING.md","metastep/SCREEN.md","metastep/blend.py",
         "metastep/direct.py","metastep/screen.py","metastep/verify.py",
         "metastep/results/paths.npz","metastep/results/summary.json",
         "judge/metastep.py","judge/featurefit.py","judge/novelty.py","featurefit/direct.py",
         "judge/home.py","judge/extended.py","judge/cycle.py","judge/referee.py",
         "interleave/mix.py","influence/screen.py","innovation/screen.py","compare.py",
         "merging/matching.py","merging/order.py","tests/test_metastep_blend.py")
PAIRS = tuple(i for i in range(1,256) if i.bit_count()==2)
INDEX = [screen.SUBSETS.index(p) for p in PAIRS]


def collections():
    """Unordered nonempty collections of one to four disjoint pair masks."""
    def extend(start,used,chosen):
        for i in range(start,len(PAIRS)):
            p = PAIRS[i]
            if not p&used:
                item = (*chosen,p)
                yield item
                yield from extend(i+1,used|p,item)
    return tuple(sorted(extend(0,0,()),key=lambda c:(len(c),c)))


CASES = collections()
COLUMNS = tuple(tuple(PAIRS.index(p) for p in case) for case in CASES)


def physical():
    """Count each distinct unordered collection once per engine per home."""
    frequency = Counter(tuple(sorted(map(int,row[:k]))) for row in schedules() for k in range(1,5))
    counts = [sum(len(c)==k for c in CASES) for k in range(1,5)]
    check(counts==[28,210,420,105] and set(frequency)==set(CASES) and
          all(frequency[c]==(90,12,6,24)[len(c)-1] for c in CASES),"Order coverage drift")
    ticks = 9*1600
    return dict(engines=2,homes=9,collections=len(CASES),by_size=counts,
                pair_paths_per_engine=9*len(PAIRS),width_updates_per_engine=ticks*len(PAIRS)*16,
                pair_codes_per_engine=ticks*len(PAIRS),blend_terms_per_engine=ticks*sum(map(len,CASES)),
                blend_codes_per_engine=ticks*len(CASES),prefix_totals_per_engine=9*len(CASES)*3,
                case_sha256=sha256(json.dumps(CASES,separators=(",",":")).encode()).hexdigest())


def combine(q,alternate=False):
    """Each column is already a causal width mixture. Only combine at equal time."""
    check(q.ndim==2 and q.shape[1]==28 and 1<=len(q)<=1600 and q.dtype.kind in "iu"
          and q.min()>=512 and q.max()<=65024,"Invalid component forecasts")
    result = np.empty((len(q),len(CASES)),dtype=np.int32)
    for i,cols in enumerate(COLUMNS):
        n = len(cols)
        if alternate:
            # All four possible sums are exact in binary64. For three
            # summands the nearest non-tie is at least 1/6 from a half.
            result[:,i] = np.floor(q[:,cols].mean(axis=1,dtype=np.float64)+.5)
        else:
            total = q[:,cols].sum(axis=1,dtype=np.int64)
            result[:,i] = (2*total+n)//(2*n)
    return result


def charge(y,q):
    """Reconstruct prefix prices without the judge's table of logarithms."""
    check(y.shape==(1600,) and ((y==0)|(y==1)).all() and q.ndim==2 and
          len(q)==1600 and q.shape[1]>0 and q.dtype.kind in "iu" and
          q.min()>=512 and q.max()<=65024,"Invalid price inputs")
    wire = q.astype(np.int64,copy=False)
    paid = np.where(y[:,None],wire,65536-wire)
    def price(row):
        loss = [16-log2(code) for code in row.tolist()]
        return [fsum(loss[:n]) for n in (200,800,1600)]
    return np.array([price(row) for row in paid.T])


def calculate(y,training,w,policy,tags,prices):
    """Check the historical weights, all mixed codes and the three charges."""
    rows = []
    for p in PAIRS:
        samples = [training[i,j,0] for i in range(9) if i!=w for j in range(8) if (p>>j)&1]
        check(len(samples)==16,"Pair volume drift")
        rows.append(direct.average(np.stack(samples)))
    laws = np.stack(rows)
    prior = np.stack([screen.fit_subset(training,w,p) for p in PAIRS])
    check(np.array_equal(laws,prior) and
          np.array_equal([sha256(row.astype("<i2").tobytes()).hexdigest().encode()
                          for row in laws],policy),"Pair policy drift")
    bank = direct.members(y,laws)
    other = metastep.members(y,prior)
    check(np.array_equal(bank,other),"Independent width forecasts differ")
    a = np.column_stack([mixture(y,np.ascontiguousarray(v)) for v in bank.transpose(1,0,2)])
    b = screen.mixed(y,other)
    check(np.array_equal(a,b) and np.array_equal(screen.tags(a),tags),"Pair trajectory drift")
    first = combine(a)
    second = combine(b,True)
    check(np.array_equal(first,second) and np.array_equal(first[:,:28],a),"Blend drift")
    totals = charge(y,first)
    check(np.array_equal(totals,home.price(y,second)) and
          np.array_equal(totals[:28],prices),"Independent prefix prices differ")
    return totals


def validate(values,a):
    """Public invariants, including the singleton paths and the rounding allowance."""
    check(values.shape==(9,763,3) and values.dtype==np.float64 and
          np.isfinite(values).all(),"Blend inventory")
    delta = np.diff(values,axis=2,prepend=0.)
    lengths = np.array([200,600,800])
    check((delta>0).all() and (delta<=7*lengths).all(),"Blend price range")
    check(np.array_equal(values[:,:28],a["trace"][:,INDEX]),"Different singleton prices")
    # Convexity bounds loss of the exact arithmetic blend by the average
    # component loss. Rounding a paid code down can cost at most this much.
    tolerance = lengths*log2(1+.5/512)+1.e-9
    tags = a["tags"][:,INDEX]
    for i,cols in enumerate(COLUMNS[28:],28):
        mean = delta[:,cols].mean(axis=1)
        check((delta[:,i]<=mean+tolerance).all(),"Blend exceeds Jensen allowance")
        same = (tags[:,cols]==tags[:,cols[:1]]).all(axis=1)
        check(np.array_equal(values[same,i],values[same,cols[0]]),"Identical member prices drift")


def pinned():
    return {p:digest(Path(p)) for p in FILES}


def inputs():
    doc = json.loads((screen.DEST/"summary.json").read_text())
    verify.provenance(doc,False)
    path = screen.DEST/"paths.npz"
    check(doc["evidence"]=={"paths.npz":digest(path)},"Primary evidence changed")
    with np.load(path,allow_pickle=False) as archive:
        a = dict(archive)
    check(a["training"].shape==(9,8,5,8) and a["training"].dtype==np.int16 and
          a["tags"].shape==a["policy"].shape==(9,136) and a["trace"].shape==(9,136,3)
          and screen.SUBSETS==verify.SUBSETS,"Primary pair inventory")
    return a


def jobs(a,files):
    streams,info = extended.verify_inputs(screen.OFFSETS)
    check(len(streams)==9 and json.loads(json.dumps(info))==
          json.loads((screen.DEST/"summary.json").read_text())["continuation"],
          "Changed continuation")
    start = screen.OFFSETS[1]
    return [(w,home.version(files),screen.bits(buf[start:start+200]),a["training"],
             a["policy"][w,INDEX],a["tags"][w,INDEX],a["trace"][w,INDEX])
            for w,buf in enumerate(streams)]


def cell(job):
    w,version,y,training,policy,tags,prices = job
    key = [version,w]
    path = ROOT/f"{w:02}.npz"
    if path.exists():
        return *load_cell(path,key),True
    start,used = time.monotonic(),cpu()
    values = calculate(y,training,w,policy,tags,prices)
    row = dict(key=key,sha256=arrays_digest([values]),elapsed_s=time.monotonic()-start,cpu_s=cpu()-used)
    tmp = path.with_suffix(".tmp")
    with tmp.open("wb") as f:
        np.savez_compressed(f,values=values,receipt=json.dumps(row))
        f.flush()
        os.fsync(f.fileno())
    tmp.replace(path)
    print("Reproduced 763 blends for home",w,flush=True)
    return *load_cell(path,key),False


def run():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        start,used = time.monotonic(),cpu()
        check(not RECEIPT.exists(),"Completed blend study")
        ROOT.mkdir(exist_ok=True)
        files = pinned()
        counts = physical()
        a = inputs()
        work = jobs(a,files)
        with multiprocessing.get_context("fork").Pool(3,initializer=worker_start) as pool:
            records = pool.map(cell,work,chunksize=1)
            pool.close()
            pool.join()
        values = np.stack([x["values"] for x,_,_ in records])
        validate(values,a)
        check(pinned()==files,"Changed inputs")
        tmp = ARCHIVE.with_suffix(".tmp")
        with tmp.open("wb") as f:
            np.savez_compressed(f,values=values)
            f.flush()
            os.fsync(f.fileno())
        tmp.replace(ARCHIVE)
        doc = dict(files=files,sha256=digest(ARCHIVE),numpy=np.__version__,scipy=scipy.__version__,
                   physical=counts,work=[r for _,r,_ in records],
                   reused=[w for w,(_,_,old) in enumerate(records) if old],
                   elapsed_s=time.monotonic()-start,
                   cpu_s=cpu()-used+sum(r["cpu_s"] for _,r,old in records if old))
        tmp = RECEIPT.with_suffix(".tmp")
        tmp.write_text(json.dumps(doc,indent=2,allow_nan=False)+"\n")
        tmp.replace(RECEIPT)


def audit():
    d = json.loads(RECEIPT.read_text())
    check(d["files"]==pinned() and d["sha256"]==digest(ARCHIVE) and d["physical"]==physical()
          and len(d["work"])==9 and d["reused"]==sorted(set(d["reused"])&set(range(9))),
          "Blend receipt drift")
    with np.load(ARCHIVE,allow_pickle=False) as archive:
        check(archive.files==["values"],"Unexpected blend inventory")
        values = archive["values"]
    a = inputs()
    validate(values,a)
    signature = home.version(d["files"])
    for w,r in enumerate(d["work"]):
        check(r["key"]==[signature,w] and r["sha256"]==arrays_digest([values[w]]),
              "Blend cell receipt drift")
    check(all(0<row[k]<float("inf") for row in [d,*d["work"]] for k in ("cpu_s","elapsed_s")),
          "Invalid timing")
    return d,a,values


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--run",action="store_true")
    if cli.parse_args().run:
        run()
    else:
        receipt,_,values = audit()
        print("Verified blend totals",values.shape,receipt["physical"]["prefix_totals_per_engine"])
