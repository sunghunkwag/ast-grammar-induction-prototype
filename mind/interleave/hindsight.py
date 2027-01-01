"""Estimate one-step hindsight savings under the registered causal forecasts."""
from fractions import Fraction
import json
from math import fsum
from pathlib import Path
import signal
import time

import numpy as np

from compare import cpu,digest,lock
from hiring.controls import check
from hiring.run import interrupt
from innovation.report import HOMES,interval
from innovation.score import group
from innovation.screen import sha
from interleave import mix,screen,verify
from judge import home
from judge.cycle import LOSS
from predictive.screen import streams
from renewal.report import write

DEST = screen.DEST
OUTPUT = DEST/"hindsight.json"
FILES = ("interleave/HINDSIGHT.md","interleave/hindsight.py","tests/test_interleave_hindsight.py",
         "interleave/verify.py","interleave/results/summary.json","interleave/results/paths.npz",
         "interleave/SCREEN.md","interleave/screen.py","interleave/mix.py","judge/interleave.py",
         "judge/home.py","judge/cycle.py","judge/referee.py","innovation/score.py",
         "innovation/screen.py","predictive/screen.py")
PREFIX = (25,100,200)
METRICS = ("Expected","Realized","Difference")
METHODS = ("Private","Adapt")
# Shared, Split, Private, the 25 grid paths, bitwise hindsight and Adapt.
COLS = [11,13,19,*range(35,85,2),85,21]


def work():
    ticks = 9*1600
    return dict(native_steps=0,queries=9,training_steps=0,channel_codes=ticks*224,
                mode_terms=ticks*192,switch_codes=ticks*25,posterior_terms=ticks*9*25,
                priced_paths=9*37,wire_prices=ticks*37,hash_checks=16*9*len(COLS),
                prefix_checks=16*9*len(COLS)*3,identities=ticks*9)


def moments(y,q,shared,split):
    """Columns of q contain causal wire codes for Private and each Adapt panel."""
    shared,split,q = [np.asarray(x) for x in (shared,split,q)]
    check(q.ndim==2 and q.shape[1]>0 and shared.shape==split.shape==(len(q),),
          "Invalid forecast dimensions")
    for x in (shared,split,q):
        check(x.dtype.kind in "iu" and np.all((x>=1)&(x<=65535)),"Invalid wire code")
    shared,split,q = [x.astype(np.int64,copy=False) for x in (shared,split,q)]
    lo,hi = np.minimum(shared,split)[:,None],np.maximum(shared,split)[:,None]
    check(np.all((q>=lo)&(q<=hi)),"Causal mixture outside its endpoints")
    # These quantities require predictions only, with no use of the answer.
    s1 = LOSS[q]-LOSS[hi]
    s0 = LOSS[65536-q]-LOSS[65536-lo]
    p = q/65536.
    expected = p*s1+(1-p)*s0
    variance = p*(1-p)*(s1-s0)**2
    y = np.asarray(y)
    check(y.shape==(len(q),) and np.all((y==0)|(y==1)),"Bad disclosure")
    realized = np.where(y[:,None],s1,s0)
    residual = (y[:,None]-p)*(s1-s0)
    check(np.allclose(realized-expected,residual,rtol=0,atol=1e-13),"Conditional identity failed")
    return expected,realized,variance


def replay_one(y,priors,tags,prices):
    check(priors.shape==(16,25) and np.array_equal(priors[:8],priors[8:]),"Unpaired priors")
    _,shared,split,grid = screen.heads(y,False)
    q = np.column_stack([mix.mixture(y,grid)]+[mix.mixture(y,grid,b) for b in priors[:8]])
    expected,realized,variance = moments(y,q,shared,split)
    ideal = np.where(y,np.maximum(shared,split),np.minimum(shared,split))
    paths = np.column_stack((shared,split,q[:,0],grid,ideal,q[:,1:]))
    codes = np.array([sha(path,"<u2").encode() for path in paths.T])
    costs = home.price(y,paths)
    select = [list(range(29))+[29+i%8] for i in range(16)]
    check(np.array_equal(codes[select],tags),"Original trajectory digest mismatch")
    check(np.array_equal(costs[select],prices),"Original prefix costs changed")
    sums = np.array([[[fsum(col[:8*k].tolist()) for k in PREFIX] for col in arr.T]
                     for arr in (expected,realized,variance)])
    check(np.allclose(sums[1],costs[[2,*range(29,37)]]-costs[28],rtol=0,atol=1e-10),
          "Realized savings disagree with prices")
    return sums[[0,2]]


