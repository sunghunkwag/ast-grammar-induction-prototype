"""Secondary spent-data timing and program specialization checks."""
import argparse
from fractions import Fraction
import json
from math import fsum
import multiprocessing
from pathlib import Path
import signal
import time

import numpy as np

from compare import cpu,digest,lock
from edits import capacity,direct,position,score,screen,survival
from hiring.controls import check
from hiring.run import interrupt,worker_start
from judge import extended,home
from judge.cycle import LOSS
from renewal.report import write

DEST = screen.DEST
OUT = DEST/"diagnostic.json"
FILES = ("edits/SCREEN.md","edits/OPENING.md","edits/SPECIALIZATION.md",
         "edits/diagnostic.py","edits/survival.py","edits/position.py","edits/direct.py",
         "edits/screen.py","edits/score.py","edits/capacity.py","edits/verify.py",
         "tests/test_edits_diagnostic.py","tests/test_edits_position.py",
         "edits/results/summary.json","edits/results/paths.npz","setread/results/paths.npz",
         "judge/home.py","judge/extended.py","judge/cycle.py","compare.py","renewal/report.py")
NAMES = ("Shared validated","Shared extension","Shared free blocks",
         "Separate validated","Separate extension","Separate free blocks")
SLICES = ((0,200),(0,256),(256,456),(456,800),(800,1600))
DELAYED = [j for j in range(13) if j!=6]


def opening(y,q):
    check(len(y)==1600 and q.shape==(8,1600,13) and np.all((q>=512)&(q<=65024)) and
          (q[:,:256,DELAYED]==q[:,:256,7,None]).all(),"Invalid opening")
    fee = LOSS[np.where(y[None,:,None],q,65536-q)]
    return np.array([[[fsum(row[k:l].tolist()) for k,l in SLICES] for row in x.T] for x in fee])


def task(job):
    w,buf,pin,version,identity,expected = job
    y = screen.bits(buf)
    key = [version,identity]
    tag = f"fragment-{w}-1"
    def build():
        stored = screen.checkpoint(screen.ROOT/(tag+".npz"),[key,tag,screen.sha(y,"u1")],None)
        q = direct.bank(y)
        check(screen.sha(q,"<u2").encode()==stored["bank_tag"],"Changed specialist input")
        for j,paths in enumerate(stored["extra"]):
            check(np.array_equal(screen.tags(paths),expected[j]),"Changed opening input")
        return dict(bounds=position.measure(y,q),opening=opening(y,stored["extra"]))
    return screen.checkpoint(screen.ROOT/f"specialization-{w}.npz",[pin,w,screen.sha(y,"u1")],build)


def analyze(bounds,opening_prices,a):
    check(bounds.shape==(9,6) and np.isfinite(bounds).all() and
          (bounds>=0).all() and (bounds<=11200).all(),"Invalid bounds")
    check(np.array_equal(bounds[:,1:3],a["bounds"][:,3:5]) and
          np.all(bounds[:,[0,1,3,4,1,2]]>=bounds[:,[1,2,4,5,4,5]]),"Nested schedules disagree")
    check(np.all(a["trace"][:,:,2]>=bounds[:,0,None]),"A validated path beat its bound")
    x = opening_prices
    check(x.shape==(9,8,13,5) and np.isfinite(x).all() and np.all(x>0) and
          (x[:,:,DELAYED,:2]==x[:,:,7,None,:2]).all(),"Changed delayed opening")
    fees = a["costs"][:8,:,1,7:].transpose(1,0,2,3)
    total = np.stack([x[...,0],x[...,1:4].sum(axis=-1),x[...,1:].sum(axis=-1)],axis=-1)
    check(np.allclose(total,fees,atol=1e-9,rtol=0),"Opening prices differ")
    with np.load(score.ORIGINAL,allow_pickle=False) as old:
        query = old["costs"][:,:,1,:,2]
    paid,gains = [],[]
    for w in range(9):
        paid.append(sum(map(Fraction,query[:,w,0].tolist()))+16*capacity.CHARGE)
        ref = list(map(Fraction,query[:,w].min(axis=1).tolist()))
        gains.append([sum(max(0,b-Fraction(float(price))) for b in ref) for price in bounds[w]])
    pct = []
    for omit in (None,*range(9)):
        keep = [w for w in range(9) if w!=omit]
        charge = sum(paid[w] for w in keep)
        pct.append([100*sum(gains[w][j] for w in keep)/charge for j in range(6)])
    return dict(below=bool(pct[0][4]<2),percentages=[[float(n) for n in row] for row in pct],
                validation_cost=(bounds[:,[0,3]]-bounds[:,[1,4]]).mean(axis=0).tolist())


