"""Conditional savings at a support-selected representation under uniform random order."""
import argparse
import json
from math import fsum,log2,sqrt
import os
from pathlib import Path
import signal
from statistics import stdev
import time

import numpy as np

from compare import cpu,digest,lock
from displacement import replay,screen
from hiring.controls import check
from hiring.run import interrupt
from innovation.report import HOMES
from innovation.screen import arrays_digest,sha
from interleave.mix import mixture
from judge import displacement,extended,home
from merging.matching import load_cell
from merging.veto import fees
from pooling.tables import _UNIT
from renewal.report import write

ARCHIVE = screen.DEST/"sequence.npz"
RECEIPT = screen.DEST/"sequence.json"
ROOT = screen.ROOT/"sequence"
FILES = ("displacement/SEQUENCE.md","displacement/sequence.py","tests/test_displacement_sequence.py",
         "displacement/SCREEN.md","displacement/replay.py","displacement/screen.py",
         "displacement/verify.py","judge/displacement.py","judge/extended.py","judge/home.py",
         "merging/matching.py","merging/veto.py","pooling/tables.py","innovation/report.py",
         "interleave/mix.py","displacement/results/summary.json","displacement/results/paths.npz")
METRICS = ("Foreign observed","Foreign reordered","Foreign order advantage",
           "Local observed","Local reordered","Local order advantage","Foreign minus local advantage")


def expected_numerators(observed,w):
    """Expected transition counts times N. Self-adjacency is forbidden even under ties."""
    check(2<=w<=17 and observed.shape==(5,2*w) and observed.dtype.kind in "iu"
          and (observed>=0).all() and (observed<=1600).all(),"Invalid transition counts")
    n = observed.sum(axis=0,dtype=np.int64)
    check(1<=n.sum()<=1600,"Missing or excessive changes")
    lengths = np.r_[0,1:w,1:w,w]
    induced = (4*lengths+w-1)//w
    indicator = np.arange(5)[:,None]==induced
    m = indicator@n
    # Every induced context except the terminal one is used as a predecessor.
    m[0] += 1
    terminal = m-observed.sum(axis=1,dtype=np.int64)
    check((terminal>=0).all() and terminal.sum()==1,"Impossible terminal context")
    expected = n*(m[:,None]-indicator)
    check((expected>=0).all() and np.array_equal(expected.sum(axis=0),n*n.sum()),
          "Changed band frequencies")
    return expected


def effect(train,observed,w):
    """Compare complete-group likelihoods. Uniform density within a band cancels."""
    expected = expected_numerators(observed,w)
    check(train.shape==observed.shape and train.dtype.kind in "iu"
          and (train>=0).all() and (train<=65535).all(),"Bad fit")
    n = int(observed.sum())
    mass = 2*train.astype(np.int64)+1
    pooled = 2*train.sum(axis=0,dtype=np.int64)+1
    numerator = mass*pooled.sum()
    denominator = mass.sum(axis=1,keepdims=True)*pooled
    gains = [log2(int(p)/int(q)) for p,q in zip(numerator.flat,denominator.flat,strict=True)]
    def total(table):
        return fsum(int(x)*v for x,v in zip(table.flat,gains,strict=True))
    scale = 8/(n*w)
    actual,shuffled = total(observed)*scale,total(expected)*scale/n
    return actual,shuffled,actual-shuffled


def fits(a,w):
    tables = np.stack([screen.fit_subset(a["training"],w,m) for m in (1,2,4,8,16,32,64,128,0)])
    check(np.array_equal([sha(x,"<u2").encode() for x in tables],
                         a["policy"][w,[*range(8),-1]]),"Historical law mismatch")
    return tables


def select(support,tables,tags):
    """All choices are committed here, without a query argument."""
    members = displacement.members(displacement.features(support),tables)
    mixed = [mixture(support,np.ascontiguousarray(q)) for q in members.transpose(1,0,2)]
    check(np.array_equal([sha(q,"<u2").encode() for q in mixed],tags),"Support mismatch")
    prices = fees(support,members.reshape(len(support),-1)).reshape(8,32)
    return prices,prices.argmin(axis=1)


def sample(a,w,buf):
    i,j = screen.OFFSETS
    tables = fits(a,w)
    support = screen.bits(buf[i:j])
    prices,choice = select(support,tables[:8],a["hashes"][:8,w,0,141])
    query = screen.bits(buf[j:j+200])
    events = replay.counts(query)
    check(np.array_equal(events,displacement.counts(query)),"Query count drift")
    return dict(prices=prices,events=events[choice])


