"""Decompose the registered 13-path per-bit envelope on private checkpoints."""
import argparse
from fractions import Fraction
import json
from math import fsum,log2
from pathlib import Path
import signal
import time

import numpy as np

from compare import cpu,digest,lock
from hiring.controls import check
from hiring.run import interrupt
from judge import extended,home
from pulse import capacity,pairing,screen,verify
from pulse.report import row
from renewal.report import write


OUT = screen.DEST/"attribution.json"
FILES = ("pulse/ATTRIBUTION.md","pulse/attribution.py","tests/test_pulse_attribution.py",
         "pulse/results/pairing.json",*pairing.FILES)
NAMES = ("Private","Add Local","Add Pulse","Add interventions")
MENUS = (slice(1,7),slice(0,7),slice(0,8),slice(0,13))
S = capacity.SCALE


def price(y,paths):
    check(paths.shape==(len(y),13) and len(y)>0 and np.isin(y,[0,1]).all()
          and (paths>=1024).all() and (paths<=64512).all(),"Wire paths")
    costs,penalties = [],[]
    for menu in MENUS:
        q = paths[:,menu].astype(np.int64)
        upper = q.max(axis=1)
        other = 65536-q.min(axis=1)
        denom = upper+other
        norm = (65536*upper+denom//2)//denom
        best = np.where(y,upper,other)
        normalized = np.where(y,norm,65536-norm)
        units = capacity.prices(np.stack((best,normalized))).astype(object).sum(axis=1)
        # Direct calculation using only the realized and opposite outcome codes.
        u = v = 0
        penalty = []
        for bit,options in zip(y.tolist(),q.tolist(),strict=True):
            actual = options if bit else [65536-z for z in options]
            hi,lo = max(actual),min(actual)
            total = 65536+hi-lo
            p,r = divmod(hi*65536,total)
            p += int(2*r>total or (2*r==total and bit))
            u += int(home.LOSS[hi]*S)
            v += int(home.LOSS[p]*S)
            penalty.append(log2(total)-16)
        check(units.tolist()==[u,v],"Independent price")
        costs.append([divmod(x,S) for x in units])
        penalties.append(fsum(penalty))
    return np.array(costs,np.int64),np.array(penalties,np.float64)


def inspect(y,w,d,a):
    name = f"fragment-{w}-1"
    key = [[home.version(d["files"]),screen.sha(a["training"],"<i8")],name,screen.sha(y,"u1")]
    extra = screen.checkpoint(screen.ROOT/(name+".npz"),key,None)["extra"]
    for i,q in enumerate(extra):
        verify.same(screen.tags(q),a["hashes"][i,w,1,377:],"Paired paths")
    totals,fees = zip(*(price(y,q) for q in extra),strict=True)
    return dict(cost=np.stack(totals),penalty=np.stack(fees))


def analyze(data,a,paired):
    c,p = data["cost"],data["penalty"]
    check(set(data)=={"cost","penalty"} and c.shape==(9,8,4,2,2) and p.shape==(9,8,4)
          and c.dtype==np.int64 and p.dtype==np.float64 and
          (c>=0).all() and (c[...,0]<=9600).all() and (c[...,1]<S).all()
          and (p>=0).all() and (p<1600).all(),"Invalid menu records")
    verify.same(c[:,:,3,0],np.array(paired["cells"]["floors"])[:,:,5],"Full menu")
    amounts = c[...,0].astype(object)*S+c[...,1].astype(object)
    # Normalized probability lies between the two endpoints, both at least 1/64.
    diff = (amounts[:,:,:,1]-amounts[:,:,:,0]).astype(float)/S
    check((np.diff(amounts[:,:,:,0],axis=2)<=0).all() and (diff>=0).all() and
          (np.abs(diff-p)<=1600*log2(2048/2047)+1e-8).all(),"Normalization penalty")
    costs,gains = [],[]
    for w in range(9):
        paid = Fraction()
        saved = [Fraction()]*8
        for i in range(16):
            prices = a["costs"][i,w,1,:,2]
            paid += Fraction(prices[0])+capacity.CHARGE
            best = Fraction(min(prices[:377]))
            for j,x in enumerate(amounts[w,i%8].flat):
                lower = Fraction(x,S)-capacity.ALLOWANCE
                if j%2==0:
                    check(lower<=min(prices[377:390][MENUS[j//2]]),"Excess hindsight price")
                saved[j] += max(Fraction(),best-lower)
        costs.append(paid)
        gains.append(saved)
    rates = []
    for drop in (None,*range(9)):
        keep = [w for w in range(9) if w!=drop]
        rates.append([float(100*sum(gains[w][j] for w in keep)/sum(costs[w] for w in keep))
                      for j in range(8)])
    verify.same(np.array(rates)[:,6],np.array(paired["analysis"]["savings"])[:,5],"Full savings")
    return dict(rates=rates,penalty=(p.mean(axis=(0,1))/200).tolist(),
                measured=(diff.mean(axis=(0,1))/200).tolist())


def pins():
    return {p:digest(Path(p)) for p in FILES}


def run():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        check(not OUT.exists(),"Attribution complete")
        start,used = time.monotonic(),cpu()
        files = pins()
        d,a = verify.audit()
        paired = pairing.audit()
        data,_ = extended.verify_inputs(screen.OFFSETS)
        rows = []
        for w,buf in enumerate(data):
            y = np.unpackbits(np.frombuffer(buf[18225:18425],dtype=np.uint8),bitorder="big")
            key = [home.version(files),w,screen.sha(y,"u1")]
            rows.append(screen.checkpoint(screen.ROOT/f"attribution-{w}.npz",key,lambda:inspect(y,w,d,a)))
        cells = home.stack(rows)
        answer = analyze(cells,a,paired)
        doc = dict(files=files,cells={k:v.tolist() for k,v in cells.items()},analysis=answer,
                   elapsed_s=time.monotonic()-start,cpu_s=cpu()-used)
        check(files==pins(),"Modified attribution inputs")
        tmp = OUT.with_suffix(".tmp")
        tmp.write_text(json.dumps(doc,separators=(",",":"),allow_nan=False)+"\n")
        tmp.replace(OUT)
        return doc


def audit():
    doc = json.loads(OUT.read_text())
    _,a = verify.audit()
    paired = pairing.audit()
    z = {k:np.array(v) for k,v in doc["cells"].items()}
    check(doc["files"]==pins() and doc["analysis"]==analyze(z,a,paired)
          and 0<doc["cpu_s"]<np.inf and 0<doc["elapsed_s"]<np.inf,"Attribution receipt mismatch")
    return doc


def render(doc):
    d = doc["analysis"]
    r = np.array(d["rates"])
    table = ["# Does the answer-aware gain require transfer?","",
             f"Private paths alone gave **{r[0,0]:.6f}%** charged room with access to every answer. "
             f"Adding Pulse after Local contributed **{r[0,4]-r[0,2]:.6f} percentage points**. "
             f"Normalizing the two maxima for the full menu left **{r[0,7]:.6f}%**. "
             "This [post hoc diagnostic](../ATTRIBUTION.md) cannot qualify a learner.","",
             row("Cumulative menu","With answers","Added points","Normalized","Log penalty","Measured penalty"),
             row("---",*(["---:"]*5))]
    for j,name in enumerate(NAMES):
        table.append(row(name,f"{r[0,2*j]:.7f}%",f"{r[0,2*j]-r[0,2*j-2]:+.7f}" if j else "—",
                         f"{r[0,2*j+1]:.7f}%",f"{d['penalty'][j]:.7f}",f"{d['measured'][j]:.7f}"))
    table += ["","Private includes Replay, Fixed, Scratch, Tied, Level and Blend. Local adds the "
              "destination's earlier training. Pulse adds the paired foreign fit. The five "
              "interventions complete the 13-path menu. Each answer-aware price uses the maximum "
              "probability of the observed outcome at each tick. A larger menu can increase this "
              "quantity simply by offering more extreme forecasts.","",
              "The two outcome maxima usually sum to more than one. Dividing by that sum costs "
              "its base-two logarithm in bits before wire rounding. The last two columns compare "
              "this penalty and the realized increase in raw bits per byte before fallback. "
              "Normalization is one admissible forecast and gives no ceiling on causal mixing.","",
              "## Charged savings after each omission","",
              "Each pair shows the answer-aware and normalized results in percent with free "
              "whole-query fallback to the best of 377 earlier alternatives.","",
              row("Omitted",*NAMES),row("---",*(["---:"]*4))]
    for label,z in zip(("None",*capacity.HOMES),r,strict=True):
        table.append(row(label,*[f"{u:.6f} / {v:.6f}" for u,v in z.reshape(-1,2)]))
    table += ["","The [receipt](attribution.json) stores 576 price sums as integer bits plus "
              "remainders at 2⁻⁴⁹ precision and 288 log penalties. Two calculations checked "
              "460,800 menu ticks each. The full answer-aware prices match [the earlier bounds]"
              "(PAIRING.md). Private recomputation needs the corresponding query receipts. "
              f"This check took {doc['cpu_s']:.3f} CPU seconds over {doc['elapsed_s']:.3f} elapsed seconds.",""]
    return "\n".join(table)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run",action="store_true")
    d = run() if parser.parse_args().run else audit()
    write(screen.DEST/"ATTRIBUTION.md",render(d))
    print(d["analysis"])
