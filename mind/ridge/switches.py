"""Compute the least hindsight switching flexibility compatible with the target."""
import argparse
from fractions import Fraction
from functools import lru_cache
import json
import multiprocessing
import os
from pathlib import Path
import signal
import time

import numpy as np

from compare import cpu,digest,lock
from hiring.controls import check
from hiring.run import interrupt,worker_start
from innovation.report import HOMES
from innovation.screen import arrays_digest
from judge import extended,home,ridge
from merging.matching import load_cell
from renewal.report import write
from ridge import capacity,diagnostic,direct,screen,switch_dp
from specialize.score import CHARGE
from spectrum.capacity import S,low

ROOT = screen.ROOT/"switches"
DEST = screen.DEST
RECEIPT = DEST/"switches.json"
ARCHIVE = DEST/"switches.npz"
FILES = (*diagnostic.FILES,"ridge/SWITCHES.md","ridge/switches.py","ridge/switch_dp.py",
         "ridge/results/diagnostic.json","ridge/results/diagnostic.npz",
         "tests/test_ridge_switch_dp.py","tests/test_ridge_switches.py")
WIDTHS = range(2,18)
LENGTHS = [1601-w for w in WIDTHS]
SLICES = [slice(sum(LENGTHS[:i]),sum(LENGTHS[:i+1])) for i in range(16)]


def pin():
    return {p:digest(Path(p)) for p in FILES}


def sample(y,independent):
    q = (direct if independent else ridge).normal(y)[0]
    actual = np.where(y[:,None,None],q,65536-q)
    codes,ix = np.unique(actual,return_inverse=True)
    cost = np.array([low(65536,int(v)) for v in codes],dtype=np.int64)[ix.reshape(q.shape)]
    return dict(curves=np.concatenate([switch_dp.width(cost[:,i],w) for i,w in enumerate(WIDTHS)]))


def cell(job):
    w,key,y = job
    path = ROOT/f"{w:02}.npz"
    if path.exists():
        return *load_cell(path,key),True
    t,used = time.monotonic(),cpu()
    data = sample(y,False)
    info = dict(key=key,sha256=arrays_digest(data.values()),cpu_s=cpu()-used,elapsed_s=time.monotonic()-t)
    tmp = path.with_suffix(".tmp")
    with tmp.open("wb") as f:
        np.savez_compressed(f,**data,receipt=json.dumps(info))
        f.flush()
        os.fsync(f.fileno())
    tmp.replace(path)
    print("Computed all exact switch counts for home",w,flush=True)
    return *load_cell(path,key),False


def jobs(files):
    inputs,info = extended.verify_inputs(screen.OFFSETS)
    check(json.loads(json.dumps(info))==json.loads((DEST/"summary.json").read_text())["continuation"],
          "Changed continuation")
    j = screen.OFFSETS[1]
    return [(w,[home.version(files),w],screen.bits(buf[j:j+200])) for w,buf in enumerate(inputs)]


def envelopes(curves,x):
    floors = capacity.floors(x["grid"],x["free"])
    check(curves.shape==(9,sum(LENGTHS)) and curves.dtype==np.int64 and
          (curves>=0).all() and (curves<=1600*7*S).all(),"Invalid exact costs")
    bound = np.full((9,max(LENGTHS)),1600*7*S,dtype=np.int64)
    coded = np.full(9,1600*7*S,dtype=np.int64)
    for i,w in enumerate(WIDTHS):
        exact = curves[:,SLICES[i]]
        cap = np.minimum.accumulate(exact,axis=1)
        check(np.array_equal(cap[:,0],floors[:,i,0]) and
              np.array_equal(cap[:,-1],floors[:,i,2]) and
              np.all(cap[:,2*w]<=floors[:,i,1]),"Endpoint or revision price drift")
        bound[:,:cap.shape[1]] = np.minimum(bound[:,:cap.shape[1]],cap)
        bound[:,cap.shape[1]:] = np.minimum(bound[:,cap.shape[1]:],cap[:,-1:])
        coded = np.minimum(coded,(exact+switch_dp.description(w)).min(axis=1))
    return bound,coded


