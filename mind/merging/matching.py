"""Upper and attainable bounds for disjoint pairings of arbitrary private contexts."""
import argparse
from fractions import Fraction
import json
import multiprocessing
import os
import signal
import time
from pathlib import Path

import numpy as np
import scipy

from carry.prior import MARGIN,judge_check
from compare import cpu,digest,lock
from hiring.controls import check
from hiring.run import interrupt,worker_start
from innovation.screen import arrays_digest,sha
from interleave import mix
from judge import home,merging
from merging import assignment,screen,veto
from pooling.tables import _PRICES,_UNIT
from renewal.report import write
from specialize.score import CHARGE

ROOT = screen.ROOT/"matching"
DEST = screen.DEST
ARCHIVE = DEST/"matching.npz"
RECEIPT = DEST/"matching.json"
FILES = ("merging/MATCHING.md","merging/matching.py","merging/assignment.py",
         "tests/test_merging_assignment.py","tests/test_merging_matching.py",
         "merging/results/summary.json","merging/results/paths.npz",
         "merging/results/veto.json","merging/results/veto.npz","merging/veto.py","carry/prior.py")
# A directed unit is 2^-20 bit. Each matched edge earns half its two directions.
HALF = 1<<28


def edges(block,y,separate):
    """Vectorize over partners, with the diagonal reserved for staying separate."""
    n,width = len(y),4*block.width
    k = block.contexts
    ticks = np.arange(n)
    check(0<n<=256 and block.history.shape==(n,width,2),"Block size")
    combined = block.history+block.history[ticks,k,None,:]
    codes = merging._code(combined.reshape(-1,2),np.repeat(block.tap,width)).reshape(n,width)
    codes[ticks,k] = separate
    assigned = np.where(y[:,None],codes,65536-codes)
    costs = _PRICES[assigned].astype(np.int64)
    # A pair receives at most 256 nonoverlapping differences, each bounded by 16 bits.
    directional = np.zeros((width,width),dtype=np.int64)
    np.add.at(directional,k,costs[ticks,k,None]-costs)
    return directional+directional.T,codes,assigned.min(axis=1)


def evaluate(block,y,separate):
    gains,codes,minimum = edges(block,y,separate)
    solution = assignment.solve(gains)
    old = [(int(i),int(j)) for i,j in block.pairs if gains[i,j]>0]
    options = [old,solution["greedy"],solution["cycle"]]
    sums = [sum(int(gains[i,j]) for i,j in matching) for matching in options]
    best = max(sums)
    links = options[sums.index(best)]
    mapping = np.arange(4*block.width)
    for i,j in links:
        check(0<=i<j<len(mapping) and mapping[i]==i and mapping[j]==j,"Invalid matching")
        mapping[i],mapping[j] = j,i
    output = codes[np.arange(len(y)),mapping[block.contexts]]
    directed,dual = solution["objective"],solution["dual"]
    check(directed==dual and best<=int(dual)*HALF,"Invalid dual")
    prices = veto.fees(y,np.column_stack((separate,output))).tolist()
    check(prices[0]-prices[1]==best,"Feasible matching mispriced")
    info = [*sums,best,directed,dual,solution["cycles"],solution["odd"],len(links)]
    return output,minimum,info,solution["certificate"]


def posterior_check(y,members,mixed):
    """Exact prefix products for all emitted probabilities of the mixed witness."""
    mass = [1]*members.shape[1]
    total = len(mass)
    for row,p in zip(np.where(y[:,None],members,65536-members).tolist(),
                     np.where(y,mixed,65536-mixed).tolist(),strict=True):
        mass = [x*z for x,z in zip(row,mass,strict=True)]
        after = sum(mass)
        check(abs(after-p*total)<=total,"Posterior tolerance exceeded")
        total = after


def replay(data,expected):
    y = np.unpackbits(np.frombuffer(data,dtype=np.uint8)).astype(np.int64)
    row = merging.bank(y)
    check(np.array_equal(row["work"],expected["work"]) and
          np.array_equal(row["stats"],expected["stats"]) and
          np.array_equal(row["gains"],expected["gains"]),"Bank drift")
    base = row["codes"][:,:,3]
    q = base.copy()
    minima = np.where(y[:,None],base,65536-base)
    blocks = np.empty((32,6,9),dtype=np.int64)
    certificates = np.empty((32,6),dtype="S64")
    for block in row["_blocks"]:
        j,b = block.width-2,block.start//256-1
        ticks = slice(block.start,block.start+256)
        output,low,info,cert = evaluate(block,y[ticks],base[ticks,j])
        q[ticks,j] = output
        minima[ticks,j] = low
        blocks[j,b] = info
        certificates[j,b] = cert
    separate = veto.fees(y,base)
    actual = veto.fees(y,q)
    lower = []
    for j,(ref,fee) in enumerate(zip(separate.tolist(),actual.tolist(),strict=True)):
        earlier = ref-sum(map(int,blocks[j,:,0]))
        check([ref,earlier]==expected["totals"][j].tolist(),"Prior witness drift")
        check(ref-sum(map(int,blocks[j,:,3]))==fee,"Whole price drift")
        lower.append(ref-HALF*sum(map(int,blocks[j,:,5])))
    full = np.column_stack((separate,actual,np.array(lower,dtype=np.uint64)))
    mixed = mix.mixture(y,np.ascontiguousarray(q))
    posterior_check(y,q,mixed)
    emitted = np.column_stack((q[:,actual.argmin()],mixed))
    return dict(totals=full,blocks=blocks,costs=veto.fees(y,emitted),
                hashes=np.array([sha(p,"<u2") for p in emitted.T],dtype="S64"),
                certificates=certificates,rounding=np.int64(veto.ceiling(minima)))