def replay(a):
    rows = []
    offset = screen.OFFSETS[1]
    for w,data in enumerate(streams()):
        bits = np.unpackbits(np.frombuffer(data[offset:offset+200],dtype=np.uint8))
        rows.append(replay_one(bits,a["weights"][:,w,1,0],
                    a["hashes"][:,w,1][:,COLS],a["costs"][:,w,1][:,COLS]))
    return np.stack(rows).tolist()


def coverage(expected,realized):
    """Exact threshold comparison on saved full-query binary64 totals."""
    e,r = (sum(map(Fraction,np.asarray(x).ravel().tolist())) for x in (expected,realized))
    return dict(share_pct=float(100*e/r) if r>0 else None,passed=bool(r>0 and 5*e>=4*r))


def describe(values):
    seeds = values.mean(axis=1).tolist()
    houses = values.mean(axis=0)
    omit = (houses.sum()-houses)/8
    return dict(mean=fsum(seeds)/16,panel=group(seeds),homes=houses.tolist(),
                omit=[float(omit.min()),float(omit.max())])


def analyze(record,original,paid):
    data = np.asarray(record,dtype=np.float64)
    check(data.shape==(9,2,9,3) and np.all(np.isfinite(data)),"Malformed hindsight record")
    sizes = np.diff([0,*PREFIX])*8
    changes = np.diff(data,axis=-1,prepend=0.)
    check(np.all(changes>=0) and np.all(changes[:,0]<=16*sizes) and
          np.all(changes[:,1]<=64*sizes),"Invalid conditional totals")
    check(original.shape==(16,9,87,3) and np.isfinite(paid) and paid>0,"Bad primary record")
    result = {}
    for method,col,panels in (("Private",19,np.zeros(16,dtype=int)),("Adapt",21,1+np.arange(16)%8)):
        expected,variance = [data[:,k][:,panels].transpose(1,0,2) for k in (0,1)]
        realized = original[:,:,col]-original[:,:,85]
        check(np.all(realized>=-1e-10) and np.array_equal(realized[:8],realized[8:]),
              "Inconsistent saved comparison")
        values = (expected,realized,realized-expected)
        prefixes = [[describe(v[:,:,j]/n) for v in values] for j,n in enumerate(PREFIX)]
        full = [fsum(v[:,:,2].ravel().tolist()) for v in values]
        summaries = [coverage(expected[:,:,2],realized[:,:,2])]
        for w in range(9):
            summaries.append(coverage(np.delete(expected[:,:,2],w,axis=1),
                                      np.delete(realized[:,:,2],w,axis=1)))
        result[method] = dict(prefixes=prefixes,full_bits=full,paid_pct=[100*x/paid for x in full],
                              variance=variance[:1 if method=="Private" else 8,:,2].T.tolist(),
                              coverage=summaries)
    result["substantial"] = all(row["passed"] for row in result["Private"]["coverage"])
    return result