def prices(a,bound,coded):
    values = a["costs"][:,:,1,:,2]
    base = [list(map(Fraction,col.tolist())) for col in values[:,:,:233].min(axis=2).T]
    paid = [sum(map(Fraction,col.tolist()))+16*Fraction(CHARGE) for col in values[:,:,0].T]
    @lru_cache(None)
    def savings(k):
        costs = coded if k is None else bound[:,k]
        relaxed = [Fraction(int(c),S)*Fraction(219,220)-Fraction(38,1000) for c in costs]
        return [sum(max(0,b-f) for b in row) for f,row in zip(relaxed,base,strict=True)]
    result = []
    end = bound.shape[1]-1
    for drop in (None,*range(9)):
        keep = [i for i in range(9) if i!=drop]
        total = sum(paid[i] for i in keep)
        def rate(k):
            return 100*sum(savings(k)[i] for i in keep)/total
        # The upper endpoint may be a sentinel when even unlimited switching fails.
        lo,hi = -1,end+1
        while hi-lo>1:
            mid = (lo+hi)//2
            if rate(mid)>=2:
                hi = mid
            else:
                lo = mid
        k = None if hi>end else hi
        result.append(dict(k=k,below=None if lo<0 else rate(lo),above=None if k is None else rate(k),
                           coded=rate(None),curve=[rate(j) for j in CAPS]))
    return result


CAPS = (0,1,4,16,34,64,128,256,512,1024,1598)


def evaluate(curves,a,x):
    bound,coded = envelopes(curves,x)
    rows = prices(a,bound,coded)
    _,original = capacity.limits(x,a)
    for row,ref in zip(rows,original,strict=True):
        check(row["curve"][0]==ref[0][1] and row["curve"][-1]==ref[2][1] and
              row["curve"][4]>=ref[1][1],"Different wire allowance")
    return bound,coded,rows


def run():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        t,used = time.monotonic(),cpu()
        check(not RECEIPT.exists(),"Completed switch calculation")
        ROOT.mkdir(exist_ok=True)
        files = pin()
        _,a,x = diagnostic.audit()
        with multiprocessing.get_context("fork").Pool(3,initializer=worker_start) as pool:
            results = pool.map(cell,jobs(files),chunksize=1)
            pool.close()
            pool.join()
        curves = np.stack([r["curves"] for r,_,_ in results])
        evaluate(curves,a,x)
        check(pin()==files,"Changed files")
        tmp = ARCHIVE.with_suffix(".tmp")
        with tmp.open("wb") as f:
            np.savez_compressed(f,curves=curves)
        tmp.replace(ARCHIVE)
        d = dict(files=files,sha256=digest(ARCHIVE),numpy=np.__version__,
                 work=[info for _,info,_ in results],reused=[i for i,(_,_,r) in enumerate(results) if r],
                 cpu_s=cpu()-used+sum(info["cpu_s"] for _,info,r in results if r),
                 elapsed_s=time.monotonic()-t)
        tmp = RECEIPT.with_suffix(".tmp")
        tmp.write_text(json.dumps(d,indent=2,allow_nan=False)+"\n")
        tmp.replace(RECEIPT)


def audit(private=False):
    d = json.loads(RECEIPT.read_text())
    check(d["files"]==pin() and d["sha256"]==digest(ARCHIVE) and len(d["work"])==9 and
          d["reused"]==sorted(set(d["reused"])&set(range(9))) and
          all(0<row[k]<float("inf") for row in [d,*d["work"]] for k in ("cpu_s","elapsed_s")),
          "Switch receipt drift")
    _,a,x = diagnostic.audit()
    with np.load(ARCHIVE,allow_pickle=False) as archive:
        check(archive.files==["curves"],"Unexpected data")
        curves = archive["curves"]
    result = evaluate(curves,a,x)
    if private:
        work = jobs(d["files"])
        with multiprocessing.get_context("fork").Pool(3,initializer=worker_start) as pool:
            fresh = pool.starmap(sample,[(y,True) for _,_,y in work],chunksize=1)
            pool.close()
            pool.join()
    for w,receipt in enumerate(d["work"]):
        key = [home.version(d["files"]),w]
        check(receipt["key"]==key and receipt["sha256"]==arrays_digest([curves[w]]),"Cell audit drift")
        if private:
            _,info = load_cell(ROOT/f"{w:02}.npz",key)
            check(receipt==info and np.array_equal(curves[w],fresh[w]["curves"]),
                  "Exact price reproduction drift")
    return d,result


