"""Coverage of first appearances by two transformations of earlier transitions."""
import argparse
from functools import lru_cache
import json
from math import log2,isfinite
from pathlib import Path
import signal
import time

import numpy as np

from compare import cpu,digest,lock
from gaps import screen
from hiring.controls import check
from hiring.run import interrupt
from judge import extended
from renewal.report import write
from spectrum.capacity import S

OUT = screen.DEST/"reach.json"
FILES = ("gaps/REACH.md","gaps/reach.py","gaps/reach_report.py","tests/test_gaps_reach.py",
         "tests/test_gaps_reach_report.py","gaps/identity.py","gaps/screen.py","judge/extended.py",
         "gaps/results/diagnostic.npz","gaps/results/diagnostic.json","gaps/results/summary.json")


def pin():
    return {f:digest(Path(f)) for f in FILES}


def proposals(past,seen,w):
    """The input is the complete history before the next word."""
    tail = past[-129:]
    steps = list(zip(tail,tail[1:]))
    def anchored(x):
        xor = {x^a^b for a,b in steps}-seen
        add = {(x+b-a)%(1<<w) for a,b in steps}-seen
        return xor,add,xor|add
    return [anchored(past[-k] if len(past)>=k else 0) for k in (1,2)]


def distribution(past,flips,w):
    """Private bit tree. Conditional on count zero its word masses suffice."""
    n = max(1,len(past))
    prev = past[-1] if past else 0
    numer = [2*n-1-2*f if prev&(1<<j) else 1+2*f for j,f in enumerate(flips)]
    @lru_cache(maxsize=2048)
    def token(v):
        a = 1<<20
        for j in range(w-1,-1,-1):
            b = (a*numer[j]+n)//(2*n)
            a = b if v&(1<<j) else a-b
        return 1+a
    return token


def measure(y,w):
    check(2<=w<=17 and 1<=len(y)<=1600 and np.isin(y,[0,1]).all(),"Invalid stream")
    past,seen,flips = [],set(),[0]*w
    out = np.zeros((2,2,3,6),dtype=np.float64)
    for end in range(w,len(y)+1,w):
        groups = proposals(past,seen,w)
        token = distribution(past,flips,w)
        unseen = (1<<w)-len(seen)
        mass = (1<<20)+(1<<w)-sum(map(token,sorted(seen)))
        check((mass==0)==(unseen==0) and mass>=unseen,"Invalid mass")
        # Read the word for the external census only after freezing both sets.
        word = int("".join(map(str,map(int,y[end-w:end]))),2)
        if word not in seen:
            loss = log2(mass/token(word))
            for i,sets in enumerate(groups):
                for j,choices in enumerate(sets):
                    hit = word in choices
                    out[int(end>200),i,j] += [1,int(hit),sum(map(token,choices))/mass,
                                               len(choices)/unseen,loss,loss*hit]
        if past:
            for j in range(w):
                flips[j] += ((word^past[-1])>>j)&1
        seen.add(word)
        past.append(word)
    return out


def collect(widths):
    inputs,info = extended.verify_inputs(screen.OFFSETS)
    check(json.loads(json.dumps(info))==json.loads((screen.DEST/"summary.json").read_text())["continuation"],
          "Changed inputs")
    j = screen.OFFSETS[1]
    rows = []
    for buf,selected in zip(inputs,widths,strict=True):
        bits = screen.bits(buf[j:j+200])
        values = {w:measure(bits,w) for w in sorted(set(selected))}
        rows.append([values[w] for w in selected])
    return np.array(rows)


def validate(rows,widths,strata):
    check(rows.shape==(9,8,2,2,3,6) and np.isfinite(rows).all() and (rows>=0).all(),
          "Invalid reach archive")
    n,hit,p,u,cost,reached = np.moveaxis(rows,-1,0)
    check(np.all(n==n[...,:1,:1]) and np.all(cost==cost[...,:1,:1])
          and np.all(n==np.floor(n)) and np.all(hit==np.floor(hit))
          and np.all((n>=hit)&(n+1e-10>=p)&(n+1e-10>=u)&(cost>=reached)),"Invalid exposure or coverage")
    for a in (hit,p,u,reached):
        check((a[...,2]+1e-10>=a[...,:2].max(axis=-1)).all()
              and (a[...,2]<=a[...,:2].sum(axis=-1)+1e-10).all(),"Invalid union")
    for block,ids in zip(rows,widths,strict=True):
        for w in set(ids):
            q = block[np.array(ids)==w]
            check(np.all(q==q[:1]),"Duplicate width changed")
    check(np.array_equal(n[...,0,0].sum(axis=2),strata[...,0])
          and np.allclose(cost[...,0,0].sum(axis=2),strata[...,3]/S,rtol=0,atol=1e-8),
          "First-appearance census drift")


def reference():
    p = screen.DEST/"diagnostic.npz"
    check(digest(p)==json.loads((screen.DEST/"diagnostic.json").read_text())["sha256"],"Receipt mismatch")
    with np.load(p,allow_pickle=False) as f:
        widths = f["widths"]
        return widths.tolist(),f["strata"][np.arange(9)[:,None],widths-2,2]


def run():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        start,used = time.monotonic(),cpu()
        check(not OUT.exists(),"Completed coverage diagnostic")
        files = pin()
        widths,strata = reference()
        rows = collect(widths)
        validate(rows,widths,strata)
        check(files==pin(),"Changed sources")
        doc = dict(rows=rows.tolist(),widths=widths,files=files,
                   unique_widths=sum(len(set(ws)) for ws in widths),
                   elapsed_s=time.monotonic()-start,cpu_s=cpu()-used)
        tmp = OUT.with_suffix(".tmp")
        tmp.write_text(json.dumps(doc,allow_nan=False)+"\n")
        tmp.replace(OUT)


def audit(private=False):
    doc = json.loads(OUT.read_text())
    widths,strata = reference()
    check(doc["files"]==pin() and doc["widths"]==widths and
          doc["unique_widths"]==sum(len(set(ws)) for ws in widths) and
          all(isfinite(doc[k]) and doc[k]>0 for k in ("elapsed_s","cpu_s")),"Coverage receipt drift")
    rows = np.array(doc["rows"])
    validate(rows,widths,strata)
    if private:
        check(np.array_equal(rows,collect(widths)),"Coverage replay drift")
    return doc


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    flags = cli.add_mutually_exclusive_group()
    flags.add_argument("--run",action="store_true")
    flags.add_argument("--private",action="store_true")
    args = cli.parse_args()
    if args.run:
        run()
    else:
        from gaps.reach_report import render
        write(screen.DEST/"REACH.md",render(audit(args.private)))
        print("Verified first-appearance coverage")