def files():
    return {k:digest(Path(k)) for k in FILES}


def load(pins):
    d = json.loads((DEST/"summary.json").read_text())
    check(d["evidence"]["paths.npz"]==pins["edits/results/paths.npz"] and
          all(pins[k]==d["files"][k] for k in pins if k in d["files"]),"Primary identity mismatch")
    with np.load(DEST/"paths.npz",allow_pickle=False) as archive:
        return d,dict(archive)


def run(workers):
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        check(not OUT.exists(),"Completed diagnostic")
        start,used = time.monotonic(),cpu()
        pins = files()
        d,a = load(pins)
        data,_ = extended.verify_inputs(screen.OFFSETS)
        jobs = [(w,buf[18225:18425],home.version(pins),home.version(d["files"]),
                 screen.sha(a["training"],"<i8"),a["hashes"][:8,w,1,7:]) for w,buf in enumerate(data)]
        with multiprocessing.get_context("fork").Pool(workers,initializer=worker_start) as pool:
            values = home.stack(pool.map(task,jobs,chunksize=1))
            pool.close()
            pool.join()
        result = analyze(values["bounds"],values["opening"],a)
        check(pins==files(),"Changed input")
        doc = dict(files=pins,analysis=result,bounds=values["bounds"].tolist(),opening=values["opening"].tolist(),
                   cpu_s=cpu()-used,elapsed_s=time.monotonic()-start,workers=workers)
        tmp = OUT.with_suffix(".tmp")
        tmp.write_text(json.dumps(doc,allow_nan=False,separators=(",",":"))+"\n")
        tmp.replace(OUT)
        return doc,a


def verify():
    d = json.loads(OUT.read_text())
    pins = files()
    _,a = load(pins)
    check(d["files"]==pins and all(0<d[k]<np.inf for k in ("cpu_s","elapsed_s")) and
          analyze(np.array(d["bounds"]),np.array(d["opening"]),a)==d["analysis"],"Audit failed")
    return d,a


def row(name,values):
    return f"| {name} | "+" | ".join(values)+" |"


