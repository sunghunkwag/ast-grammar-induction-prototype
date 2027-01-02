"""Replay rank forecasts with only the recipient value histogram warmed."""
import argparse
import json
from math import sqrt
import os
from pathlib import Path
import re
import signal
from statistics import stdev
import time

if __name__=="__main__":
    for key in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS"):
        os.environ[key] = "1"

import numpy as np

from compare import cpu,digest,lock
from copula import screen
from hiring.controls import check
from hiring.run import interrupt
from innovation.report import HOMES
from innovation.screen import arrays_digest,sha
from interleave.mix import mixture
from judge import copula,extended,home
from merging.matching import load_cell
from renewal.report import write

ARCHIVE = screen.DEST/"warm.npz"
RECEIPT = screen.DEST/"warm.json"
ROOT = screen.ROOT/"warm"
FILES = ("copula/WARM.md","copula/warm.py","tests/test_copula_warm.py",
         "copula/SCREEN.md","copula/screen.py","copula/verify.py","copula/replay.py",
         "judge/copula.py","judge/extended.py","judge/home.py","judge/cycle.py",
         "compare.py","hiring/run.py","hiring/controls.py","merging/matching.py",
         "innovation/report.py","innovation/screen.py","interleave/mix.py",
         "renewal/report.py","copula/results/summary.json","copula/results/paths.npz")
COLUMNS = [147,151,152,149]
LABELS = ("Independence","Copula","Shuffle","Local")
METRICS = ("Interaction","Warm vs Independence","Warm vs Shuffle","Warm vs Local")
# The two seeds in a panel share their donor fit, but shuffle separately.
SELECT = np.array([[0,1+i%8,9+i,25] for i in range(16)])


def record(support,y,w,low,reverse=False):
    """Keep only backward-aligned complete words, forgetting their sequence at tick zero."""
    if support is None:
        return copula._record(y,w,low,True)
    aligned = support[len(support)%w:].reshape(-1,w)
    words = len(aligned)
    prefix = (aligned[::-1] if reverse else aligned).ravel()
    data = copula._record(np.concatenate((prefix,y)),w,low,True)
    prior = data["prior"][words:].copy()
    prior[0] = 32
    return dict(masses=data["masses"][:,len(prefix):].copy(),
                group=data["group"][len(prefix):]-words,prior=prior)


def laws(a,w):
    fits = np.stack([screen.fit_subset(a["training"],w,m) for m in (1,2,4,8,16,32,64,128,0)])
    check(np.array_equal([sha(x,"<u2").encode() for x in fits],a["policy"][w,[*range(8),-1]]),
          "Changed historical fits")
    shuffled = []
    for i in range(16):
        perm = np.random.Generator(np.random.PCG64(i+1)).permutation(8)
        shuffled.append(fits[i%8][:,perm])
    return np.stack([np.full_like(fits[0],2048),*fits[:8],*shuffled,fits[-1]])


def forecasts(support,y,tables,check_order=False):
    """Process one representation at a time, then mix only from the first query bit."""
    y = copula._bits(y)
    support = None if support is None else copula._bits(support)
    rows = []
    for w,low in copula._REPS:
        row = record(support,y,w,low)
        if check_order and support is not None:
            rev = record(support,y,w,low,True)
            check(all(np.array_equal(row[k],rev[k]) for k in row),"Support order affected query")
        rows.append(row)
    bank = copula._members(rows,copula._tables(tables))
    return np.column_stack([mixture(y,np.ascontiguousarray(q)) for q in bank.transpose(1,0,2)])


def confirm(a,w,costs,hashes):
    for key,values in (("costs",costs),("hashes",hashes)):
        expected = a[key][:,w,1][:,COLUMNS]
        check(np.array_equal(values[:,0],expected),f"Cold {key} mismatch")


