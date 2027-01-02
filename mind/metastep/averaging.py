"""Measure how much of a history contrast survives averaging forecasts."""
import argparse
import json
from pathlib import Path
import time

import numpy as np

from compare import cpu,digest,lock
from hiring.controls import check
from merging.order import DEN,METRICS,UNIT,objectives,schedules
from metastep import blend,screen
from renewal.report import write

DEST = screen.DEST
DOC = DEST/"averaging.json"
FILES = ("metastep/AVERAGING.md","metastep/averaging.py","metastep/blend.py",
         "tests/test_metastep_averaging.py","metastep/screen.py","merging/order.py",
         "metastep/results/blend.json","metastep/results/blend.npz",
         "metastep/results/order.json","metastep/results/paths.npz")


def pinned():
    return {k:digest(Path(k)) for k in FILES}


def prices(trace,values):
    """Return exact costs on the common price grid times 12 for the Draw average."""
    orders = schedules()
    lookup = {p:i for i,p in enumerate(blend.collections())}
    check(len(lookup)==763 and orders.shape==(2520,4) and list(orders[0])==[3,12,48,192],
          "Pairing inventory")
    select = np.array([[lookup[tuple(sorted(r[:k]))] for k in range(1,5)] for r in orders])
    check(len(np.unique(select))==763,"Some collections never used")
    ix = np.zeros(256,dtype=int)
    ix[list(screen.SUBSETS)] = np.arange(136)
    p = objectives(trace)
    b = objectives(values)
    check(p.shape==(3,9,136) and b.shape==(3,9,763),"Price shape")
    cumulative = np.bitwise_or.accumulate(orders,axis=1)
    param = 12*p[:,:,ix[cumulative]]
    forecast = 12*b[:,:,select]
    draw = np.cumsum(p[:,:,ix[orders]],axis=-1)*[12,6,4,3]
    check((param[:,:,:,0]==forecast[:,:,:,0]).all() and
          (param[:,:,:,0]==draw[:,:,:,0]).all(),"Unequal first round")
    check((np.diff(draw.sum(axis=2),axis=-1)==0).all(),"Draw symmetry violated")
    return param,forecast,draw


def gains(x):
    return x[...,:-1]-x[...,1:]


def counts(x):
    d = gains(x)
    positive = (d>0).all(axis=-1)
    sustained = positive & (d[:,1:]>=d[:,:2]).all(axis=1)
    return [int(positive.sum()),int(sustained.sum()),int(positive[0]),int(sustained[0])]


def sensitivity(x):
    total = x.sum(axis=0)
    c = counts(total)
    drop = np.array([counts(total-v) for v in x])
    return dict(count=c,low=drop.min(axis=0).tolist(),high=drop.max(axis=0).tolist(),
                omissions=drop[:,2:].sum(axis=0).tolist())


def interval(v):
    check(v.shape==(9,) and np.isfinite(v).all(),"Invalid destination contrast")
    center = v.mean()
    radius = v.std(ddof=1)*2.306004135204166/3
    drop = (v.sum()-v)/8
    return [float(z) for z in (center,center-radius,center+radius,drop.min(),drop.max())]


def summarize(p,b,d,den):
    # Dimensions are home, schedule, round. Keep sums exact through subtraction.
    answer = {}
    for key in ("Chronological","All orders"):
        factor = den*12*UNIT*(1 if key=="Chronological" else p.shape[1])
        def reduce(x):
            return x[:,0] if key=="Chronological" else x.sum(axis=1)
        a,f,r = (reduce(z) for z in (p,b,d))
        effects = (gains(r),-gains(r-f),-gains(f-a))
        check((sum(effects)==gains(a)).all(),"Decomposition failed")
        def scale(x):
            return np.asarray(x,dtype=float)/float(factor)
        def signs(x):
            s = x.sum()
            return [bool((s-x>0).all() and s>0),bool((s-x<0).all() and s<0)]
        answer[key] = dict(curves=[scale(v).mean(axis=0).tolist() for v in (a,f,r)],
                           terms=[[interval(scale(x[:,j])) for x in (*effects,gains(a))]
                                  for j in range(3)],
                           advantage=[interval(scale(v)) for v in (f-a).T],
                           passes=signs((f-a)[:,-1]))
    # A lower value of Parameter minus Blend means Parameter saved more.
    answer["counts"] = [sensitivity(x) for x in (p,b,p-b)]
    return answer


def analyze(trace,values,reference):
    p,b,d = prices(trace,values)
    rows = [summarize(*parts) for parts in zip(p,b,d,DEN,strict=True)]
    for row,base in zip(rows,reference,strict=True):
        check(row["counts"][0]["count"][:2]==[base["positive"],base["nonshrinking"]]
              and np.allclose(row["Chronological"]["curves"][0],base["original"],atol=1e-12,rtol=0)
              and np.allclose(row["All orders"]["curves"][0],base["mean"],atol=1e-12,rtol=0),
              "Independent order check failed")
    return rows


def calculation():
    _,a,v = blend.audit()
    reference = json.loads((DEST/"order.json").read_text())["analysis"]["scores"]
    return analyze(a["trace"],v,reference)