def render(d,result):
    bound,coded,rows = result
    k = rows[0]["k"]
    claim = ("Even unrestricted changes cannot reach 2% on these queries." if k is None else
             f"At least one query would need **{k} or more changes** within a width for 2% "
             "to remain possible under this bound.")
    def pct(v):
        return "—" if v is None else f"{float(v):.8f}%"
    out = ["# How many switches could the comparison require?","",
           claim+" This grants every answer in advance, the best width and free fallback. "
           "It establishes a necessary condition for selecting among these histories. It provides "
           "no evidence that a causal predictor knows when or how to switch.","",
           "Switching means choosing a different regression setting from the last visit to the "
           "same position. The initial choice at each position is free. The cap applies to the "
           "total changes across positions within each width and query. Each regression keeps "
           "updating, even while unselected. The [protocol](../SWITCHES.md) uses the same spent "
           "queries, 233 Base paths and 16 paired seeds. The [wire relaxation](CAPACITY.md) is "
           "conditional on one code unit of final rounding error.","",
           "## First cap whose ceiling reaches 2%","",
           "The preceding column of savings refers to one fewer switch, or to unrestricted "
           "selection if the threshold remains unreachable. Coded includes the ideal length of "
           "describing a retrospective prescription, with the cap removed.","",
           "| Omit | Cap | Preceding | At cap | Coded |",
           "| --- | ---: | ---: | ---: | ---: |"]
    for name,row in zip(("None",*HOMES),rows,strict=True):
        n = row["k"]
        out.append(f"| {name} | {n if n is not None else 'Unreachable'} | {pct(row['below'])} | "
                   f"{pct(row['above'])} | {pct(row['coded'])} |")
    out += ["","## Charged savings ceilings by switch cap","",
            "Allowing 34 switches covers two complete revisions even at width 17. "
            "A cap of 1,598 allows every possible change at every width.","",
            "| Omit | "+" | ".join(map(str,CAPS))+" |","| --- |"+" ---: |"*len(CAPS)]
    for name,row in zip(("None",*HOMES),rows,strict=True):
        out.append(f"| {name} | "+" | ".join(map(pct,row["curve"]))+" |")
    out += ["","## Minimum price in bits by home","",
            "These lower bounds precede the rounding allowance, charge and Base fallback. "
            "Each column is free to use a different width.","",
            "| Home | "+" | ".join(map(str,CAPS))+" | Coded |","| --- |"+" ---: |"*(len(CAPS)+1)]
    for home,b,c in zip(HOMES,bound,coded,strict=True):
        out.append(f"| {home} | "+" | ".join(f"{v/S:.5f}" for v in (*b[list(CAPS)],c))+" |")
    out += ["","## Interpretation and checks","",
            "The description includes the number of changes, initial choices, the subset of visits "
            "where changes occur and four bits per new choice. Width and fallback are free. "
            "This evaluates one explicit way of sending hindsight choices. A learner can instead "
            "derive choices from its own history. The primary tariff remains unchanged.","",
            f"The [dynamic program](../switch_dp.py) retains {bound.shape[0]*sum(LENGTHS):,} "
            "exact-count minima in trillionths of a bit, rounded down at each forecast. "
            "The zero-switch and unrestricted minima match the independent grid exactly. "
            "At every width the cap of twice the width matches or improves on two scheduled "
            "table revisions. Checks use all 1,600 bits, including incomplete words.","",
            f"The calculation took {d['cpu_s']:.3f} CPU seconds in {d['elapsed_s']:.3f} elapsed seconds. "
            "It reused earlier diagnostic evidence and includes public input checks. A separate "
            "private audit repeats the calculation using direct regression solves.","",
            "[Aggregate prices](switches.npz) · [Receipt](switches.json) · [Analysis](../switches.py)",""]
    return "\n".join(out)


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    flags = cli.add_mutually_exclusive_group()
    flags.add_argument("--run",action="store_true")
    flags.add_argument("--private",action="store_true")
    args = cli.parse_args()
    if args.run:
        run()
    else:
        report = render(*audit(args.private))
        write(DEST/"SWITCHES.md",report)
        print(report.splitlines()[2])
