"""Diagnose delayed writes by assignment and bound answer-aware trajectory switching."""
import argparse
from fractions import Fraction
import json
from itertools import combinations
from math import isfinite,prod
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
from judge import extended,home,consolidation
from merging.matching import load_cell,posterior_check
from merging.veto import ceiling,fees
from pooling.tables import _PRICES,_UNIT
from renewal.report import write
from specialize.score import CHARGE

ROOT = Path("local/consolidation/bound")
DEST = Path("consolidation/results")
ARCHIVE = DEST/"bound.npz"
RECEIPT = DEST/"bound.json"
FILES = ("consolidation/SCREEN.md","consolidation/bound.py","consolidation/bound_report.py",
         "tests/test_consolidation_bound.py","consolidation/screen.py","consolidation/verify.py",
         "consolidation/results/summary.json","consolidation/results/paths.npz","judge/consolidation.py",
         "merging/matching.py","merging/veto.py","carry/prior.py","interleave/mix.py",
         "pooling/tables.py","judge/home.py","judge/extended.py")
NAMES = ("Best mask and width","Group choices, best width",
         "Group choices, uniform mixture","Arbitrary starting weights, ceiling")
WIDTHS = range(2,34)
N = 1600


CATEGORIES = ("Stay","Return","Fresh","Initial","Partial")
CONTROLS = ("Immediate","Delay","Positive","Never","Local")


