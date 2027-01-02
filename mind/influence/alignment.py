"""Forward-only comparisons on the eight original historical segments."""
import argparse
from itertools import combinations
from pathlib import Path
import json
from math import log
import signal
import time

import numpy as np

from compare import cpu,digest,lock
from hiring.controls import check
from hiring.run import interrupt
from influence import screen
from innovation.report import HOMES
from innovation.screen import arrays_digest,sha
from judge import home,influence
from merging.veto import fees
from pooling.tables import _UNIT
from predictive.screen import streams
from renewal.report import write

PAIRS = list(combinations(range(8),2))
ARCHIVE = screen.DEST/"alignment.npz"
RECEIPT = screen.DEST/"alignment.json"
FILES = ("influence/ALIGNMENT.md","influence/alignment.py","tests/test_influence_alignment.py",
         "influence/screen.py","judge/influence.py","influence/results/paths.npz",
         "influence/results/summary.json","merging/veto.py","pooling/tables.py",
         "innovation/report.py","predictive/screen.py")


def inputs():
    return {name:digest(Path(name)) for name in FILES}


def fits(train):
    return np.stack([[influence.fit(train["g"][d,i],train["H"][d,i],1024)
                      for d in range(9)] for i in range(7)])


def evaluate(f,bank):
    """Report grid charges, ideal loss difference and a signed slope per forecast."""
    y,p = f["y"],f["base"]
    check(len(y)==1024,"Wrong segment")
    q = np.column_stack((influence.paths(f,bank),p))
    # An individual coordinate is bounded by 1024 * 2^16 * 2^18 < 2^45.
    g = ((y*65536-p) @ (f["D"]*(1<<22)).astype(np.int64)).tolist()
    weights = bank.reshape(len(bank),256)
    dot = [sum(a*b for a,b in zip(g,row,strict=True)) for row in weights.tolist()]
    slope = np.array(dot,dtype=float)/((1<<50)*log(2)*128)
    z = np.log(p/(65536-p))
    shift = f["D"] @ (weights.T/4096)
    base_loss = np.logaddexp(0,(1-2*y)*z)
    cost = np.logaddexp(0,(1-2*y[:,None])*(z[:,None]+shift))
    ideal = (base_loss[:,None]-cost).sum(axis=0)/(log(2)*128)
    check((ideal<=slope+1e-12).all(),"Convex upper bound failed")
    return dict(ticks=fees(y,q),slope=slope,ideal=ideal,
                tags=np.array([sha(col,"<u2") for col in q.T],dtype="S64"))


def fragment(buf,segment):
    return influence.features(screen.bits(buf[128*segment:128*(segment+1)]))


def destination(buf,local,pooled):
    """Every evaluation is on a later fragment than every fit applied to it."""
    perm = np.random.Generator(np.random.PCG64(1)).permutation(16)
    shuffled = local[:,:,perm][:,:,:,perm]
    bank = np.concatenate((local,shuffled,pooled[:7,None]),axis=1)
    rows = {}
    for j in range(1,8):
        f = fragment(buf,j)
        for i in range(j):
            rows[i,j] = evaluate(f,bank[i])
    return home.stack([rows[pair] for pair in PAIRS])


def summarize(a):
    ticks = a["ticks"]
    check(ticks.dtype==np.uint64 and ticks.shape==(9,28,20) and
          ((ticks>0)&(ticks<=16384*_UNIT)).all(),"Invalid prices")
    check(a["tags"].shape==ticks.shape and a["tags"].dtype==np.dtype("S64") and
          all(len(v)==64 for v in a["tags"].flat),"Bad wire hashes")
    for label in ("ideal","slope"):
        x = a[label]
        check(x.shape==(9,28,19) and x.dtype==np.float64 and np.isfinite(x).all(),"Layout drift")
    check((a["ideal"]<=a["slope"]+1e-12).all(),"Convexity drift")
    gain = (ticks[:,:,-1,None].astype(float)-ticks[:,:,:-1].astype(float))/(_UNIT*128)
    check(np.max(abs(gain-a["ideal"]))<0.5,"Implausible wire rounding")
    return gain