def analyze(a,prices,events):
    check(prices.shape==(9,8,32) and prices.dtype==np.uint64 and
          ((prices>0)&(prices<=25600*_UNIT)).all(),"Support prices")
    check(events.shape==(9,8,5,34) and events.dtype==np.uint16,"Event layout")
    choices = prices.argmin(axis=2)
    scores = np.empty((9,8,len(METRICS)))
    for w in range(9):
        tables = fits(a,w)
        seen = {}
        for i,r in enumerate(choices[w]):
            width = 2+int(r)//2
            obs = events[w,i]
            check(int(obs.sum())==1600//width-1 and not obs[:,2*width:].any() and
                  np.array_equal(seen.setdefault(r,obs),obs),"Query event drift")
            def score(k):
                return effect(tables[k,r,:,:2*width],obs[:,:2*width],width)
            foreign,local = score(i),score(-1)
            scores[w,i] = (*foreign,*local,foreign[2]-local[2])
    return dict(choice=choices.astype(np.uint8),scores=scores)


def summarize(scores):
    check(scores.shape==(9,8,7) and np.isfinite(scores).all(),"Score layout")
    homes = scores.mean(axis=1)
    panels = scores.mean(axis=0)
    mean = panels.mean(axis=0)
    omit = np.stack([np.delete(homes,w,axis=0).mean(axis=0) for w in range(9)])
    half = np.array([2.3646242515927844*stdev(col.tolist())/sqrt(8) for col in panels.T])
    passed = {METRICS[k]:bool(mean[k]>0 and (omit[:,k]>0).all()) for k in (0,2,6)}
    return dict(homes=homes.tolist(),panels=panels.tolist(),mean=mean.tolist(),omit=omit.tolist(),
                lower=(mean-half).tolist(),upper=(mean+half).tolist(),criteria=passed,
                supported=all(passed.values()))


def inputs():
    return {f:digest(Path(f)) for f in FILES}


def archive(private):
    from displacement.verify import verify
    verify(private=private)
    with np.load(screen.DEST/"paths.npz",allow_pickle=False) as f:
        return {k:f[k] for k in ("training","policy","hashes")}


def measure(a,version,private):
    data,_ = extended.verify_inputs(screen.OFFSETS)
    rows,work,reused = [],[],[]
    for w,buf in enumerate(data):
        path = ROOT/f"{w:02}.npz"
        key = [version,w]
        if path.exists():
            reused.append(w)
        if private or not path.exists():
            t,used = time.monotonic(),cpu()
            fresh = sample(a,w,buf)
            if not private:
                info = dict(key=key,sha256=arrays_digest(fresh.values()),
                            cpu_s=cpu()-used,elapsed_s=time.monotonic()-t)
                tmp = path.with_suffix(".tmp")
                with tmp.open("wb") as f:
                    np.savez_compressed(f,**fresh,receipt=json.dumps(info))
                    f.flush()
                    os.fsync(f.fileno())
                tmp.replace(path)
        row,receipt = load_cell(path,key)
        if private:
            check(all(np.array_equal(row[k],v) for k,v in fresh.items()),"Private replay mismatch")
        rows.append(row)
        work.append(receipt)
    return home.stack(rows),work,reused


def run():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        t,used = time.monotonic(),cpu()
        check(not RECEIPT.exists(),"Completed order diagnostic")
        ROOT.mkdir(exist_ok=True)
        files = inputs()
        a = archive(True)
        x,work,reused = measure(a,home.version(files),False)
        x.update(analyze(a,**x))
        result = summarize(x["scores"])
        check(inputs()==files,"Changed input")
        tmp = ARCHIVE.with_suffix(".tmp")
        with tmp.open("wb") as f:
            np.savez_compressed(f,**x)
        tmp.replace(ARCHIVE)
        d = dict(files=files,sha256=digest(ARCHIVE),work=work,reused=reused,summary=result,
                 metrics=list(METRICS),numpy=np.__version__,elapsed_s=time.monotonic()-t,
                 cpu_s=cpu()-used+sum(work[i]["cpu_s"] for i in reused))
        tmp = RECEIPT.with_suffix(".tmp")
        tmp.write_text(json.dumps(d,indent=2,allow_nan=False)+"\n")
        tmp.replace(RECEIPT)


def audit(private=False):
    a = archive(private)
    d = json.loads(RECEIPT.read_text())
    check(d["files"]==inputs() and d["sha256"]==digest(ARCHIVE) and
          d["metrics"]==list(METRICS) and len(d["work"])==9 and
          sorted(set(d["reused"])&set(range(9)))==d["reused"],"Receipt drift")
    with np.load(ARCHIVE,allow_pickle=False) as f:
        x = dict(f)
    version = home.version(d["files"])
    for w,r in enumerate(d["work"]):
        check(r["key"]==[version,w] and
              r["sha256"]==arrays_digest([x["prices"][w],x["events"][w]]),"Home drift")
    check(all(0<row[k]<float("inf") for row in [d,*d["work"]] for k in ("cpu_s","elapsed_s")),
          "Invalid timing")
    result = analyze(a,x["prices"],x["events"])
    check(set(x)=={"prices","events","choice","scores"} and
          all(x[k].dtype==v.dtype and np.array_equal(x[k],v) for k,v in result.items()) and
          d["summary"]==summarize(x["scores"]),"Order diagnostics mismatch")
    if private:
        fresh,work,_ = measure(a,version,True)
        check(work==d["work"] and all(np.array_equal(x[k],v) for k,v in fresh.items()),
              "Private receipt drift")
    return d,x