def load_cell(path,key):
    with np.load(path,allow_pickle=False) as f:
        d = json.loads(f["receipt"].item())
        x = {k:f[k] for k in f.files if k!="receipt"}
    check(d["key"]==key and d["sha256"]==arrays_digest(x.values()),"Cell drift")
    return x,d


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


def validate(x,previous):
    shapes = dict(totals=((9,32,3),"<u8"),blocks=((9,32,6,9),"<i8"),
                  hashes=((9,2),"S64"),costs=((9,2),"<u8"),certificates=((9,32,6),"S64"),
                  rounding=((9,),"<i8"))
    check(set(x)==set(shapes),"Matching layout")
    for k,(shape,dtype) in shapes.items():
        check(x[k].dtype==np.dtype(dtype) and x[k].shape==shape,k)
        if dtype=="S64":
            check(all(len(bytes.fromhex(h.decode()))==32 for h in x[k].flat),"Bad certificate")
        else:
            check(np.all(x[k]>=0),"Negative count")
    b = x["blocks"]
    t = x["totals"]
    n = np.arange(2,34)[:,None]*4
    check(np.all(b[:,:,:,3]==b[:,:,:,:3].max(axis=-1)) and
          np.all(b[:,:,:,4]==b[:,:,:,5]) and np.all(b[:,:,:,5]<=2**34) and
          np.all(b[:,:,:,3]<=b[:,:,:,5]*HALF) and
          np.all(b[:,:,:,7]<=b[:,:,:,6]) and np.all(b[:,:,:,6]*3<=n) and
          np.all(2*b[:,:,:,8]<=n),"Invalid block bound")
    check(np.array_equal(t[:,:,0],previous[:,:,0]) and np.all(t[:,:,1]<=previous[:,:,1]) and
          np.all(t[:,:,1]>=t[:,:,2]) and np.all(t[:,:,2]>0),"Price interval")
    for w,j in np.ndindex(9,32):
        base,real,lo = t[w,j].tolist()
        row = b[w,j]
        check(base-sum(map(int,row[:,0]))==int(previous[w,j,1]) and
              base-sum(map(int,row[:,3]))==real and base-HALF*sum(map(int,row[:,5]))==lo,"Invalid totals")
    for w in range(9):
        fixed,mixed = x["costs"][w].tolist()
        rounding = int(x["rounding"][w])
        check(1<=rounding<=1600 and fixed==int(t[w,:,1].min()) and
              mixed+rounding*_UNIT>=fixed,"Invalid witness")


def ratios(a,x):
    visits = []
    for w in range(9):
        fixed,mixed = [Fraction(int(v),int(_UNIT)) for v in x["costs"][w]]
        lower = Fraction(int(x["totals"][w,:,2].min()),int(_UNIT))-int(x["rounding"][w])-MARGIN
        def visit(row):
            ref = Fraction(float(row[:70].min()))
            return [Fraction(float(row[0]))+Fraction(CHARGE),
                    *[max(0,ref-fee) for fee in (fixed,mixed,lower)]]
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
        check(not RECEIPT.exists(),"Completed matching replay")
        ROOT.mkdir(exist_ok=True)
        pinned = files()
        version = home.version(pinned)
        _,a = home.audit(screen,True)
        with np.load(veto.ARCHIVE,allow_pickle=False) as f:
            previous = f["totals"]
        offset = screen.OFFSETS[1]
        jobs = [(w,version,data[offset:offset+200],dict(totals=previous[w],
                 **{k:a[k][w,1] for k in ("work","stats","gains")}))
                for w,data in enumerate(home.streams())]
        with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as pool:
            rows = pool.map(cell,jobs,chunksize=1)
            pool.close()
            pool.join()
        judge_check()
        x = home.stack([r for r,_,_ in rows])
        validate(x,previous)
        check(pinned==files(),"Source drift")
        tmp = ARCHIVE.with_suffix(".tmp")
        with tmp.open("wb") as f:
            np.savez_compressed(f,**x)
        tmp.replace(ARCHIVE)
        d = dict(files=pinned,sha256=digest(ARCHIVE),bytes=ARCHIVE.stat().st_size,scipy=scipy.__version__,
                 work=[info for _,info,_ in rows],reused=[w for w,(_,_,r) in enumerate(rows) if r],
                 elapsed_s=time.monotonic()-start,cpu_s=cpu()-used+sum(i["cpu_s"] for _,i,r in rows if r))
        tmp = RECEIPT.with_suffix(".tmp")
        tmp.write_text(json.dumps(d,indent=2,allow_nan=False)+"\n")
        tmp.replace(RECEIPT)


def audit(private=False):
    _,a = home.audit(screen,private)
    d = json.loads(RECEIPT.read_text())
    check(d["files"]==files() and digest(ARCHIVE)==d["sha256"] and
          ARCHIVE.stat().st_size==d["bytes"] and len(d["work"])==9,"Changed evidence")
    with np.load(ARCHIVE,allow_pickle=False) as f:
        x = dict(f)
    with np.load(veto.ARCHIVE,allow_pickle=False) as f:
        validate(x,f["totals"])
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
        from merging.match_report import render
        write(DEST/"MATCHING.md",render(*audit(args.private)))
        print("Verified pair matching report")
