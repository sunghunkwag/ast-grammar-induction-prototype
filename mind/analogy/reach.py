"""Independent check of coverage and the two parts of unseen identity savings."""
import argparse
from fractions import Fraction
import json
from math import log2,isfinite
from pathlib import Path
import signal
import time

import numpy as np

from analogy import replay,screen,verify
from compare import cpu,digest,lock
from gaps import reach as earlier, reach_report
from gaps.analysis import observations,summary
from hiring.controls import check
from hiring.run import interrupt
from judge import extended
from renewal.report import write

DEST = screen.DEST
OUT = DEST/"reach.json"
FILES = ("analogy/REACH.md","analogy/reach.py","tests/test_analogy_reach.py",
         "analogy/SCREEN.md","analogy/MEASURES.md","analogy/screen.py","analogy/verify.py",
         "analogy/replay.py","gaps/reach.py","gaps/reach_report.py","gaps/analysis.py",
         "judge/extended.py","analogy/results/diagnostic.npz","analogy/results/diagnostic.json",
         "analogy/results/paths.npz","analogy/results/summary.json")


def pin():
    return {f:digest(Path(f)) for f in FILES}


def split(y,w,tables):
    """Evaluate both conditional ratios. The base reduces to B on unseen words."""
    check(2<=w<=17 and len(y)<=1600 and np.isin(y,[0,1]).all()
          and tables.ndim==2 and tables.shape[1]==109 and tables.dtype==np.uint16
          and ((tables>=128)&(tables<=32768)).all(),"Invalid rows or inputs")
    past,seen,flips = [],set(),[0]*w
    out = np.zeros((len(tables),2,2,2))
    coverage = np.zeros((2,3))
    for end in range(w,len(y)+1,w):
        tail = past[-129:]
        candidates = replay.proposals(list(zip(tail,tail[1:])),past[-1] if past else 0,w)
        token = earlier.distribution(past,flips,w)
        # All nonproposed unseen values share the single residual factor.
        unseen = (1<<20)+(1<<w)-sum(map(token,seen))
        labels = {v:replay.cell(meta,False,token(v),w) for v,meta in candidates.items() if v not in seen}
        proposed = sum(map(token,labels))
        base = [unseen-proposed,proposed]
        mass = np.zeros(109,dtype=np.int64)
        mass[108] = base[0]
        for v,c in labels.items():
            mass[c] += token(v)
        check(mass.min()>=0 and mass.sum()==unseen,"Mass drift")
        sides = np.column_stack((mass[108]*tables[:,108].astype(np.int64),tables[:,:108]@mass[:108]))
        word = int("".join(map(str,map(int,y[end-w:end]))),2)
        if word not in seen:
            j,h = int(end>200),int(word in labels)
            coverage[j] += [1,h,proposed/unseen]
            for i,t in enumerate(tables):
                side = int(sides[i,h])
                member = Fraction(side*unseen,int(sides[i].sum())*base[h])
                within = Fraction(int(t[labels.get(word,108)])*base[h],side)
                check(h or within==1,"Residual multiplier failed to cancel")
                out[i,j,h] += [log2(member),log2(within)]
        if past:
            for j in range(w):
                flips[j] += ((word^past[-1])>>j)&1
        seen.add(word)
        past.append(word)
    return out,coverage


def reference():
    with np.load(DEST/"diagnostic.npz",allow_pickle=False) as f:
        widths,counts,price = f["widths"],f["counts"],f["prices"]
    for name,receipt in (("diagnostic","diagnostic"),("paths","summary")):
        d = json.loads((DEST/f"{receipt}.json").read_text())
        expected = d["sha256"] if name=="diagnostic" else d["evidence"]["paths.npz"]
        check(digest(DEST/f"{name}.npz")==expected,"Evidence drift")
    return widths,counts,price


def collect(widths):
    inputs,info = extended.verify_inputs(screen.OFFSETS)
    check(json.loads(json.dumps(info))==json.loads((DEST/"summary.json").read_text())["continuation"],
          "Input drift")
    j = screen.OFFSETS[1]
    rows = np.zeros((9,8,2,2,3,6))
    effects = np.zeros((9,8,2,2,2))
    with np.load(DEST/"paths.npz",allow_pickle=False) as f:
        a = {k:f[k] for k in ("training","policy")}
    for i,buf in enumerate(inputs):
        tables = verify.refits(a,i)[:8]
        bits = screen.bits(buf[j:j+200])
        for w in sorted(set(widths[i].tolist())):
            mask = widths[i]==w
            coverage = earlier.measure(bits,w)
            savings,counts = split(bits,w,tables[mask,w-2])
            check(np.allclose(coverage[:,0,2,:3],counts,atol=1e-10,rtol=0),"Coverage drift")
            rows[i,mask] = coverage
            effects[i,mask] = savings
    return rows,effects


def validate(rows,effects,ref):
    widths,counts,prices = ref
    check(rows.shape==(9,8,2,2,3,6) and effects.shape==(9,8,2,2,2)
          and np.isfinite(effects).all(),"Invalid decomposition")
    reach_report.summarize(rows)
    check(np.array_equal(rows[:,:,:,0,2,0],counts[:,:,:,0,:].sum(axis=-1)) and
          np.array_equal(rows[:,:,:,0,2,1],counts[:,:,:,0,1]),"Wrong first-appearance totals")
    neutral = prices[:,:,:,0,:,3,1]
    rule = prices[:,:,:,0,:,0,1]
    check(np.allclose(rows[:,:,:,0,2,4],neutral.sum(axis=-1),atol=1e-9,rtol=0) and
          np.allclose(rows[:,:,:,0,2,5],neutral[...,1],atol=1e-9,rtol=0) and
          np.allclose(effects.sum(axis=-1),neutral-rule,atol=1e-9,rtol=0) and
          not effects[...,0,1].any(),"Identity reconciliation failed")
    for ws,item in zip(widths,rows,strict=True):
        for w in set(ws):
            selected = item[ws==w]
            check(np.all(selected==selected[:1]),"Repeated width coverage drift")


