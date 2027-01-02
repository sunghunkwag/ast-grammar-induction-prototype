"""Compare training-like prices to a causal mixture on the same disclosed bits."""
import argparse
from math import fsum
import json
import os
from pathlib import Path
import time

import numpy as np

from compare import cpu,digest,lock
from featurefit import analysis,diagnostic,direct,screen,verify
from hiring.controls import check
from innovation.report import HOMES
from judge import extended,featurefit,home
from judge.cycle import LOSS
from renewal.report import write

WINDOWS = ((256,1024),(0,1600),(0,200),(200,800),(800,1600))
LABELS = ("33–128","1–200","1–25","26–100","101–200")
METHODS = ("Mean width loss","Best fixed width","Actual mixture")
CONTROLS = ("Random","Local","Detached")
LENGTH = np.array([(j-i)//8 for i,j in WINDOWS])
DEST = screen.DEST
DOC = DEST/"objective.json"
PATH = DEST/"objective.npz"
FILES = ("featurefit/OBJECTIVE.md","featurefit/objective.py","tests/test_featurefit_objective.py",
         "featurefit/analysis.py","featurefit/diagnostic.py","featurefit/direct.py","featurefit/screen.py",
         "featurefit/verify.py","judge/featurefit.py","judge/cycle.py","judge/referee.py","judge/home.py",
         "judge/extended.py","interleave/mix.py","featurefit/results/paths.npz","featurefit/results/summary.json")


def pinned():
    return {k:digest(Path(k)) for k in FILES}


def summarize(y,bank,mixed):
    y,bank,mixed = map(np.asarray,(y,bank,mixed))
    check(y.shape==(1600,) and y.dtype.kind in "biuf" and ((y==0)|(y==1)).all(),"Invalid bits")
    check(mixed.ndim==2 and len(mixed)==1600 and mixed.shape[1]>0 and
          bank.shape==(*mixed.shape,16),"Wrong path layout")
    check(all(q.dtype.kind in "iu" and q.min()>=512 and q.max()<=65024
              for q in (bank,mixed)),"Invalid codes")
    q = np.concatenate((bank,mixed[...,None]),axis=-1).astype(np.int64)
    paid = np.where(y[:,None,None],q,65536-q)
    prices = LOSS[paid].transpose(1,2,0)
    return np.array([[[fsum(row[i:j].tolist()) for i,j in WINDOWS] for row in model]
                     for model in prices])


def metrics(cost):
    check(cost.shape==(9,18,17,5) and cost.dtype==np.float64 and
          np.isfinite(cost).all() and (cost>=0).all(),"Invalid prices")
    width = cost[:,:,:16]
    k = width[:,:,:,1].argmin(axis=2)
    best = width[np.arange(9)[:,None],np.arange(18),k]
    return np.stack((width.mean(axis=2),best,cost[:,:,16]),axis=2)/LENGTH


def reversal(savings):
    check(savings.shape==(9,3,5) and np.isfinite(savings).all(),"Invalid paired differences")
    means = np.stack([savings.mean(axis=0)]+
                     [np.delete(savings,w,axis=0).mean(axis=0) for w in range(9)])
    return tuple(bool((means[:,0,i]>0).all() and (means[:,2,i]<0).all()) for i in (0,1))


def contrasts(values):
    foreign = values[:,:8].mean(axis=1)
    return [other-foreign for other in (values[:,16],values[:,17],values[:,8:16].mean(axis=1))]


def reference(a,w,key):
    q = a[key][:,w,1]
    return np.concatenate((q[:8,246],q[:8,248],q[0,243:245]))


def compute(a,engine):
    inputs,info = extended.verify_inputs(screen.OFFSETS)
    doc = json.loads((DEST/"summary.json").read_text())
    check(json.loads(json.dumps(info))==doc["continuation"],"Continuation drift")
    collected,hashes = [],[]
    for w,source in enumerate(inputs):
        start = screen.OFFSETS[1]
        y = screen.bits(source[start:start+200])
        maps = verify.refits(a,w)
        init = np.rint(engine.initial()*4096).astype(np.int16)
        models = np.concatenate((maps[:8],maps[136:144],init[None],maps[135:136]))
        bank = engine.members(y,models)
        q = diagnostic.mix(y,bank)
        check(np.array_equal(diagnostic.hashes(q),reference(a,w,"hashes")) and
              np.array_equal(home.price(y,q),reference(a,w,"costs")),"Mixture drift")
        hashes.append(np.stack([diagnostic.hashes(z) for z in bank.transpose(1,0,2)]))
        collected.append(summarize(y,bank,q))
    return dict(cost=np.stack(collected),members=np.stack(hashes))


def validate(x,a):
    check(set(x)=={"cost","members"},"Unexpected fields")
    v = x["cost"]
    metrics(v)
    check((v>0).all() and (v<=56*LENGTH).all() and
          np.allclose(v[...,1],v[...,2:].sum(axis=-1),atol=1e-9,rtol=0),"Invalid windows")
    h = x["members"]
    check(h.shape==(9,18,16) and h.dtype==np.dtype("S64") and
          np.array_equal(h[:,:8],a["member_tags"][:,:8]),"Member identity drift")
    for w in range(9):
        rows = reference(a,w,"costs")
        q = v[w,:,16]
        check(np.array_equal(q[:,1],rows[:,2]) and np.array_equal(q[:,2],rows[:,0]) and
              np.allclose(q[:,2]+q[:,3],rows[:,1],atol=1e-9,rtol=0),"Price mismatch")


def calculate():
    with lock():
        t,u = time.monotonic(),cpu()
        check(not DOC.exists(),"Already measured")
        files = pinned()
        with np.load(DEST/"paths.npz",allow_pickle=False) as p:
            a = dict(p)
        x = compute(a,direct)
        validate(x,a)
        other = compute(a,featurefit)
        check(all(np.array_equal(x[k],other[k]) for k in x),"Engine mismatch")
        check(files==pinned(),"Changed inputs")
        tmp = PATH.with_suffix(".tmp")
        with tmp.open("wb") as f:
            np.savez_compressed(f,**x)
            f.flush()
            os.fsync(f.fileno())
        tmp.replace(PATH)
        receipt = dict(files=files,sha256=digest(PATH),numpy=np.__version__,engines=2,
                       cpu_s=cpu()-u,elapsed_s=time.monotonic()-t)
        tmp = DOC.with_suffix(".tmp")
        tmp.write_text(json.dumps(receipt,indent=2,allow_nan=False)+"\n")
        tmp.replace(DOC)


def audit():
    d = json.loads(DOC.read_text())
    check(d["files"]==pinned() and d["sha256"]==digest(PATH) and d["engines"]==2 and
          all(0<d[k]<float("inf") for k in ("cpu_s","elapsed_s")),"Invalid receipt")
    with np.load(PATH,allow_pickle=False) as f,np.load(DEST/"paths.npz",allow_pickle=False) as p:
        x = dict(f)
        validate(x,p)
    return d,x["cost"]


def render(d,cost):
    values = metrics(cost)
    first = contrasts(values)[0]
    a,b = reversal(first)
    status = ("missed","passed")
    out = ["# Which predictions improved?","",
           f"Against Random, the reversal test **{status[a]} on the matched interval** and "
           f"**{status[b]} on the full query**. A reversal requires lower average width loss "
           "and higher deployed loss for Feature, including every single destination omission. "
           "Persistence requires both tests. This [post hoc diagnostic](../OBJECTIVE.md) uses "
           "the spent queries. It has no effect on the gate.","",
           "All prices use the actual wire codes. The training analogue averages 16 log losses. "
           "Best fixed width chooses the cheapest complete path per query and map, using the "
           "first in a tie. The original mixture uses only earlier evidence. Its excess over "
           "that fixed width is a comparison to hindsight. A width selected on the full query "
           "need not win within a window. The matched interval reproduces historical scoring "
           "times on different data with quantization and clipping.","",
           "| Map | Bytes | Mean width loss | Best fixed width | Actual mixture | Mixture minus best |",
           "|---|---|---:|---:|---:|---:|"]
    for name,rows in zip(("Feature","Detached","Random","Local"),
                         (values[:,:8],values[:,8:16],values[:,16:17],values[:,17:18]),strict=True):
        for label,(mean,best,mixed) in zip(LABELS,rows.mean(axis=(0,1)).T,strict=True):
            out.append(f"| {name} | {label} | {mean:.7f} | {best:.7f} | {mixed:.7f} | {mixed-best:+.7f} |")
    out.extend(["","## Paired savings in bits per byte","",
                "Positive favors Feature. Treat the eight panel indices equally and use each once. "
                "Use paired, descriptive 95% Student intervals on nine destination means. "
                "The range removes each home from scoring in turn. Shared donors, overlapping "
                "windows and one query per home restrict inference.","",
                "| Feature vs | Bytes | Criterion | Mean | Home 95% | Drop-one range |",
                "|---|---|---|---:|---:|---:|"])
    for name,v in zip(CONTROLS,contrasts(values),strict=True):
        for j,label in enumerate(LABELS):
            for k,method in enumerate(METHODS):
                out.append(f"| {name} | {label} | {method} | {analysis.interval(v[:,k,j])} |")
    out.extend(["","## Matched interval by destination and width","",
                "The three columns compare Feature to Random on bytes 33–128. Each individual "
                "width contributes one sixteenth of its savings to the mean.","",
                "| Home | Mean width loss | Best fixed width | Actual mixture |",
                "|---|---:|---:|---:|"])
    for name,row in zip(HOMES,first[:,:,0],strict=True):
        out.append(f"| {name} | "+" | ".join(f"{k:+.7f}" for k in row)+" |")
    out.extend(["","| Width | Random | Local | Detached |","|---|---:|---:|---:|"])
    width = np.stack(contrasts(cost[:,:,:16,0]/LENGTH[0]),axis=-1).mean(axis=0)
    for k,row in enumerate(width,2):
        out.append(f"| {k} | "+" | ".join(f"{v:+.7f}" for v in row)+" |")
    out.extend(["","## Cost and scope","",
                "Each engine reconstructed 162 maps over nine queries for 4,147,200 width forecasts "
                "and 259,200 final forecasts. Both had to reproduce the original mixture codes by "
                "digest and the three cumulative prices exactly. All 2,592 member digests and all "
                "window totals must agree across engines. No new historical training or native steps. "
                f"The [receipt](objective.json) covers both runs in {d['cpu_s']:.3f} CPU seconds "
                f"and {d['elapsed_s']:.3f} elapsed seconds. [Price archive](objective.npz).",""])
    return "\n".join(out)


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--run",action="store_true")
    if p.parse_args().run:
        calculate()
    report = render(*audit())
    write(DEST/"OBJECTIVE.md",report)
    print(report.splitlines()[2])
