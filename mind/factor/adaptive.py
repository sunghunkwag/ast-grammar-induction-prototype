"""Post hoc limits on changing graph structure after every complete group."""
import argparse
from fractions import Fraction as F
import json
from math import prod
from pathlib import Path
import signal
import time

import numpy as np

from compare import cpu,digest,lock
from factor import capacity,diagnostic,product,screen,verify
from hiring.controls import check
from hiring.run import interrupt
from judge import extended,home,factor as net
from renewal.report import write

OUT = screen.DEST/"adaptive.json"
FILES = ("factor/SCREEN.md","factor/DIAGNOSTIC.md","factor/ADAPTIVE.md",
         "factor/adaptive.py","factor/product.py","factor/diagnostic.py",
         "factor/direct.py","factor/screen.py","factor/verify.py","factor/score.py",
         "factor/capacity.py","factor/results/summary.json","factor/results/paths.npz",
         "factor/results/diagnostic.json","judge/factor.py","judge/extended.py","judge/cycle.py",
         "compare.py","influence/screen.py","renewal/report.py","tests/test_factor_adaptive.py",
         "tests/test_factor_product.py")


def maximum(y,w):
    """Optimize exact products by removing a sink and choosing its two or fewer parents."""
    n = len(y)//w
    _,z,ids = net._groups(y[:n*w].astype(np.int64),w)
    table = net._tables(z,ids,w)
    masks,_,slots,_ = net._layout(w)
    prob = table[np.arange(n)[:,None],np.arange(masks.size),slots[:,ids].T]
    p = prob.reshape(n,*masks.shape)
    costs = np.where(z[:,:,None],p,64-p).transpose(1,2,0)
    mass = np.ones((1<<w,n),np.int64)
    for sets,rem,i,k in net._layers(w,"factor"):
        mass[sets] = (mass[rem]*costs[i,k]).max(axis=1)
    return mass[-1]


def floors(maxima,w):
    check(2<=w<=8 and maxima.ndim==1 and 1<=len(maxima)<=1600//w and
          maxima.dtype==np.int64 and ((maxima>=1)&(maxima<=63**w)).all(),"Invalid assignment mass")
    n = len(maxima)
    ideal = prod(map(int,maxima))
    # W <= (1+2^-16)^(w-1) (P+2^-16), with denominator 2^(22w).
    wire = 65537**((w-1)*n)*prod((int(k)<<16)+(1<<(6*w)) for k in maxima)
    return 6*w*n-(ideal-1).bit_length(),22*w*n-(wire-1).bit_length()


def measure(y):
    prices,tags = [],[]
    for w in range(2,9):
        maxima = maximum(y,w)
        verify.same(maxima,product.maximum(y,w),"Exact best group products")
        pair = floors(maxima,w)
        verify.same(pair,product.floors(maxima,w),"Group price bounds")
        prices.append(pair)
        tags.append(screen.sha(maxima,"<i8"))
    return dict(prices=np.array(prices,np.int64),tags=np.array(tags,dtype="S64"))


def adjusted(raw):
    price = F(int(raw))
    slack = F(1600,32768)+F(1,10**6)
    return F(15,16)*price-slack,F(77,80)*price-slack


