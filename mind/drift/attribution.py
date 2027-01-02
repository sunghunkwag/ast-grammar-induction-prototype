"""Post hoc attribution of a fixed local advantage using three parameter interventions."""
import argparse
from itertools import permutations
import json
from pathlib import Path
import signal
import time

import numpy as np

from compare import cpu,digest,lock
from drift import direct,screen,verify
from hiring.controls import check
from hiring.run import interrupt
from innovation.report import HOMES
from judge import drift,extended,home
from merging.order import scaled,UNIT
from renewal.report import write

ROOT = screen.DEST
ARCHIVE = ROOT/"attribution.npz"
OUT = ROOT/"attribution.json"
REPORT = ROOT/"ATTRIBUTION.md"
NAMES = ("Initial variance","Base noise","Surprise response")
WINDOWS = ("1–25","26–100","101–200","1–200")
SIZES = np.array([25,75,100,200])
FILES = ("drift/ATTRIBUTION.md","drift/attribution.py","tests/test_drift_attribution.py",
         "drift/screen.py","judge/drift.py","drift/direct.py","drift/verify.py","judge/home.py",
         "judge/extended.py","metastep/screen.py","interleave/mix.py","merging/order.py",
         "compare.py","innovation/report.py","drift/results/paths.npz","drift/results/summary.json")


def hybrids(policies):
    """Each row starts from the foreign fit. Bit j substitutes Local coordinate j."""
    mask = (np.arange(8)[:,None] & (1<<np.arange(3)))!=0
    return np.where(mask[None],policies[-1],policies[:8,None,:]).reshape(64,3)


def measure(y,policies):
    laws = hybrids(policies)
    primary = drift.members(y,laws)
    other = direct.members(y,laws)
    check(np.array_equal(primary,other),"Different member forecasts")
    q = screen.mixed(y,primary)
    # Change the batch order on the independent replay to check policy isolation.
    independent = screen.mixed(y,other[:,::-1])[:,::-1]
    check(np.array_equal(q,independent),"Different mixtures")
    return home.price(y,q).reshape(8,8,3),screen.tags(q).reshape(8,8)


def validate(a,prices,tags):
    check(prices.shape==(9,8,8,3) and prices.dtype==np.float64 and
          tags.shape==prices.shape[:-1] and tags.dtype==np.dtype("S64"),"Bad archive dimensions")
    inc = np.diff(prices,axis=-1,prepend=0.)
    check(np.isfinite(prices).all() and (inc>0).all() and
          (inc<=7*np.array([200,600,800])).all(),"Invalid prices")
    for mask,path in ((0,273),(7,268)):
        check(np.array_equal(prices[:,:,mask],a["costs"][:8,:,1,path].transpose(1,0,2)) and
              np.array_equal(tags[:,:,mask],a["hashes"][:8,:,1,path].T),"Endpoint mismatch")
    for w in range(9):
        by_tag,by_law = {},{}
        laws = hybrids(verify.refits(a,w))
        for tag,law,value in zip(tags[w].flat,laws,prices[w].reshape(64,3),strict=True):
            check(len(tag)==64 and by_law.setdefault(tuple(law),tag)==tag and
                  np.array_equal(by_tag.setdefault(tag,value),value),"Mask alias drift")


def allocation(prices):
    """Use exact integer multiples of 2^-64 bits, with all amounts scaled by six."""
    cumulative = scaled(prices)
    windows = np.concatenate((np.diff(cumulative,axis=-1,prepend=0),cumulative[...,-1:]),axis=-1)
    terms = np.zeros((*windows.shape[:2],3,4),dtype=object)
    for order in permutations(range(3)):
        mask = 0
        for i in order:
            after = mask | (1<<i)
            terms[:,:,i] += windows[:,:,mask]-windows[:,:,after]
            mask = after
    total = 6*(windows[:,:,0]-windows[:,:,7])
    check(np.array_equal(terms.sum(axis=2),total),"Attribution failed to close")
    direct_effect = 6*(windows[:,:,:1]-windows[:,:,[1,2,4]])
    return np.concatenate((total[:,:,None],terms,direct_effect),axis=2)


def criteria(units):
    homes = units[:,:,:4].sum(axis=1)
    full = homes.sum(axis=0)
    groups = np.concatenate((full[None],full[None]-homes))
    local = groups[:,0,3]
    effects = groups[:,1:,3]
    dominant = [bool((local>0).all() and (2*effects[:,j]>local).all() and
                     (effects[:,j,None]>np.delete(effects,j,axis=1)).all()) for j in range(3)]
    foreign = (groups[:,1:,2:]<0).all(axis=(0,2)).tolist()
    return dict(dominant=dominant,foreign=foreign)


def pin():
    return {k:digest(Path(k)) for k in FILES}


def load():
    summary = json.loads((ROOT/"summary.json").read_text())
    check(summary["evidence"]["paths.npz"]==digest(ROOT/"paths.npz"),"Primary hash changed")
    with np.load(ROOT/"paths.npz",allow_pickle=False) as f:
        return {k:f[k] for k in ("training","costs","hashes")}