def sample(a,w,buf):
    i,j = screen.OFFSETS
    tables = laws(a,w)
    support,y = screen.bits(buf[i:j]),screen.bits(buf[j:j+200])
    check(len(support)==len(y)==1600,"Incomplete visit")
    changed = y.copy()
    changed[648:] ^= 1
    costs,hashes = [],[]
    for prefix in (None,support):
        q = forecasts(prefix,y,tables,check_order=True)
        other = forecasts(prefix,changed,tables)
        check(np.array_equal(q[:649],other[:649]),"Suffix leakage")
        costs.append(home.price(y,q)[SELECT])
        hashes.append(np.array([sha(col,"<u2") for col in q.T],dtype="S64")[SELECT])
    x = dict(costs=np.stack(costs,axis=1),hashes=np.stack(hashes,axis=1))
    confirm(a,w,**x)
    return x


def validate(a,costs,hashes):
    check(costs.shape==(9,16,2,4,3) and costs.dtype==np.float64 and
          hashes.shape==costs.shape[:-1] and hashes.dtype==np.dtype("S64"),"Invalid warm archive")
    increments = np.diff(costs,axis=-1,prepend=0.)
    check(np.isfinite(costs).all() and (increments>0).all() and
          (increments<=[3200,9600,12800]).all(),"Invalid wire prices")
    check(all(re.fullmatch(rb"[0-9a-f]{64}",h) for h in hashes.flat),"Digest format")
    check(np.all(hashes[:,:,:,[0,3]]==hashes[:,:1,:,[0,3]]) and
          np.array_equal(hashes[:,:8,:,1],hashes[:,8:,:,1]),"Seed dependence drift")
    for w in range(9):
        confirm(a,w,costs[w],hashes[w])
        seen = {}
        for tag,row in zip(hashes[w].flat,costs[w].reshape(-1,3),strict=True):
            check(np.array_equal(seen.setdefault(tag,row),row),"Duplicate price drift")


def metrics(prices):
    """Last axes are cold/warm and path. Positive savings favor Copula."""
    cold,warm = prices[...,0,:],prices[...,1,:]
    savings = warm[...,[0,2,3]]-warm[...,1,None]
    interaction = savings[...,0]-(cold[...,0]-cold[...,1])
    return np.concatenate((interaction[...,None],savings),axis=-1)


def describe(values):
    """One paired observation per destination, seed and contrast."""
    check(values.shape[:2]==(9,16) and values.ndim==3 and np.isfinite(values).all(),"Bad observations")
    homes = values.mean(axis=1)
    seeds = values.mean(axis=0)
    panels = (seeds[:8]+seeds[8:])/2
    omit = np.stack([np.delete(homes,w,axis=0).mean(axis=0) for w in range(9)])
    mean = panels.mean(axis=0)
    def half(rows,t):
        return np.array([t*stdev(col.tolist())/sqrt(len(rows)) for col in rows.T])
    h = half(panels,2.3646242515927844)
    s = half(seeds,2.131449545559323)
    return dict(mean=mean.tolist(),seeds=seeds.tolist(),panels=panels.tolist(),homes=homes.tolist(),
                omit=omit.tolist(),lower=(mean-h).tolist(),upper=(mean+h).tolist(),
                seed_lower=(mean-s).tolist(),seed_upper=(mean+s).tolist())


def summarize(costs):
    full = describe(metrics(costs[...,2])/200)
    criteria = {name:bool(full["mean"][k]>0 and all(row[k]>0 for row in full["omit"]))
                for k,name in enumerate(METRICS)}
    return dict(**full,criteria=criteria,supported=all(criteria.values()))


def inputs():
    return {f:digest(Path(f)) for f in FILES}


def archive(private):
    from copula.verify import verify
    verify(private=private)
    with np.load(screen.DEST/"paths.npz",allow_pickle=False) as f:
        return {k:f[k] for k in ("training","policy","hashes","costs")}


