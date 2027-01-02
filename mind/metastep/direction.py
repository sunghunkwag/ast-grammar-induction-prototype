"""Separate the initial direction of each update from its realized savings."""
import argparse
import json
import multiprocessing as mp
from pathlib import Path
import time

import numpy as np

from compare import cpu,digest,lock
from hiring.controls import check
from hiring.run import worker_start
from innovation.report import HOMES
from judge import extended,metastep
from metastep import direct,screen,verify
from renewal.report import write

DEST = screen.DEST
DOC,DATA = DEST/"direction.json",DEST/"direction.npz"
FILES = ("metastep/SCREEN.md","metastep/DIRECTION.md","metastep/direction.py",
         "metastep/direct.py","metastep/verify.py","metastep/screen.py","featurefit/direct.py",
         "judge/metastep.py","judge/featurefit.py","judge/extended.py","judge/novelty.py",
         "tests/test_metastep_direction.py","metastep/results/paths.npz","metastep/results/summary.json")
INDICES = [*range(8),*range(136,152),135,*screen.ROUND]
UNITS = 8/np.log(2)
EPS = 1e-5
GROUPS = (("Step",0,8),("Mean",8,16),("Memoryless",16,24),("Local",24,25),
          *((f"Round {i+1}",25+i,26+i) for i in range(4)))
SOURCES = ((0,1,3),(2,),(4,5,6),(7,))


def pinned():
    return {p:digest(Path(p)) for p in FILES}


def evidence(a):
    """Return the exact transferred parameters, evaluation topology and published wire costs."""
    theta = np.stack([verify.refits(a,w)[INDICES] for w in range(9)])/4096.
    kinds = np.zeros(len(INDICES),dtype=np.int64)
    kinds[16:24] = 2
    q = a["costs"][:8,:,1,:,-1]
    wire = np.concatenate((q[:,:,258].T,q[:,:,260].T,q[:,:,261].T,q[:1,:,255].T,
                           a["trace"][:,screen.ROUND,2]),axis=1)
    return theta,kinds,(q[0,:,267,None]-wire)/200


def evaluate(y,z,kinds):
    """Do not pass the retrospective gradient to any predictor."""
    g,errors,loss,fd = [],[],[],[]
    for kind in (0,2):
        v,d = metastep.objective(y,np.zeros(8),kind=kind)
        u,r = direct.objective(y,np.zeros(8),kind=kind)
        errors.append(max(abs(v-u),float(np.max(np.abs(r-d))))*UNITS)
        g.append(d*UNITS)
        loss.append(v*UNITS)
    check(abs(loss[0]-loss[1])<1.e-12,"Different starting points")
    for j,(kind,t) in enumerate(zip(kinds,z,strict=True)):
        v = metastep.objective(y,t,kind=int(kind))[0]
        u = direct.objective(y,t,kind=int(kind))[0]
        errors.append(abs(v-u)*UNITS)
        loss.append(v*UNITS)
        if j<8:
            l,r = [metastep.objective(y,sign*EPS*t)[0] for sign in (-1,1)]
            fd.append((r-l)*UNITS/(2*EPS))
    return np.array(loss),np.stack(g),np.array(fd),np.array(errors)