def analyze(price,a,b):
    check(price.shape==(9,7,2) and price.dtype==np.int64 and
          (price>0).all() and (price[:,:,0]>=price[:,:,1]).all(),"Invalid adaptive prices")
    complete = (1600//np.arange(2,9))*np.arange(2,9)
    floor = b[:,:,2]
    # Each optimal exact price is in [floor/4096, (floor+complete)/4096).
    check(((price[:,:,0]+1)*4096>floor).all() and
          (price[:,:,0]*4096<floor+complete).all(),"Inconsistent ideal optima")
    p = price.min(axis=1)
    bounds = [[F(int(ideal)),*adjusted(wire)] for ideal,wire in p]
    q = a["costs"][:,:,1,:338,2]
    refs = q.min(axis=2)
    deployed = np.minimum(a["trace"][:,:135,2].min(axis=1),a["costs"][0,:,1,339,2])
    check(all(row[1]<=actual for row,actual in zip(bounds,deployed,strict=True)),
          "Violated by an issued path")
    rates,below = [],[]
    for omit in (-1,*range(9)):
        indices = [w for w in range(9) if w!=omit]
        paid = sum(F(float(x))+capacity.CHARGE for x in q[:,indices,0].ravel())
        gain = [sum(max(0,F(float(x))-bounds[w][k]) for w in indices for x in refs[:,w])
                for k in range(3)]
        rates.append([float(100*g/paid) for g in gain])
        below.append([bool(50*g<paid) for g in gain])
    return dict(rates=rates,below=below)


def pins():
    return {n:digest(Path(n)) for n in FILES}


def run():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        check(not OUT.exists(),"Adaptive receipt already exists")
        start,used = time.monotonic(),cpu()
        files = pins()
        prior,a = diagnostic.audit()
        data,_ = extended.verify_inputs(screen.OFFSETS)
        rows = []
        for w,buf in enumerate(data):
            y = np.unpackbits(np.frombuffer(buf[18225:18425],dtype=np.uint8),bitorder="big")
            key = [home.version(files),w,screen.sha(y,"u1")]
            rows.append(screen.checkpoint(screen.ROOT/f"free-{w}.npz",key,lambda:measure(y)))
            print("Checked unrestricted group choices",w+1,flush=True)
        out = home.stack(rows)
        obs = analyze(out["prices"],a,np.array(prior["cells"]["bounds"]))
        doc = dict(files=files,prices=out["prices"].tolist(),tags=out["tags"].astype(str).tolist(),
                   analysis=obs,cpu_s=cpu()-used,elapsed_s=time.monotonic()-start)
        check(files==pins(),"Changed analysis inputs")
        tmp = OUT.with_suffix(".tmp")
        tmp.write_text(json.dumps(doc,separators=(",",":"),allow_nan=False)+"\n")
        tmp.replace(OUT)
        return doc


def audit():
    d = json.loads(OUT.read_text())
    prior,a = diagnostic.audit()
    check(d["files"]==pins() and np.array(d["tags"]).shape==(9,7)
          and all(len(t)==64 for row in d["tags"] for t in row)
          and d["analysis"]==analyze(np.array(d["prices"]),a,np.array(prior["cells"]["bounds"]))
          and all(0<d[k]<np.inf for k in ("cpu_s","elapsed_s")),"Adaptive receipt drift")
    return d


def render(d):
    obs = d["analysis"]
    passed = obs["below"][0][1]
    out = ["# What if the graph can change at every group?","",
           "The [post hoc extension](../ADAPTIVE.md) gives the judge every answer and lets it "
           "choose a separate graph for each complete group at each width. It retains all private "
           "conditional counts across changes. Each graph stays fixed within its group.","",
           f"The wire upper bound is **{obs['rates'][0][1]:.8f}%** of the original charge. "+
           ("Even this relaxation falls short of 2% on the pooled sample." if passed else
            "This upper limit cannot rule out 2% on the pooled sample.")+
           " No new learner is evaluated. These limits do not cover different counts, group "
           "alignment, within-group changes or arbitrary mixture updates.","",
           "## Upper limits on charged savings","",
           "Each visit has free fallback to the best of the original 338 paths. The ideal column "
           "ignores both stages of wire rounding. The primary column allows one wire unit of final "
           "error from the exact posterior, as checked on the actual paths. The nearest column "
           "requires exact nearest rounding and is only a sensitivity calculation. Width priors "
           "can vary by query but stay fixed before the likelihood updates.","",
           "| Omission | Ideal % | One unit % | Nearest % | One unit below 2% | Nearest below 2% |",
           "|---|---:|---:|---:|---|---|"]
    for i,label in enumerate(("None",*capacity.HOMES)):
        row = [f"{r:.8f}" for r in obs["rates"][i]]
        row.extend("yes" if x else "no" for x in obs["below"][i][1:])
        out.append("| "+label+" | "+" | ".join(row)+" |")
    out.extend(["","## Price floors in bits","",
                "For each width the first number is the ideal lower price and the second allows "
                "width rounding. Both round down to whole bits after multiplying every complete "
                "group likelihood. The last column includes the primary final rounding correction. "
                "Tails are free.","",
                "| Home | 2 | 3 | 4 | 5 | 6 | 7 | 8 | Mixed |","|---|"+"---:|"*8])
    for name,row in zip(capacity.HOMES,d["prices"],strict=True):
        out.append("| "+name+" | "+" | ".join(f"{a} / {b}" for a,b in row)+
                   f" | {float(adjusted(min(b for a,b in row))[0]):.5f} |")
    out.extend(["","## Checks","",
                "Two optimizers agreed on all 24,723 group maxima and all 126 price floors. "
                "The ideal results also agree within the explicit rounding intervals from "
                "[the earlier bound](DIAGNOSTIC.md). Every primary lower price was checked "
                "against Replay and all 135 foreign paths. The [receipt](adaptive.json) "
                "contains aggregate prices and digests. Private observations are required "
                f"to recompute the maxima. Both calculations together used {d['cpu_s']:.3f} "
                f"CPU seconds in {d['elapsed_s']:.3f} elapsed seconds including input checks.",""])
    return "\n".join(out)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run",action="store_true")
    doc = run() if parser.parse_args().run else audit()
    write(screen.DEST/"ADAPTIVE.md",render(doc))
    print("Adaptive upper limits",doc["analysis"]["rates"][0])