def run():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        start,used = time.monotonic(),cpu()
        check(not OUT.exists(),"Already completed")
        files = pin()
        ref = reference()
        rows,effects = collect(ref[0])
        validate(rows,effects,ref)
        check(files==pin(),"Changed sources")
        doc = dict(rows=rows.tolist(),effects=effects.tolist(),widths=ref[0].tolist(),files=files,
                   unique_widths=sum(len(set(ws)) for ws in ref[0]),
                   elapsed_s=time.monotonic()-start,cpu_s=cpu()-used)
        tmp = OUT.with_suffix(".tmp")
        tmp.write_text(json.dumps(doc,allow_nan=False)+"\n")
        tmp.replace(OUT)


def audit(private=False):
    doc = json.loads(OUT.read_text())
    ref = reference()
    check(doc["files"]==pin() and doc["widths"]==ref[0].tolist() and
          doc["unique_widths"]==sum(len(set(ws)) for ws in ref[0]) and
          all(isfinite(doc[k]) and doc[k]>0 for k in ("elapsed_s","cpu_s")),"Receipt drift")
    rows,effects = np.array(doc["rows"]),np.array(doc["effects"])
    validate(rows,effects,ref)
    if private:
        x,y = collect(ref[0])
        check(np.array_equal(x,rows) and np.array_equal(y,effects),"Private replay drift")
    return doc,ref[1]


def contributions(doc,counts):
    size = counts.sum(axis=(3,4))*np.array(doc["widths"])[...,None]/8
    terms = np.array(doc["effects"])
    values = []
    for period in (slice(None),slice(1),slice(1,None)):
        denom = size[:,:,period].sum(axis=2)
        v = terms[:,:,period].sum(axis=2)/denom[...,None,None]
        values.append(np.stack([v[...,0,0],v[...,1,0],v[...,0].sum(axis=-1),
                                v[...,1,1],v.sum(axis=(-1,-2))],axis=-1))
    return values


def positive(values):
    homes = values.mean(axis=1)[:,[2,3]]
    return (homes.mean(axis=0)>0).all() and ((homes.sum(axis=0)-homes)>0).all()


def render(doc,counts):
    # Use the same aggregation and table definitions as the earlier census.
    coverage = reach_report.render(doc).split("## Scope and cost")[0]
    values = contributions(doc,counts)
    passed = all(positive(values[k]) for k in (0,2))
    verdict = "passed" if passed else "failed"
    names = ("Membership on misses","Membership on hits","Membership","Within proposals","Identity")
    lines = [coverage.rstrip(),"","## Allocation on first appearances","",
             f"The [two-stage criterion](../REACH.md) **{verdict}**. Both membership and choice "
             "within proposals must improve relative to Neutral across the full query and "
             "after byte 25, including every single-home omission.","",
             "Membership prices whether the true word belongs to the union conditional on "
             "novelty. The second term prices the word within the realized side. Both predictors "
             "assign the same conditional probabilities within misses because a common factor "
             "cancels there. Their two savings sum to the independently measured identity saving "
             "for first appearances. Positive contributions favor Analogy. Each figure divides "
             "by the number of complete bytes in the entire window. Intervals below use the "
             "eight paired historical panels, which all share the same nine query fragments.","",
             "| Bytes | Component | Bits saved per byte | Panel 95% | Drop one home |",
             "| --- | --- | ---: | ---: | ---: |"]
    for name,v in zip(reach_report.WINDOWS,values,strict=True):
        for i,term in enumerate(names):
            lines.append(f"| {name} | {term} | {summary(v[...,i])} |")
    for name,v in zip(reach_report.WINDOWS,values,strict=True):
        lines += ["",f"### {name} by home and historical panel"]
        observations(lines,v,names)
    lines += ["","## Scope and cost","",
              f"The [earlier measurement](../../gaps/results/REACH.md) used Gaps to select widths. "
              f"This calculation uses {doc['unique_widths']} home and width pairs selected on "
              "preceding support by Analogy. The updated questions are later fragments of "
              "the same homes. This exploratory check cannot change the primary decision. "
              f"Rebuilding proposals and checking allocations used {doc['cpu_s']:.3f} CPU seconds "
              f"in {doc['elapsed_s']:.3f} elapsed seconds.","",
              "[Archive](reach.json) · [Implementation](../reach.py) · [Coverage tables](../../gaps/reach_report.py)",""]
    return "\n".join(lines)


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    flags = cli.add_mutually_exclusive_group()
    flags.add_argument("--run",action="store_true")
    flags.add_argument("--private",action="store_true")
    args = cli.parse_args()
    if args.run:
        run()
    else:
        doc,counts = audit(args.private)
        text = render(doc,counts)
        write(DEST/"REACH.md",text)
        print(text.splitlines()[2])
        print(text.split("## Allocation on first appearances")[1].strip().splitlines()[0])