def take(x):
    local = x[np.arange(9),:,np.arange(9)]
    donors = x[:,:,:9][~np.eye(9,dtype=bool)[:,None,:].repeat(x.shape[1],axis=1)]
    donors = donors.reshape(9,x.shape[1],8)
    return local,donors


def gaps(gain,slope):
    local,foreign = take(gain)
    local_positive,foreign_positive = take(slope>0)
    return np.column_stack((local.mean(axis=1),local.mean(axis=1)-foreign.mean(axis=(1,2)),
                            local_positive.mean(axis=1)-foreign_positive.mean(axis=(1,2))))


def omit(rows):
    return (rows.sum(axis=0)-rows)/8


def render(a,d):
    gain = summarize(a)
    slope,ideal = a["slope"],a["ideal"]
    idx = np.array([j-i for i,j in PAIRS])
    one = idx==1
    diffs = gaps(gain[:,one],slope[:,one])
    passed = (diffs.mean(axis=0)>0).all() and (omit(diffs)>0).all()
    outcome = "passed" if passed else "missed"
    lines = ["# Do single-fragment updates work better at home?","",
             f"The [local-specificity hypothesis](../ALIGNMENT.md) **{outcome}**. This secondary comparison "
             "was registered during the main run before opening prices. It uses only the original 1,024 "
             "historical bytes per home. No query observations entered this comparison.","",
             "## One historical step ahead","",
             "Train on one 128-byte fragment and evaluate on the next in each destination. Positive savings "
             "mean lower loss than the private baseline. Positive slope means a sufficiently small positive "
             "multiple of that update helps in the ideal unrounded model. Overshoots have positive slope "
             "and strictly higher ideal loss at the fitted scale. Grid wins count actual wire improvements.","",
             "| Method | Tests | Positive slopes | Overshoots | Grid wins | Mean slope | Ideal savings | Grid savings |",
             "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    def groups(x):
        y = x[:,one]
        return (*take(y),*take(y[:,:,9:18]),y[:,:,18])
    for name,s,i,g in zip(("Local","Foreign","Local shuffled","Foreign shuffled","Pooled foreign"),
                          groups(slope),groups(ideal),groups(gain),strict=True):
        lines.append(f"| {name} | {g.size} | {(s>0).sum()} | {((s>0)&(i<0)).sum()} | {(g>0).sum()} | "
                     f"{s.mean():+.6f} | {i.mean():+.6f} | {g.mean():+.6f} |")
    lines += ["","Prices and derivatives use bits per byte. Foreign means average losses of separate "
              "equal-volume fits. Pooled foreign has eight times the training data. The three registered "
              "contrasts must all be positive in aggregate and with any destination omitted.","",
              "| Omitted | Local saving | Local minus foreign | Positive slope rate gap |",
              "| --- | ---: | ---: | ---: |"]
    for name,(local,gap,rate) in zip(("None",*HOMES),np.vstack((diffs.mean(axis=0),omit(diffs))),strict=True):
        lines.append(f"| {name} | {local:+.6f} | {gap:+.6f} | {rate:+.2%} |")
    lines += ["","## Savings by source and destination","",
              "Rows train the single matrix. Columns receive it one fragment later. Bold cells stay within home.","",
              "| Source | "+" | ".join(HOMES)+" |","| --- |"+" ---: |"*9]
    for i,(name,row) in enumerate(zip(HOMES,gain[:,one,:9].mean(axis=1).T,strict=True)):
        cells = [f"**{v:+.4f}**" if i==j else f"{v:+.4f}" for j,v in enumerate(row)]
        lines.append(f"| {name} | "+" | ".join(cells)+" |")
    lines += ["","## Increasing the distance","",
              "Each row includes all forward pairs at a fixed separation in units of 128 bytes. "
              "These overlapping observations are descriptive.","",
              "| Distance | Pairs per home | Local | Foreign | Pooled foreign | Local minus foreign | Slope rate gap |",
              "| ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for k in range(1,8):
        x = gain[:,idx==k]
        _,foreign = take(x)
        local,gap,rate = gaps(x,slope[:,idx==k]).mean(axis=0)
        lines.append(f"| {k} | {8-k} | {local:+.6f} | {foreign.mean():+.6f} | "
                     f"{x[:,:,18].mean():+.6f} | {gap:+.6f} | {rate:+.2%} |")
    lines += ["", "The useful direction is the sign of the integer inner product of the historical "
              "matrix with the next fragment’s negative loss gradient at zero. The real-valued logistic "
              "loss is convex on each ray. These explanatory derivatives require the answers and never "
              "affect a forecast. Ordered axis shuffling uses one fixed permutation for all comparisons.","",
              f"Production used {d['cpu_s']:.2f} CPU seconds and {d['elapsed_s']:.2f} elapsed seconds. "
              "It included 63 single-source solves, 252 forward comparisons of 20 forecasts each and "
              "5,160,960 priced codes. The pooled matrices came from the primary fit archive.", ""]
    return "\n".join(lines)


def measure(private):
    source = streams()
    train = home.stack([screen.training(w,screen.source_id()) for w in range(9)])
    with np.load(screen.DEST/"paths.npz",allow_pickle=False) as f:
        check(np.array_equal(screen.training_tags(train),f["training"]),"Training archive drift")
        pooled = f["matrices"][:,:7]
    trained = fits(train)
    key = home.version(inputs())
    rows = []
    for w in range(9):
        def build():
            return destination(source[w][:1024],trained,pooled[w])
        row = screen.checkpoint(screen.ROOT/f"later-{w:02}.npz",[key,w],None if private else build)
        if private:
            fresh = build()
            check(all(np.array_equal(v,row[k]) for k,v in fresh.items()),"Historical replay drift")
        rows.append(row)
    return home.stack(rows)


def run():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        t,used = time.monotonic(),cpu()
        check(not RECEIPT.exists(),"Completed analysis")
        sources = inputs()
        a = measure(False)
        summarize(a)
        check(inputs()==sources,"Historical analysis changed")
        tmp = ARCHIVE.with_suffix(".tmp")
        with tmp.open("wb") as f:
            np.savez_compressed(f,**a)
        tmp.replace(ARCHIVE)
        d = dict(files=sources,sha256=digest(ARCHIVE),bytes=ARCHIVE.stat().st_size,
                 rows=[arrays_digest(x[w] for x in a.values()) for w in range(9)],
                 numpy=np.__version__,cpu_s=cpu()-used,elapsed_s=time.monotonic()-t)
        tmp = RECEIPT.with_suffix(".tmp")
        tmp.write_text(json.dumps(d,indent=2,allow_nan=False)+"\n")
        tmp.replace(RECEIPT)


def audit(private=False):
    d = json.loads(RECEIPT.read_text())
    check(d["files"]==inputs() and d["sha256"]==digest(ARCHIVE) and
          d["bytes"]==ARCHIVE.stat().st_size and d["cpu_s"]>0 and d["elapsed_s"]>0,"Receipt drift")
    with np.load(ARCHIVE,allow_pickle=False) as f:
        a = dict(f)
    check(d["rows"]==[arrays_digest(x[w] for x in a.values()) for w in range(9)],"Home drift")
    if private:
        other = measure(True)
        check(all(np.array_equal(v,other[k]) for k,v in a.items()),"Private mismatch")
    write(screen.DEST/"ALIGNMENT.md",render(a,d))


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    flags = cli.add_mutually_exclusive_group()
    flags.add_argument("--run",action="store_true")
    flags.add_argument("--private",action="store_true")
    args = cli.parse_args()
    if args.run:
        run()
    else:
        audit(args.private)
        print("Verified historical transfer comparisons")