def summarize(x,theta,kinds,wire):
    shape = {"loss":(9,31),"gradient":(9,2,8),"numeric":(9,8),"errors":(9,31)}
    check(set(x)==set(shape),"Invalid direction inventory")
    for name,s in shape.items():
        v = x[name]
        check(v.shape==s and v.dtype==np.float64 and np.isfinite(v).all(),"Invalid "+name)
    g,loss = x["gradient"],x["loss"]
    check(theta.shape==(9,29,8) and kinds.shape==(29,) and wire.shape==(9,29)
          and (np.abs(theta)<=2).all() and (loss>=0).all() and np.isfinite(wire).all(),
          "Invalid policy or cost")
    check(np.max(np.abs(loss[:,0]-loss[:,1]))<1e-12 and
          np.abs(g[:,:,7]).max()<1e-12 and np.abs(g[:,1,[2,4,5,6]]).max()<1e-12,
          "Zero-state discrepancy")
    check((x["errors"]>=0).all() and x["errors"].max()<=1e-9,"Independent replay drift")
    contribution = -theta*g[:,kinds//2]
    parts = np.stack([contribution[:,:,idx].sum(axis=2) for idx in SOURCES],axis=-1)
    tangent = contribution.sum(axis=2)
    gap = abs(tangent[:,:8]+x["numeric"])
    check(np.allclose(tangent,parts.sum(axis=-1),rtol=0,atol=1.e-12) and gap.max()<=1.e-6,
          "Directional derivative mismatch")
    ideal = loss[:,:1]-loss[:,2:]
    return np.stack((tangent,ideal,wire,ideal-tangent,wire-ideal),axis=-1),parts,float(gap.max())


def comparisons(rows):
    v = rows.mean(axis=1)
    return np.stack([v.mean(axis=0)]+[np.delete(v,w,axis=0).mean(axis=0) for w in range(9)])


def verdict(rows):
    c = comparisons(rows)
    def sign(col):
        return "positive" if col.min()>0 else "negative" if col.max()<0 else "ambiguous"
    a,b = sign(c[:,0]),sign(c[:,1])
    if a=="positive" and b=="negative":
        return "conversion loss"
    if a=="negative" and b=="positive":
        return "reverse"
    return a+" / "+b


def run():
    with lock():
        start,used = time.monotonic(),cpu()
        check(not DOC.exists(),"Already measured")
        files = pinned()
        with np.load(DEST/"paths.npz",allow_pickle=False) as p:
            theta,kinds,wire = evidence(p)
        sources,info = extended.verify_inputs(screen.OFFSETS)
        check(json.loads(json.dumps(info))==json.loads((DEST/"summary.json").read_text())["continuation"],
              "Changed inputs")
        j = screen.OFFSETS[1]
        jobs = [(screen.bits(buf[j:j+200]),policy,kinds) for buf,policy in zip(sources,theta,strict=True)]
        with mp.get_context("fork").Pool(3,initializer=worker_start) as pool:
            rows = pool.starmap(evaluate,jobs,chunksize=1)
            pool.close()
            pool.join()
        x = {k:np.stack(v) for k,v in zip(("loss","gradient","numeric","errors"),zip(*rows),strict=True)}
        summarize(x,theta,kinds,wire)
        check(files==pinned(),"Inputs changed")
        tmp = DATA.with_suffix(".tmp")
        with tmp.open("wb") as f:
            np.savez_compressed(f,**x)
        tmp.replace(DATA)
        d = dict(files=files,sha256=digest(DATA),cpu_s=cpu()-used,elapsed_s=time.monotonic()-start)
        tmp = DOC.with_suffix(".tmp")
        tmp.write_text(json.dumps(d,indent=2,allow_nan=False)+"\n")
        tmp.replace(DOC)


def render(d,x,rows,parts,error):
    items = [(key,rows[:,i:j]) for key,i,j in GROUPS]+[("Step minus Mean",rows[:,:8]-rows[:,8:16])]
    out = ["# Do historical updates point downhill?","",
           f"The registered classification for Step was **{verdict(rows[:,:8])}**. "
           "The two signs refer to initial and realized ideal savings versus Fixed. "
           "Classification requires agreement across the full mean and each destination omission. "
           "A conversion loss means the update initially pointed toward lower loss but the full "
           "move increased loss. Reverse means the opposite. Ambiguous includes zero.","",
           "This [supplement](../DIRECTION.md) is a retrospective analysis of the same queries. "
           "Every gradient was computed after forecasts were fixed. A derivative from a query "
           "cannot guide any decision. Nothing here can qualify a policy.","",
           "## Savings over Fixed in bits per byte","",
           "The tangent extrapolates the initial gradient by one full fitted vector. "
           "Ideal uses unrounded mixture probabilities. Wire uses the original prices. "
           "The last comparison subtracts paired savings. Positive favors Step. "
           "Counts include each panel once. The chronological fits and Local have one fit per home.","",
           "| Policy | Tangent | Ideal | Wire | Ideal − tangent | Wire − ideal | Positive tangent | Positive ideal | Positive wire | Classification |",
           "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    for label,r in items:
        avg = r.mean(axis=(0,1))
        counts = (r>0).sum(axis=(0,1))
        out.append(f"| {label} | "+" | ".join(f"{v:+.7f}" for v in avg)+" | "+
                   " | ".join(f"{v}/{r[:,:,0].size}" for v in counts[:3])+f" | {verdict(r)} |")
    out.extend(["","## Initial contributions","",
                "These coordinates decompose a derivative only. A zero retention derivative is expected "
                "because at zero coefficients the readout does not use the stored gradient.","",
                "| Policy | Instantaneous | Earlier surprise | Gradient memory | Retention |",
                "|---|---:|---:|---:|---:|"])
    for name,i,j in GROUPS:
        out.append(f"| {name} | "+" | ".join(f"{v:+.7f}" for v in parts[:,i:j].mean(axis=(0,1)))+" |")
    out.extend(["","## Paired uncertainty and sensitivity","",
                "Use descriptive two-sided 95% Student intervals over nine destination means. "
                "Donors overlap and there is only one query per destination. Omission removes one "
                "destination from the summary without refitting.","",
                "| Policy | Measure | Mean | Home 95% | Omission range |",
                "|---|---|---:|---:|---:|"])
    for label,r in items:
        samples = r.mean(axis=1)
        center = samples.mean(axis=0)
        radius = samples.std(axis=0,ddof=1)*2.306004135204166/3
        omissions = comparisons(r)[1:]
        for j,key in enumerate(("Tangent","Ideal","Wire","Ideal − tangent","Wire − ideal")):
            m,e = center[j],radius[j]
            v = omissions[:,j]
            out.append(f"| {label} | {key} | {m:+.7f} | [{m-e:+.7f}, {m+e:+.7f}] "
                       f"| [{v.min():+.7f}, {v.max():+.7f}] |")
    out.extend(["","| Destination | Step tangent | Step ideal | Step wire |",
                "|---|---:|---:|---:|"])
    for name,row in zip(HOMES,rows[:,:8,:3].mean(axis=1),strict=True):
        out.append(f"| {name} | "+" | ".join(f"{v:+.7f}" for v in row)+" |")
    out.extend(["","## Work","",
                f"Each of two engines evaluated 279 complete trajectories. The reverse pass also "
                f"evaluated 144 centered perturbations. This used {702*1600*16:,} forward width "
                f"predictions plus differentiation. Maximum initial gradient or objective discrepancy "
                f"was {x['errors'].max():.4g}. Maximum Step directional derivative discrepancy was "
                f"{error:.4g}. The [receipt](direction.json) covers {d['cpu_s']:.3f} CPU seconds "
                f"and {d['elapsed_s']:.3f} elapsed seconds. [Aggregate archive](direction.npz).",""])
    return "\n".join(out)


def audit():
    d = json.loads(DOC.read_text())
    check(d["files"]==pinned() and d["sha256"]==digest(DATA) and
          all(0<d[k]<float("inf") for k in ("cpu_s","elapsed_s")),"Receipt drift")
    with np.load(DATA,allow_pickle=False) as f,np.load(DEST/"paths.npz",allow_pickle=False) as p:
        x = dict(f)
        return render(d,x,*summarize(x,*evidence(p)))


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run",action="store_true")
    if parser.parse_args().run:
        run()
    text = audit()
    write(DEST/"DIRECTION.md",text)
    print(text.splitlines()[2])