def render(doc):
    result = doc["results"]
    verdict = "met" if result["substantial"] else "missed"
    out = ["# What would answer access alone save?","",
           f"The [registered diagnostic](../HINDSIGHT.md) **{verdict} the 80% criterion** for Private. It requires a positive realized saving and expected savings of at least 80% of it, overall and after dropping each home. Adapt is a sensitivity check. The diagnostic followed the [primary results](RESULTS.md) and cannot qualify any learner.","",
           "For each causal forecast q, compute the saving from seeing the answer and taking the better Shared or Split endpoint. "
           "Calculate that saving for both possible outcomes on the same observed history. Expected weights them by q and 1−q. "
           "Realized uses the disclosed bit. Difference subtracts Expected from Realized. All calculations use the rounded standalone forecasts. "
           "The expectation assumes q is the conditional probability at this step. The calculation neither establishes calibration nor rules out learnable structure.","",
           "## Cumulative savings","",
           "Raw bits per byte. Each row averages nine homes. Adapt uses eight donor panels, each repeated twice on the same homes. "
           "The descriptive 95% t intervals summarize variation across those panels. Private has one trajectory per home, so all panel means coincide. "
           "Omission ranges drop one home at a time.","",
           "| Method | Bytes | Saving | Mean | Panel 95% | Drop one home |",
           "| --- | ---: | --- | ---: | ---: | ---: |"]
    for method in METHODS:
        for n,rows in zip(PREFIX,result[method]["prefixes"],strict=True):
            for label,row in zip(METRICS,rows,strict=True):
                lo,hi = row["omit"]
                out.append(f"| {method} | {n} | {label} | {row['mean']:+.7f} | {interval(row['panel'])} | [{lo:+.7f}, {hi:+.7f}] |")
    out.extend(["","## Full-query sums","",
                f"The original denominator was {doc['paid_bits']:,.6f} charged bits across 144 visits including repeats. The comparison uses no fallback, support selection or native blending. The original gate and blended bound have different baselines. Their percentages cannot be reduced by these figures.","",
                "| Method | Saving | Total bits | Original charge (%) |",
                "| --- | --- | ---: | ---: |"])
    for method in METHODS:
        row = result[method]
        for key,x,pct in zip(METRICS,row["full_bits"],row["paid_pct"],strict=True):
            out.append(f"| {method} | {key} | {x:+.6f} | {pct:+.7f} |")
    out.extend(["","## Expected share of realized savings at 200 bytes","",
                "A dash denotes a nonpositive realized saving.","",
                "| Omitted home | Private | Adapt |","| --- | ---: | ---: |"])
    for i,label in enumerate(("None",*HOMES)):
        shares = [result[m]["coverage"][i]["share_pct"] for m in METHODS]
        out.append(f"| {label} | "+" | ".join("—" if v is None else f"{v:.4f}%" for v in shares)+" |")
    for method in METHODS:
        out.extend(["",f"## {method} by destination","",
                    "Cumulative raw savings in bits per byte.","",
                    "| Home | Bytes | Expected | Realized | Difference |","| --- | ---: | ---: | ---: | ---: |"])
        for i,label in enumerate(HOMES):
            for n,rows in zip(PREFIX,result[method]["prefixes"],strict=True):
                out.append(f"| {label} | {n} | "+" | ".join(f"{r['homes'][i]:+.7f}" for r in rows)+" |")
    out.extend(["","## Full-query sums of conditional variances","",
                "Units are bits squared. Each entry sums q(1−q) times the squared difference between the two possible savings. "
                "Private repeats across all seeds. Adapt column j applies to seeds j and j+8. Shared sequences cannot be counted as independent observations.","",
                "| Home | Private | "+" | ".join(f"Adapt {k}" for k in range(1,9))+" |","| --- |"+" ---: |"*9])
    for i,name in enumerate(HOMES):
        rows = result["Private"]["variance"][i]+result["Adapt"]["variance"][i]
        out.append(f"| {name} | "+" | ".join(f"{v:.6f}" for v in rows)+" |")
    w = doc["work"]
    out.extend(["","## Replay and cost","",
                f"The replay checked {w['hash_checks']:,} wire digests and {w['prefix_checks']:,} archived prefix prices. It computed "
                f"{w['channel_codes']:,} channel codes, {w['mode_terms']:,} mode mixture terms, {w['switch_codes']:,} switching forecasts "
                f"and {w['posterior_terms']:,} posterior terms. Independent pricing used {w['wire_prices']:,} outputs from {w['priced_paths']} trajectories. "
                f"At each of {w['identities']:,} forecast ticks the difference equaled (y−q) times the difference between potential savings within 10⁻¹³ bits. "
                "No new training, support pricing or native steps were used.","",
                f"Measured work including primary verification took {doc['cpu_s']:.3f} CPU seconds and {doc['elapsed_s']:.3f} elapsed seconds. "
                "The [receipt](hindsight.json) holds expected savings and conditional variance totals by home, measure, Private then eight Adapt panels, and prefix. "
                "The [offline analysis](../hindsight.py) reuses the original archived prices to recover realized savings. "
                "Replaying the forecasts themselves requires the original verified home streams.",""])
    return "\n".join(out)


def main():
    start,used = time.monotonic(),cpu()
    primary = verify.verify()
    hashes = {k:digest(Path(k)) for k in FILES}
    with np.load(DEST/"paths.npz",allow_pickle=False) as f:
        a = dict(f)
    original = a["costs"][:,:,1]
    paid = primary["pooled"]["paid_bits"]
    if OUTPUT.exists():
        doc = json.loads(OUTPUT.read_text())
        check(doc["files"]==hashes and doc["work"]==work() and paid==doc["paid_bits"] and
              analyze(doc["record"],original,paid)==doc["results"],"Changed hindsight diagnosis")
    else:
        with lock():
            signal.signal(signal.SIGTERM,interrupt)
            check(not OUTPUT.exists(),"Hindsight diagnosis complete")
            record = replay(a)
            result = analyze(record,original,paid)
            check(hashes=={k:digest(Path(k)) for k in FILES},"Changed inputs")
            doc = dict(files=hashes,record=record,results=result,paid_bits=paid,work=work(),
                       elapsed_s=time.monotonic()-start,cpu_s=cpu()-used)
            tmp = OUTPUT.with_suffix(".tmp")
            tmp.write_text(json.dumps(doc,separators=(",",":"),allow_nan=False)+"\n")
            tmp.replace(OUTPUT)
    write(DEST/"HINDSIGHT.md",render(doc))
    for method in METHODS:
        print(method,doc["results"][method]["paid_pct"],doc["results"][method]["coverage"][0])
    print("Substantial",doc["results"]["substantial"])


if __name__=="__main__":
    main()