def run():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        check(not OUT.exists(),"Attribution already complete")
        start,used = time.monotonic(),cpu()
        files = pin()
        data,_ = extended.verify_inputs(screen.OFFSETS)
        a = load()
        start_byte = screen.OFFSETS[1]
        cells = []
        for w,buf in enumerate(data):
            y = screen.bits(buf[start_byte:start_byte+200])
            cells.append(measure(y,verify.refits(a,w)))
        prices,tags = [np.stack(x) for x in zip(*cells,strict=True)]
        validate(a,prices,tags)
        result = criteria(allocation(prices))
        check(files==pin(),"Attribution source changed")
        tmp = ARCHIVE.with_suffix(".tmp")
        with tmp.open("wb") as f:
            np.savez_compressed(f,prices=prices,tags=tags)
        tmp.replace(ARCHIVE)
        d = dict(files=files,sha256=digest(ARCHIVE),analysis=result,elapsed_s=time.monotonic()-start,
                 cpu_s=cpu()-used,engines=2,width_ticks_per_engine=9*8*8*1600*16)
        tmp = OUT.with_suffix(".tmp")
        tmp.write_text(json.dumps(d,indent=2,allow_nan=False)+"\n")
        tmp.replace(OUT)


def render(d,units):
    rates = units.astype(float)/(float(6*UNIT)*SIZES)
    result = d["analysis"]
    def names(key):
        return ", ".join(v for v,ok in zip(NAMES,result[key],strict=True) if ok) or "None"
    lines = ["# Where did the local fit gain its advantage?","",
             "This [post hoc analysis](../ATTRIBUTION.md) uses the same paired home queries. "
             "The foreign and Local fits already exist. Starting with the three foreign log "
             "parameters, substitute the local values one by one. The attribution averages "
             "the effect of each substitution over all six orders. The three contributions "
             "sum exactly to the local advantage. The one-at-a-time rows show direct effects "
             "with the other two parameters kept at their foreign values.","",
             "| Diagnostic | Parameters meeting it |","|---|---|",
             "| Dominant local contribution on full query | "+names("dominant")+" |",
             "| Foreign contribution favored on full and late queries | "+names("foreign")+" |","",
             "Dominance requires more than half the positive local advantage and a larger "
             "contribution than either alternative. A foreign contribution requires a negative "
             "effect from replacing it with its local counterpart. Every classification must "
             "survive each individual destination omission. Signs and comparisons use exact "
             "differences of archived prices.","",
             "## Bits saved per byte by local substitution","",
             "The full-query row overlaps the disjoint windows. The two descriptive 95% "
             "Student intervals use paired effects by destination and historical panel. "
             "These are dependent interventions on fixed models. They cannot establish which "
             "observations caused the parameters to differ.","",
             "| Effect | Bytes | Mean | Home 95% | Panel 95% | Drop one home | Positive / 9 |",
             "|---|---|---:|---:|---:|---:|---:|"]
    labels = ("All parameters",*NAMES,*["Only "+k.lower() for k in NAMES])
    for i,key in enumerate(labels):
        for j,window in enumerate(WINDOWS):
            x = rates[:,:,i,j]
            h,p = x.mean(axis=1),x.mean(axis=0)
            avg = h.mean()
            def band(r):
                return f"[{avg-r:+.7f}, {avg+r:+.7f}]"
            lo,hi = (9*avg-h.max())/8,(9*avg-h.min())/8
            lines.append(f"| {key} | {window} | {avg:+.7f} | {band(2.306004135204166*h.std(ddof=1)/3)} "
                         f"| {band(2.3646242515927844*p.std(ddof=1)/np.sqrt(8))} | "
                         f"[{lo:+.7f}, {hi:+.7f}] | {(h>0).sum()} |")
    lines += ["","## Full query by destination","",
              "| Destination | Total | Initial variance | Base noise | Surprise response |",
              "|---|---:|---:|---:|---:|"]
    for home,row in zip(HOMES,rates[:,:,:4,-1].mean(axis=1),strict=True):
        lines.append(f"| {home} | "+" | ".join(f"{x:+.7f}" for x in row)+" |")
    lines += ["","Both engines reproduced the member and mixed forecasts. The original hashes "
              "and prices matched at masks 0 and 7 for every home and panel. The [archive](attribution.npz) "
              "contains only forecast hashes and prefix prices for 576 trajectories. Each engine "
              "used 14,745,600 width updates. No additional training or native steps. The "
              f"[calculation](attribution.json) took {d['cpu_s']:.3f} CPU seconds and "
              f"{d['elapsed_s']:.3f} elapsed seconds. No hybrid can qualify.",""]
    return "\n".join(lines)


def verify_result():
    d = json.loads(OUT.read_text())
    check(d["files"]==pin() and digest(ARCHIVE)==d["sha256"] and d["engines"]==2 and
          d["width_ticks_per_engine"]==14745600 and
          all(0<d[k]<float("inf") for k in ("cpu_s","elapsed_s")),"Attribution receipt changed")
    with np.load(ARCHIVE,allow_pickle=False) as f:
        validate(load(),f["prices"],f["tags"])
        units = allocation(f["prices"])
    check(d["analysis"]==criteria(units),"Attribution decision changed")
    write(REPORT,render(d,units))
    return d["analysis"]


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run",action="store_true")
    if parser.parse_args().run:
        run()
    print(verify_result())