def render(doc):
    rows = doc["analysis"]
    modes = ("Chronological","All orders")
    pass_test = np.array([r[key]["passes"] for r in rows for key in modes]).all(axis=0)
    winner = "Parameter" if pass_test[0] else "Blend" if pass_test[1] else "Neither method"
    out = ["# Is there a benefit beyond combining earlier forecasts?","",
           f"**{winner} met the robust advantage criterion.** This [post hoc comparison](../AVERAGING.md) "
           "keeps the same queries and observations. It requires lower final loss across all three "
           "metrics for the original order and the all-order average, including every omission.","",
           "Each pair represents two historical segments from every donor. Parameter averages the "
           "underlying learned coefficients once, then updates a single bank of readouts. Blend "
           "averages the predictions of separate pair policies at each tick. Draw gives the expected "
           "loss of committing uniformly to a single pair from the experience collected so far. "
           "All three coincide in round one.","","## Raw loss in bits per byte","",
           "| Measure | Order | Method | R1 | R2 | R3 | R4 |","|---|---|---|---:|---:|---:|---:|"]
    labels = ("Parameter","Blend","Draw")
    for name,row in zip(METRICS,rows,strict=True):
        for mode in modes:
            for method,values in zip(labels,row[mode]["curves"],strict=True):
                out.append(f"| {name} | {mode} | {method} | "+" | ".join(f"{v:.8f}" for v in values)+" |")
    out.extend(["","## Sensitivity to ordering","",
                "Count orders with three strictly positive gains, then those also requiring "
                "nonshrinking gains. Brackets omit each destination once. The last two columns "
                "count omissions retaining each pattern in the original chronology. For the paired "
                "difference a gain means an increase in Blend loss minus Parameter loss.","",
                "| Measure | Method | Positive | Sustained | Original positive | Original sustained | "
                "Positive / 9 | Sustained / 9 |","|---|---|---:|---:|---|---|---:|---:|"])
    for name,row in zip(METRICS,rows,strict=True):
        for method,r in zip(("Parameter","Blend","Difference"),row["counts"],strict=True):
            total = [f"{n:,} [{lo:,}, {hi:,}]" for n,lo,hi in zip(r["count"],r["low"],r["high"],strict=True)]
            labels = [("yes" if n else "no") for n in r["count"][2:]]
            out.append(f"| {name} | {method} | "+" | ".join(total[:2]+labels+list(map(str,r["omissions"])))+" |")
    out.extend(["","## Where the gains came from","",
                "Each transition is Draw's decrease plus the increase in Draw minus Blend and "
                "the increase in Blend minus Parameter. Their sum equals the Parameter gain before "
                "display rounding. By symmetry the first contribution averages to zero over all "
                "orders. Intervals are paired 95% Student summaries across nine destinations. "
                "The range omits one destination at a time. Donor sets overlap. Neither "
                "averaging nor reordering adds independent replicates.","",
                "| Measure | Order | Change | Term | Mean | Home 95% | Omit one |",
                "|---|---|---|---|---:|---:|---:|"])
    def cell(v):
        a,b,c,d,e = v
        return f"{a:+.8f} | [{b:+.8f}, {c:+.8f}] | [{d:+.8f}, {e:+.8f}]"
    for name,row in zip(METRICS,rows,strict=True):
        for mode in modes:
            for j,items in enumerate(row[mode]["terms"],1):
                for label,v in zip(("Component quality","Blending","Policy averaging","Total"),items,strict=True):
                    out.append(f"| {name} | {mode} | {j} → {j+1} | {label} | {cell(v)} |")
    out.extend(["","## Parameter savings over Blend","",
                "| Measure | Order | Round | Mean | Home 95% | Omit one |","|---|---|---|---:|---:|---:|"])
    for name,row in zip(METRICS,rows,strict=True):
        for mode in modes:
            for j,v in enumerate(row[mode]["advantage"],1):
                out.append(f"| {name} | {mode} | {j} | {cell(v)} |")
    out.extend(["","## Work","",
                "The [price receipt](blend.json) covers two reconstructions of 28 pair paths "
                "per home. Each uses 6,451,200 width updates, then prices 763 distinct collections "
                "per home. At round four Blend requires four policies, 64 coefficient bytes and "
                "131,328 private state bytes plus four width mixtures, versus 16 and 32,832 bytes "
                "for Parameter. This is a comparison at matched historical exposure with different "
                "inference costs. No more history was fitted and no extra native steps were used.","",
                f"The [order calculation](averaging.json) took {doc['cpu_s']:.3f} CPU seconds and "
                f"{doc['elapsed_s']:.3f} elapsed seconds. It reuses [aggregate prices](blend.npz) "
                "and checks the original [order analysis](ORDER.md) independently.",""])
    return "\n".join(out)


def run():
    with lock():
        start,used = time.monotonic(),cpu()
        check(not DOC.exists(),"Already complete")
        files = pinned()
        analysis = calculation()
        check(files==pinned(),"Changed sources")
        doc = dict(files=files,analysis=analysis,cpu_s=cpu()-used,elapsed_s=time.monotonic()-start)
        tmp = DOC.with_suffix(".tmp")
        tmp.write_text(json.dumps(doc,indent=2,allow_nan=False)+"\n")
        tmp.replace(DOC)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run",action="store_true")
    if parser.parse_args().run:
        run()
    doc = json.loads(DOC.read_text())
    check(doc["files"]==pinned() and all(0<doc[k]<float("inf") for k in ("cpu_s","elapsed_s"))
          and doc["analysis"]==calculation(),"Different analysis")
    text = render(doc)
    write(DEST/"AVERAGING.md",text)
    print(text.splitlines()[2])