def classify(y,s):
    """Reassign from change histories independently of the candidate bank."""
    bits = np.asarray(y).tolist()
    log = {0:[]}
    recent = {0:0}
    assigned,cells = [],[]
    for g in range(1,len(bits)//s):
        change = [bits[j]^bits[j-s] for j in range(g*s,(g+1)*s)]
        ids = sorted(log,key=recent.get,reverse=True)
        weights = []
        for rank,key in enumerate(ids):
            rows = log[key]
            probability = 4. if rank==0 else 2.
            counts = [sum(c) for c in zip(*rows,strict=True)] if rows else [0]*s
            for count,event in zip(counts,change,strict=True):
                rate = (count+.5)/(len(rows)+1)
                probability *= rate if event else 1.-rate
            weights.append(probability)
        weights.append(.5**s)
        best = weights.index(max(weights))
        if best==len(ids):
            chosen = g
            if len(ids)==3:
                del log[ids[-1]],recent[ids[-1]]
            log[chosen] = []
            assigned.append(3)
        else:
            chosen = ids[best]
            assigned.append(best)
        rows = log[chosen]
        n = len(rows)
        if n:
            # Count matches to the new group directly, then remove the latest vector.
            matches = [column.count(event) for event,column in zip(change,zip(*rows,strict=True),strict=True)]
            old = [k-int(v==target) for k,v,target in zip(matches,rows[-1],change,strict=True)]
            better = prod(2*k+1 for k in matches)*n**s > prod(2*k+1 for k in old)*(n+1)**s
            cells.append(4*better+2*(best!=0)+(n>=4))
        else:
            cells.append(8)
        recent[chosen] = g
        rows.append(change)
    return np.array(assigned,dtype=np.int8),np.array(cells,dtype=np.int8)


def classes(n,s,assignments):
    """Return one label per observed bit, keeping the two boundaries distinct."""
    check(1<=s<=n and len(assignments)==n//s-1 and np.all((assignments>=0)&(assignments<=3)),
          "Invalid group inventory")
    z = np.full(n,4,dtype=np.int8)
    z[:s] = 3
    z[s:n//s*s] = np.repeat(np.array([0,1,1,2],dtype=np.int8)[assignments],s)
    return z


def choices(y,codes,s):
    """An entire group's prices come from one intact trajectory."""
    check(1<=len(y)<=N and codes.shape==(len(y),256) and codes.dtype.kind in "iu"
          and np.all((0<codes)&(codes<65536)) and s in WIDTHS,"Invalid trajectory bank")
    assigned = np.where(y[:,None],codes,65536-codes)
    # Even 1,600 observations at 16 bits each fit into uint64 in tariff units.
    groups = np.add.reduceat(_PRICES[assigned],np.arange(0,len(y),s),axis=0)
    winners = groups.argmin(axis=1)
    path = codes[np.arange(len(y)),winners[np.arange(len(y))//s]]
    cost = groups.min(axis=1).sum()
    check(cost==fees(y,path[:,None])[0],"Group replay drift")
    return winners,path,cost,groups.sum(axis=0),assigned.min(axis=1)


def expected(a,w):
    return dict(masks=a["masks"][:,w,1],now=a["costs"][0,w,1,91],now_tag=a["hashes"][0,w,1,91],
                **{k:a[k][w,1] for k in ("grid","tags","trace","stats","credits")})


def reconstruct(y,bank,now,reference):
    """Check every width mixture and its archived prefix costs and digest."""
    table = np.empty((len(y),256),dtype=np.int32)
    for m in range(256):
        q = np.ascontiguousarray(bank[:,:,m])
        table[:,m] = mix.mixture(y,q)
        if m in (0,240,255):
            posterior_check(y,q,table[:,m])
    immediate = mix.mixture(y,now)
    posterior_check(y,now,immediate)
    tags = np.array([sha(p,"<u2") for p in table.T],dtype="S64")
    for k,v in dict(grid=fees(y,table),tags=tags,trace=home.price(y,table),
                    now_tag=sha(immediate,"<u2").encode(),now=home.price(y,immediate[:,None])[0]).items():
        check(np.array_equal(reference[k],v),f"Changed query {k}")


def replay(data,reference):
    y = np.unpackbits(np.frombuffer(data,dtype=np.uint8)).astype(np.int64)
    check(len(y)==N,"Wrong query size")
    bank = np.empty((N,32,256),dtype=np.int32)
    now = np.empty((N,32),dtype=np.int32)
    selected = np.empty_like(now)
    minima = np.empty_like(now)
    totals = np.empty((32,2),dtype=np.uint64)
    choices_used = np.empty((32,256),dtype=np.uint16)
    counts = np.empty((32,5),dtype=np.int64)
    prices = np.empty((32,5,21),dtype=np.uint64)
    masks = np.empty(32,dtype=np.uint8)
    fitted = reference["masks"]
    check(np.all(fitted[:,2]==fitted[0,2]),"Local mask drift")
    compared = [255,240,0,int(fitted[0,2]),*fitted[:,0].tolist()]
    for i,s in enumerate(WIDTHS):
        row = consolidation.width(y,s)
        assigned,cells = classify(y,s)
        check(np.array_equal(assigned,row["winners"]) and np.array_equal(cells,row["cells"])
              and np.array_equal(row["stats"],reference["stats"][i])
              and np.array_equal(np.bincount(cells,minlength=9),reference["credits"][i]),
              "Changed assignment or credit")
        z = classes(N,s,assigned)
        codes = row["codes"]
        bank[:,i] = codes
        now[:,i] = row["immediate"]
        check(np.all(codes[:s]==32768) and np.all(now[:s,i]==32768),"Changed first group")
        winners,selected[:,i],totals[i,1],fixed,minima[:,i] = choices(y,codes,s)
        choices_used[i] = np.bincount(winners,minlength=256)
        masks[i] = fixed.argmin()
        totals[i,0] = fixed.min()
        q = np.column_stack((now[:,i],codes[:,compared]))
        counts[i] = np.bincount(z,minlength=5)
        for j in range(5):
            prices[i,j] = fees(y[z==j],q[z==j])
        check(np.array_equal(prices[i,:,1:].sum(axis=0),fixed[compared]),"Lost class prices")
    reconstruct(y,bank,now,reference)
    mixed = mix.mixture(y,selected)
    posterior_check(y,selected,mixed)
    emitted = np.column_stack((selected[:,totals[:,1].argmin()],mixed))
    return dict(totals=totals,masks=masks,counts=counts,prices=prices,frequencies=choices_used,
                costs=fees(y,emitted),rounding=np.int64(ceiling(minima)),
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


def validate(x,a):
    layout = dict(totals=((32,2),"<u8"),masks=((32,),"u1"),counts=((32,5),"<i8"),
                  prices=((32,5,21),"<u8"),frequencies=((32,256),"<u2"),
                  rounding=((),"<i8"),hashes=((2,),"S64"),costs=((2,),"<u8"))
    check(set(x)==set(layout),"Changed bound archive")
    for k,(shape,dtype) in layout.items():
        check(x[k].shape==(9,*shape) and x[k].dtype==np.dtype(dtype),f"Changed array {k}")
    t,c,p,f,m = (x[k] for k in ("totals","counts","prices","frequencies","masks"))
    s = np.arange(2,34)
    stats = a["stats"][:,1]
    check(np.all(c>=0) and np.all(c.sum(axis=2)==N)
          and np.all(c[:,:,0]==stats[:,:,1]*s)
          and np.all(c[:,:,1]==(stats[:,:,2]+stats[:,:,3])*s)
          and np.all(c[:,:,2]==stats[:,:,4]*s)
          and np.all(c[:,:,3]==s) and np.all(c[:,:,4]==N%s),"Changed assignment counts")
    check(np.all(p[:,:,3,:]==s[:,None]*_UNIT)
          and np.all(p<=c[:,:,:,None].astype(np.uint64)*16*_UNIT)
          and np.all((p>0)==(c[:,:,:,None]>0)),"Wrong assignment price")
    raw = p.sum(axis=2)
    check(np.all(t[:,:,1]>=s*_UNIT) and np.all(t<=N*16*_UNIT)
          and np.all(t[:,:,0]<=raw[:,:,1:].min(axis=2)) and np.all(t[:,:,1]<=t[:,:,0])
          and np.array_equal(t[:,:,0]==raw[:,:,3],m==0),"Invalid price relaxation")
    check(np.all(f[:,:,0]>=2) and np.all(f.sum(axis=2)==(N+s-1)//s)
          and np.array_equal(t[:,:,1]<raw[:,:,3],f[:,:,1:].sum(axis=2)>0),
          "Bad group inventory")
    check(all(len(bytes.fromhex(h.decode()))==32 for h in x["hashes"].flat),"Bad witness hash")
    for w in range(9):
        k = int(x["rounding"][w])
        fixed,mixed = map(int,x["costs"][w])
        check(1<=k<=N and fixed==t[w,:,1].min() and mixed+k*_UNIT>=fixed
              and 0<mixed<=fixed+(6+k)*_UNIT,"Inconsistent mixture")
        seen = {}
        rules = a["masks"][:,w,1]
        for i,mask in enumerate([255,240,0,rules[0,2],*rules[:,0]],1):
            check(np.array_equal(seen.setdefault(mask,p[w,:,:,i]),p[w,:,:,i]),
                  "Repeated mask price drift")
            check(np.all((m[w]!=mask)|(raw[w,:,i]==t[w,:,0])),"Best mask mismatch")


def locations(x):
    """Sum raw prices before normalization. Avoid overflow across widths and homes."""
    totals = x["prices"].astype(object).sum(axis=1)
    ticks = x["counts"].sum(axis=1)
    saved = 16*totals[:,:,:5]-totals[:,:,5:].sum(axis=2)[:,:,None]

    def rates(rows):
        den = ticks[rows].sum(axis=0).tolist()
        num = saved[rows].sum(axis=0)
        return [(n,[Fraction(int(v),16*n*_UNIT) if n else None for v in values])
                for n,values in zip(den,num,strict=True)]
    homes = [rates([w]) for w in range(9)]
    full = rates(list(range(9)))
    drops = [rates([w for w in range(9) if w not in pair]) for pair in combinations(range(9),2)]
    robust = all(full[1][1][i] is not None and full[1][1][i]>=Fraction(1,100)
                 and all(d[1][1][i] is not None and d[1][1][i]>0 for d in drops) for i in (0,1,4))
    return full,homes,drops,robust


def ratios(a,x):
    """Always retain the original per-visit fallback and charged denominator."""
    visits = []
    for w in range(9):
        restricted = Fraction(int(x["totals"][w,:,0].min()),_UNIT)
        fixed,mixed = [Fraction(int(v),_UNIT) for v in x["costs"][w]]
        options = (restricted,fixed,mixed,fixed-int(x["rounding"][w])-MARGIN)
        def visit(row):
            ref = Fraction(float(row[:107].min()))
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
    from consolidation import screen,verify
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        start,used = time.monotonic(),cpu()
        check(not RECEIPT.exists(),"Completed trajectory bound")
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
        from consolidation.bound_report import render
        write(DEST/"BOUND.md",render(*audit(args.private)))
        print("Verified group switching bound")