def render(d,x):
    s = d["summary"]
    result = "met" if s["supported"] else "missed"
    out = ["# Does the order of changes carry transferable information?","",
           f"The foreign law **{result} the joint criterion** in this [secondary analysis](../SEQUENCE.md). "
           "For each historical panel and destination the foreign conditional law selected the lowest "
           "wire cost on earlier support. The local law used that same width and significance order. "
           "All predictions in the original experiment remain unchanged.","",
           "## Conditional savings in bits per byte","",
           "Positive values favor conditioning on the size of the last displacement over pooling the "
           "same fit across contexts. Order advantage is observed savings minus expected savings "
           "under a uniform random permutation. Each of the 72 panel and destination pairs has "
           "equal weight. The descriptive paired 95% t intervals use eight panel means. They share "
           "nine destinations and provide no estimate for unseen domains.","",
           "| Contrast | Mean | Panel 95% interval | Drop one home |",
           "| --- | ---: | ---: | ---: |"]
    omitted = np.array(s["omit"])
    for j,label in enumerate(METRICS):
        lo,hi = omitted[:,j].min(),omitted[:,j].max()
        out.append(f"| {label} | {s['mean'][j]:+.6f} | [{s['lower'][j]:+.6f}, {s['upper'][j]:+.6f}] "
                   f"| [{lo:+.6f}, {hi:+.6f}] |")
    out += ["","The registered test requires each of these contrasts to remain positive with "
            "all destinations present and after each single omission.",""]
    for label,passed in s["criteria"].items():
        out.append(f"* {label} {'passed' if passed else 'failed'}.")
    for title,key,names in (("Homes","homes",HOMES),("Historical panels","panels",range(1,9)),
                            ("Omitted destination","omit",HOMES)):
        out += ["",f"## {title}","",f"| {title} | "+" | ".join(METRICS)+" |","| --- |"+" ---: |"*7]
        for name,row in zip(names,s[key],strict=True):
            out.append(f"| {name} | "+" | ".join(f"{v:+.6f}" for v in row)+" |")
    out += ["","## Selected representations","",
            "H reads most significant first. L reads least significant first. The number gives "
            "the width in bits. Ties favor smaller widths and then H. All support prices are in "
            "the [archive](sequence.npz) as integer units of 2⁻⁴⁹ bits.","",
            "| Home | "+" | ".join(f"Panel {i}" for i in range(1,9))+" |","| --- |"+" ---: |"*8]
    for name,choices in zip(HOMES,x["choice"],strict=True):
        labels = [f"{'HL'[r%2]}{2+r//2}" for r in choices]
        out.append(f"| {name} | "+" | ".join(labels)+" |")
    out += ["","## Calculation and cost","",
            "The query calculation uses ideal log probabilities over complete displacements. "
            "It excludes the first group and any unfinished tail. Each sum divides by the number "
            "of complete changes times the width in bytes. The uniform likelihood within the same "
            "band cancels between conditional and marginal laws.","",
            "For N changes, each particular event is first with probability 1/N. Each ordered "
            "pair of distinct events is adjacent with probability 1/N. If a band occurs n times "
            "and m events induce a given context, its expected count there is "
            "n × (m − I + Z) / N. I marks events in this band that induce that context and Z "
            "marks the initial context zero. This preserves frequencies, including repeated events. "
            "The expectation is calculated analytically with the query disclosed. It cannot "
            "qualify a predictor or change the original gate.","",
            f"Production used {d['cpu_s']:.2f} CPU seconds in {d['elapsed_s']:.2f} elapsed seconds, "
            f"including a primary audit and {len(d['reused'])} reused destination records. CPU includes "
            "recorded work for reused destinations. The full analysis scores 2,304 support paths "
            "over 3,686,400 wire codes. It uses 72 paired query comparisons and no new native steps. "
            "The public audit reconstructs the comparisons from aggregate counts and prices. "
            "The private audit also replays the support forecasts and extracts query counts again.","",
            "[Receipt](sequence.json) · [Code](../sequence.py) · [Tests](../../tests/test_displacement_sequence.py)",""]
    return "\n".join(out)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    flags = parser.add_mutually_exclusive_group()
    flags.add_argument("--run",action="store_true")
    flags.add_argument("--private",action="store_true")
    args = parser.parse_args()
    if args.run:
        run()
    else:
        d,x = audit(args.private)
        write(screen.DEST/"SEQUENCE.md",render(d,x))
        print("Verified conditional order effects",d["summary"]["criteria"])