def measure(a,version,private):
    data,_ = extended.verify_inputs(screen.OFFSETS)
    rows,work,reused = [],[],[]
    for w,buf in enumerate(data):
        path = ROOT/f"{w:02}.npz"
        key = [version,w]
        if path.exists():
            reused.append(w)
        if private or not path.exists():
            t,used = time.monotonic(),cpu()
            fresh = sample(a,w,buf)
            if not private:
                info = dict(key=key,sha256=arrays_digest(fresh.values()),
                            cpu_s=cpu()-used,elapsed_s=time.monotonic()-t)
                tmp = path.with_suffix(".tmp")
                with tmp.open("wb") as f:
                    np.savez_compressed(f,**fresh,receipt=json.dumps(info))
                    f.flush()
                    os.fsync(f.fileno())
                tmp.replace(path)
        row,receipt = load_cell(path,key)
        if private:
            check(all(np.array_equal(row[k],v) for k,v in fresh.items()),"Private replay mismatch")
        rows.append(row)
        work.append(receipt)
        print("Verified histogram intervention at home",w,flush=True)
    return home.stack(rows),work,reused


def run():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        t,used = time.monotonic(),cpu()
        check(not RECEIPT.exists(),"Completed warm diagnostic")
        ROOT.mkdir(exist_ok=True)
        files = inputs()
        a = archive(True)
        x,work,reused = measure(a,home.version(files),False)
        validate(a,**x)
        result = summarize(x["costs"])
        check(inputs()==files,"Changed input")
        tmp = ARCHIVE.with_suffix(".tmp")
        with tmp.open("wb") as f:
            np.savez_compressed(f,**x)
        tmp.replace(ARCHIVE)
        d = dict(files=files,sha256=digest(ARCHIVE),work=work,reused=reused,summary=result,
                 metrics=list(METRICS),labels=list(LABELS),numpy=np.__version__,
                 elapsed_s=time.monotonic()-t,cpu_s=cpu()-used+sum(work[i]["cpu_s"] for i in reused))
        tmp = RECEIPT.with_suffix(".tmp")
        tmp.write_text(json.dumps(d,indent=2,allow_nan=False)+"\n")
        tmp.replace(RECEIPT)


def audit(private=False):
    a = archive(private)
    d = json.loads(RECEIPT.read_text())
    check(d["files"]==inputs() and d["sha256"]==digest(ARCHIVE) and
          d["metrics"]==list(METRICS) and d["labels"]==list(LABELS) and len(d["work"])==9 and
          sorted(set(d["reused"])&set(range(9)))==d["reused"],"Receipt drift")
    with np.load(ARCHIVE,allow_pickle=False) as f:
        x = dict(f)
    check(set(x)=={"costs","hashes"},"Changed archive fields")
    validate(a,**x)
    version = home.version(d["files"])
    for w,r in enumerate(d["work"]):
        check(r["key"]==[version,w] and
              r["sha256"]==arrays_digest([x["costs"][w],x["hashes"][w]]),"Home drift")
    check(all(0<row[k]<float("inf") for row in [d,*d["work"]] for k in ("cpu_s","elapsed_s")),
          "Invalid timing")
    check(d["summary"]==summarize(x["costs"]),"Changed histogram summary")
    if private:
        fresh,work,_ = measure(a,version,True)
        check(work==d["work"] and all(np.array_equal(x[k],v) for k,v in fresh.items()),
              "Private receipt drift")
    return d,x