def render(d):
    a = d["analysis"]
    out = ["# Is validation or sharing the limiting constraint?","",
           "This [secondary diagnostic](../SPECIALIZATION.md) lets the judge see every answer. "
           "The comparison holds the 585 program definitions and their private counters fixed. "
           "A shared program serves every position at a given width. Separate programs can change "
           "independently at each position. Validated extensions have to beat the parent over the "
           "last complete block with the prescribed delay. Free extensions remove both constraints. "
           "Free blocks permit arbitrary replacement, including on the opening block.","",
           ("**Omit position-only extensions of this grammar.** The optimistic bound remains below 2%."
            if a["below"] else "**Inconclusive.** The position-specific extension bound leaves 2% open."),
           "The [original decision](RESULTS.md) cannot change. All measurements use the same spent queries.","",
           "## Upper estimates of charged savings","",
           "The denominator and fallback use the [original 299 paths and charges](CAPACITY.md). "
           "Each omission removes only that destination from scoring.","",row("Omitted",NAMES),
           "| --- |"+" ---: |"*6]
    for name,r in zip(("None",*capacity.HOMES),a["percentages"],strict=True):
        out.append(row(name,[f"{x:.8f}%" for x in r]))
    x,y = a["validation_cost"]
    out += ["","## Price floors in bits per 200-byte query","",
            f"Removing delay and validation lowered the average oracle floor by {x:.5f} bits "
            f"when sharing and {y:.5f} with separate programs. These compare optimistic schedules. "
            "A common action with positive total savings can have negative savings at a specific "
            "position, so specialization under validation need not help on each query.","",
            row("Domain",NAMES),"| --- |"+" ---: |"*6]
    for name,r in zip(capacity.HOMES,d["bounds"],strict=True):
        out.append(row(name,[f"{v:.6f}" for v in r]))
    out += ["","For each width, the independent position products multiply before the width "
            "likelihoods are averaged. Two exact dynamic programs must agree. The shared extension "
            "and shared free-block floors reproduce their primary values. Each cell includes the same "
            "wire and numerical allowances. Positions can share past input bits because the observed "
            "history is fixed, and the upper bound does not assume statistical independence.","",
            f"The [receipt](diagnostic.json) includes the [opening check](OPENING.md). Together these "
            f"used {d['cpu_s']:.3f} CPU seconds over {d['elapsed_s']:.3f} seconds with {d['workers']} "
            "worker processes. The judge rebuilt 134,784,000 width and program codes for the nine "
            "queries and checked the input digests. No new training, native interactions or data.",""]
    return "\n".join(out)


def timing(d):
    x = np.array(d["opening"])
    out = ["# When did the first edit have a chance to help?","",
           "**The original joint diagnostic was impossible by construction.** All delayed arms "
           "and Root issued identical codes for the first 256 bits. The first proposal requires "
           "128 bits of evidence and another 128 bits of validation. The first 25 bytes end at bit "
           "200. We retain that test and its failure. Exhaustive can change at bit 129.","",
           "The [supplementary question](../OPENING.md) uses bytes 33–57 as the first 25 bytes "
           "after a delayed change becomes possible. It cannot replace any registered comparison. "
           "Positive values mean Edit saved raw bits per byte. These are descriptive 95% Student "
           "intervals over nine homes and eight historical panels. The last column gives the range "
           "after removing one destination at a time with donor fits fixed.","",
           "| Against | Bytes | Mean | Home interval | Panel interval | Omission range |",
           "| --- | --- | ---: | ---: | ---: | ---: |"]
    def band(z,t):
        half = t*z.std(ddof=1)/np.sqrt(len(z))
        return f"[{z.mean()-half:+.7f}, {z.mean()+half:+.7f}]"
    for i,name in enumerate(score.MODES):
        if i==7:
            continue
        for j in (2,3,4):
            start,stop = SLICES[j]
            delta = 8*(x[:,:,i,j]-x[:,:,7,j])/(stop-start)
            h,p = delta.mean(axis=1),delta.mean(axis=0)
            omit = (h.sum()-h)/8
            out.append(row(name.capitalize().replace("_"," "),[f"{1+start//8}–{stop//8}",
                       f"{h.mean():+.7f}",band(h,2.306004135204166),band(p,2.3646242515927844),
                       f"[{omit.min():+.7f}, {omit.max():+.7f}]"]))
    out += ["","All prices reuse independently checked fragment checkpoints. The first 25, first "
            "100 and full 200-byte costs agree with the primary archive. [Receipt and costs](SPECIALIZATION.md).",""]
    return "\n".join(out)


if __name__=="__main__":
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--run",action="store_true")
    args.add_argument("--workers",type=int,choices=(1,2,3,4),default=4)
    opt = args.parse_args()
    doc,data = run(opt.workers) if opt.run else verify()
    write(DEST/"SURVIVAL.md",survival.render(data))
    write(DEST/"OPENING.md",timing(doc))
    write(DEST/"SPECIALIZATION.md",render(doc))
    print("Separate extension ceiling",doc["analysis"]["percentages"][0][4])