def render(d,x):
    s = d["summary"]
    verdict = "met" if s["supported"] else "missed"
    out = ["# Does a warmer private histogram help transfer?","",
           f"The [registered secondary test](../WARM.md) **{verdict} the joint criterion**. "
           "The interaction is Copula’s savings over Independence with a warm histogram minus "
           f"the same savings with a cold histogram. It was **{s['mean'][0]:+.6f} bits per byte** "
           "over the full 200-byte query. Each required contrast must be strictly positive "
           "overall and after every single destination omission.",""]
    for j,name in enumerate(METRICS):
        failed = (["all homes"] if s["mean"][j]<=0 else [])+[
            "without "+h for h,row in zip(HOMES,s["omit"],strict=True) if row[j]<=0]
        out.append(f"* {name} "+("failed "+", ".join(failed)+"." if failed else "passed."))
    out += ["","## Loss and paired savings in raw bits per byte","",
            "Lower loss is better. Positive savings favor Copula over the named comparator. "
            "Each home and seed receives equal weight. Seeds 1–8 and 9–16 use the same eight "
            "historical fits in order, with separate row permutations. The 95% Student intervals "
            "use the 16 seed means and the eight paired panel means. They are descriptive because "
            "all fits share evaluation destinations. The first 25 bytes form both the first "
            "prefix and the first disjoint window.",""]
    costs = x["costs"]
    for label,start,end,n in (("1–25",None,0,25),("1–100",None,1,100),("1–200",None,2,200),
                              ("26–100",0,1,75),("101–200",1,2,100)):
        raw = costs[...,end]-(0 if start is None else costs[...,start])
        values = np.concatenate((raw.reshape(9,16,8),metrics(raw)),axis=-1)/n
        stats = describe(values)
        names = [f"{condition} {method}" for condition in ("Cold","Warm") for method in LABELS]
        out += [f"### Bytes {label}","","| Loss or contrast | Mean | Seed 95% | Panel 95% | Drop one home |",
                "| --- | ---: | ---: | ---: | ---: |"]
        for k,name in enumerate([*names,*METRICS]):
            omitted = np.array(stats["omit"])[:,k]
            out.append(f"| {name} | {stats['mean'][k]:+.6f} | "
                       f"[{stats['seed_lower'][k]:+.6f}, {stats['seed_upper'][k]:+.6f}] | "
                       f"[{stats['lower'][k]:+.6f}, {stats['upper'][k]:+.6f}] | "
                       f"[{omitted.min():+.6f}, {omitted.max():+.6f}] |")
        out.append("")
    for title,key,names in (("Destination","homes",HOMES),("Omitted destination","omit",HOMES),
                            ("Seed","seeds",range(1,17)),("Panel","panels",range(1,9))):
        out += [f"## {title} contrasts over 200 bytes","",f"| {title} | "+" | ".join(METRICS)+" |",
                "| --- |"+" ---: |"*4]
        for name,row in zip(names,s[key],strict=True):
            out.append(f"| {name} | "+" | ".join(f"{v:+.6f}" for v in row)+" |")
        out.append("")
    out += ["## Intervention and checks","",
            "Each of 32 representations takes all complete support groups aligned to the query. "
            "Only the private value frequencies persist. The prior rank is uniform at the first "
            "query group, the clock starts at zero and all widths start with equal weight. "
            "Reversing the complete support groups separately at each width left every query "
            "rank and candidate mass unchanged. Inverting all query bits after the first 648 left "
            "the first 649 forecasts unchanged in both conditions, including the prediction of "
            "the first altered bit. Cold prices and wire digests matched all 576 original paths.","",
            f"Production used {d['cpu_s']:.2f} CPU seconds in {d['elapsed_s']:.2f} elapsed seconds. "
            f"CPU includes the main audit and recorded work for {len(d['reused'])} reused home "
            "checkpoints. Each home used nine historical fits and 26 mixtures per condition "
            "after sharing repeated fits. Both conditions and their suffix controls together "
            "required 47,923,200 member predictions and 1,497,600 mixture forecasts across nine "
            "homes. Reversal checks recomputed 288 warm representations. No extra native steps "
            "were used. Support access and extra computation belong only to this diagnostic. "
            "It cannot change the opportunity threshold or establish transfer to new kinds.","",
            "The public audit checks the [receipt](warm.json) and recomputes the comparisons "
            "from [prefix prices and wire digests](warm.npz). The private audit additionally "
            "refits the tables and reproduces every forecast and intervention check.","",
            "[Code](../warm.py) · [Tests](../../tests/test_copula_warm.py)",""]
    return "\n".join(out)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    flags = parser.add_mutually_exclusive_group()
    flags.add_argument("--run",action="store_true")
    flags.add_argument("--private",action="store_true")
    args = parser.parse_args()
    if args.run:
        run()
    else:
        d,x = audit(args.private)
        write(screen.DEST/"WARM.md",render(d,x))
        print("Verified histogram intervention",d["summary"]["criteria"])
