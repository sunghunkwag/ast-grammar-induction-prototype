"""Post hoc attribution for the four fixed chronological fits and order sensitivity."""
import argparse
from fractions import Fraction
from itertools import combinations
import json
import os
from pathlib import Path
import signal
import time

import numpy as np

from compare import cpu,digest,lock
from displacement import screen,sequence
from hiring.controls import check
from hiring.run import interrupt
from innovation.report import HOMES
from innovation.screen import arrays_digest,sha
from interleave.mix import mixture
from judge import displacement,extended,home
from merging.matching import load_cell
from renewal.report import write

ARCHIVE = screen.DEST/"confidence.npz"
RECEIPT = screen.DEST/"confidence.json"
ROOT = screen.ROOT/"confidence"
FILES = ("displacement/CONFIDENCE.md","displacement/confidence.py","tests/test_displacement_confidence.py",
         "displacement/SCREEN.md","displacement/screen.py","displacement/verify.py",
         "judge/displacement.py","judge/extended.py","judge/home.py","interleave/mix.py",
         "displacement/results/summary.json","displacement/results/paths.npz",
         "innovation/report.py","merging/matching.py","displacement/sequence.py",
         "displacement/results/sequence.npz","displacement/results/sequence.json")


def weights(tables):
    """Flatten in evidence-major order, followed by effective volume."""
    check(tables.shape==(4,32,5,34) and tables.dtype==np.uint16,"Bad historical counts")
    # At the observed 64-segment limit, even an entire width-two row
    # in one cell is bounded by 511*64 counts before scaling.
    check(tables.max()<=511*64,"Impossible historical cell")
    rounds = np.arange(1,5,dtype=np.int64)
    cells = 2*rounds[None,:,None,None,None]*tables[:,None]+rounds[:,None,None,None,None]
    return cells.reshape(16,32,5,34)


def sample(a,w,buf):
    tables = np.stack([screen.fit_subset(a["training"],w,mask) for mask in (3,15,63,255)])
    check(np.array_equal([sha(m,"<u2").encode() for m in tables],a["policy"][w,screen.ROUND]),
          "Chronological fit changed")
    offset = screen.OFFSETS[1]
    y = screen.bits(buf[offset:offset+200])
    members = displacement._members(displacement.features(y),weights(tables))
    check(members.shape==(1600,16,32) and ((members>0)&(members<65536)).all(),"Bad member paths")
    paths = np.column_stack([mixture(y,np.ascontiguousarray(q)) for q in members.transpose(1,0,2)])
    tags = np.array([sha(q,"<u2") for q in paths.T],dtype="S64")
    return dict(costs=home.price(y,paths).reshape(4,4,3),tags=tags.reshape(4,4))


def prefix_rate(row):
    """Equal weights on the three rates, with exact comparisons of binary64 prices."""
    a,b,c = map(Fraction,map(float,row))
    return (8*a+2*b+c)/600


def attribution(grid):
    """Average the two paths through the crossed endpoint square."""
    low,high = grid[0,0],grid[-1,-1]
    increase = high-low
    volume = (grid[0,-1]-low+high-grid[-1,0])/2
    evidence = (grid[-1,0]-low+high-grid[0,-1])/2
    check(volume+evidence==increase,"Endpoint attribution does not close")
    return dict(increase=float(increase),confidence=float(volume),evidence=float(evidence),
                share=float(100*volume/increase) if increase else None,
                passed=bool(increase>0 and 2*volume>increase))


def paired_omissions(scores):
    """Both omissions are destination-only. Hold models and support choices fixed."""
    check(scores.shape==(9,8,7) and np.isfinite(scores).all(),"Order score layout")
    rows = {}
    for col in (0,2,6):
        means = [sum(map(Fraction,map(float,s)))/8 for s in scores[:,:,col]]
        total = sum(means)
        vals = {(i,j):(total-means[i]-means[j])/7 for i,j in combinations(range(9),2)}
        def names(rule):
            return [[HOMES[i],HOMES[j]] for (i,j),v in vals.items() if rule(v)]
        rows[sequence.METRICS[col]] = dict(mean=float(total/9),minimum=float(min(vals.values())),
                maximum=float(max(vals.values())),reversed=names(lambda v:v*total<0),
                tied=names(lambda v:v==0),values=list(map(float,vals.values())))
    return rows


def analyze(a,x,scores):
    costs,tags = x["costs"],x["tags"]
    check(set(x)=={"costs","tags"} and costs.shape==(9,4,4,3) and costs.dtype==np.float64
          and tags.shape==(9,4,4) and tags.dtype==np.dtype("S64") and
          all(len(v)==64 and len(bytes.fromhex(v.decode()))==32 for v in tags.flat),"Invalid crossing")
    delta = np.diff(costs,axis=-1,prepend=0.)
    check(((delta>0)&(delta<=[3200,9600,12800])).all(),"Invalid prefix prices")
    i = np.arange(4)
    check(np.array_equal(costs[:,i,i],a["trace"][:,screen.ROUND]) and
          np.array_equal(tags[:,i,i],a["tags"][:,screen.ROUND]),"Chronological diagonal drift")
    grids = np.array([prefix_rate(row) for row in costs.reshape(-1,3)],dtype=object).reshape(9,4,4)
    total = grids.sum(axis=0)
    overall = attribution(total/9)
    omitted = [attribution((total-grid)/8) for grid in grids]
    return dict(grid=(total/9).astype(float).tolist(),overall=overall,
                homes=[attribution(g) for g in grids],omitted=omitted,
                original=grids.diagonal(axis1=1,axis2=2).astype(float).tolist(),
                fixed=grids[:,:,0].astype(float).tolist(),
                supported=all(r["passed"] for r in [overall,*omitted]),pairs=paired_omissions(scores))


def inputs():
    return {f:digest(Path(f)) for f in FILES}


def archive(private):
    # Verify the sequence receipt and recalculate all 72 contrasts using its aggregate evidence.
    _,earlier = sequence.audit(private)
    with np.load(screen.DEST/"paths.npz",allow_pickle=False) as f:
        a = {k:f[k] for k in ("training","policy","trace","tags")}
    return a,earlier["scores"]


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
        check(not RECEIPT.exists(),"Completed confidence diagnostic")
        ROOT.mkdir(exist_ok=True)
        files = inputs()
        a,scores = archive(True)
        x,work,reused = measure(a,home.version(files),False)
        result = analyze(a,x,scores)
        check(inputs()==files,"Changed input")
        tmp = ARCHIVE.with_suffix(".tmp")
        with tmp.open("wb") as f:
            np.savez_compressed(f,**x)
        tmp.replace(ARCHIVE)
        d = dict(files=files,sha256=digest(ARCHIVE),work=work,reused=reused,summary=result,
                 numpy=np.__version__,elapsed_s=time.monotonic()-t,
                 cpu_s=cpu()-used+sum(work[i]["cpu_s"] for i in reused))
        tmp = RECEIPT.with_suffix(".tmp")
        tmp.write_text(json.dumps(d,indent=2,allow_nan=False)+"\n")
        tmp.replace(RECEIPT)


def audit(private=False):
    d = json.loads(RECEIPT.read_text())
    check(d["files"]==inputs() and d["sha256"]==digest(ARCHIVE) and len(d["work"])==9 and
          sorted(set(d["reused"])&set(range(9)))==d["reused"],"Receipt drift")
    a,scores = archive(private)
    with np.load(ARCHIVE,allow_pickle=False) as f:
        x = dict(f)
    version = home.version(d["files"])
    for w,r in enumerate(d["work"]):
        check(r["key"]==[version,w] and
              r["sha256"]==arrays_digest([x["costs"][w],x["tags"][w]]),"Home drift")
    check(all(0<row[k]<float("inf") for row in [d,*d["work"]] for k in ("cpu_s","elapsed_s")),
          "Invalid timing")
    check(d["summary"]==analyze(a,x,scores),"Confidence diagnostics mismatch")
    if private:
        fresh,work,_ = measure(a,version,True)
        check(work==d["work"] and all(np.array_equal(x[k],v) for k,v in fresh.items()),
              "Private receipt drift")
    return d


def render(d):
    s = d["summary"]
    full = s["overall"]
    grid = np.array(s["grid"])
    status = "met" if s["supported"] else "missed"
    def share(r):
        return "undefined" if r["share"] is None else f"{r['share']:.2f}%"
    out = ["# Does increasing confidence explain the regression?","",
           f"The [post hoc diagnostic](../CONFIDENCE.md) **{status} the registered criterion**. "
           f"The change in mean prefix loss was {full['increase']:+.6f} bits per byte. "
           f"Varying effective training volume accounted for {full['confidence']:+.6f} "
           f"({share(full)} of the change) and varying evidence for {full['evidence']:+.6f}. "
           "The test requires a positive increase with more than half attributable to volume, "
           "both overall and after every single destination omission.","",
           "## Evidence and effective volume","",
           "Rows give the number of evidence rounds r. Columns give the effective training volume s. "
           "Each round contributes two segments per donor. Band weights are 2s times the accumulated "
           "count plus r. Changing s keeps relative frequencies fixed before smoothing. Changing r "
           "at fixed volume can change both relative frequencies and the distribution of contexts. "
           "The diagonal reproduced all original forecast hashes and prefix charges. Lower loss is better.","",
           "| Evidence | Volume 1 | Volume 2 | Volume 3 | Volume 4 |","| --- | ---: | ---: | ---: | ---: |"]
    for i,row in enumerate(grid,1):
        out.append(f"| Round {i} | "+" | ".join(f"{v:.6f}" for v in row)+" |")
    out.extend(["","## Learning curves by destination","",
                "Each rate gives equal weight to the 25, 100 and 200-byte prefix losses in bits per byte. "
                "Both curves reuse the same queries.","",
                "| Destination | Original R1 | R2 | R3 | R4 | Volume 1 at R1 | R2 | R3 | R4 |",
                "| --- |"+" ---: |"*8])
    for name,left,right in zip(("All",*HOMES),[grid.diagonal(),*s["original"]],
                               [grid[:,0],*s["fixed"]],strict=True):
        out.append(f"| {name} | "+" | ".join(f"{v:.6f}" for v in (*left,*right))+" |")
    out.extend(["","## Attribution in bits per byte","",
                "The confidence effect averages the two changes from volume one to four at the first "
                "and last evidence sets. The evidence effect averages the corresponding changes of "
                "evidence at fixed endpoint volumes. These sum exactly to the original change before "
                "display rounding. A percentage can exceed 100% when the effects oppose each other. "
                "For a negative change the percentage describes a share of an improvement.",""])
    for label,rows in (("Destination",s["homes"]),("Omitted destination",s["omitted"])):
        out.extend([f"| {label} | R4 minus R1 | Confidence | Evidence | Confidence share |",
                    "| --- | ---: | ---: | ---: | ---: |"])
        for name,r in zip(HOMES,rows,strict=True):
            out.append(f"| {name} | {r['increase']:+.6f} | {r['confidence']:+.6f} | "
                       f"{r['evidence']:+.6f} | {share(r)} |")
        out.append("")
    out.extend(["## Dropping two destinations from the order analysis","",
                "These 36 overlapping omissions reuse the [support-selected comparisons](SEQUENCE.md). "
                "The three contrasts measure ideal savings per byte of complete displacements. "
                "Historical fits and representation choices stay fixed. Reversals require opposite "
                "signs compared with the nine-destination estimate. Exact zero counts as a tie.","",
                "| Measure | All | Omission range | Reversals | Ties | Reversed pairs |",
                "| --- | ---: | ---: | ---: | ---: | --- |"])
    for label,row in s["pairs"].items():
        pairs = ", ".join(" and ".join(p) for p in row["reversed"]) or "None"
        out.append(f"| {label} | {row['mean']:+.6f} | [{row['minimum']:+.6f}, {row['maximum']:+.6f}] | "
                   f"{len(row['reversed'])} | {len(row['tied'])} | {pairs} |")
    out.extend(["","The omissions are dependent sensitivity checks. They leave the original single-omission "
                "result and the eligibility decision unchanged. The confidence intervention identifies "
                "a property of these fixed forecasts. No setting was selected for deployment.","",
                "## Computation","",
                f"Production used {d['cpu_s']:.2f} CPU seconds in {d['elapsed_s']:.2f} elapsed seconds "
                f"including the primary and sequence audits. The invocation reused {len(d['reused'])} "
                "destination receipts. CPU includes their recorded costs. The crossing refits 36 tables "
                "and scores 144 mixtures of 32 representations, or 7,372,800 member codes, with no "
                "additional native training. The [archive](confidence.npz) stores query prefix prices "
                "and digests for all 16 cells per destination. The [receipt](confidence.json) lists "
                "pair omission values in the lexicographic order of destination indices.","",
                "[Code](../confidence.py) · [Tests](../../tests/test_displacement_confidence.py)",""])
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
        d = audit(args.private)
        write(screen.DEST/"CONFIDENCE.md",render(d))
        print("Verified confidence attribution",d["summary"]["overall"],d["summary"]["supported"])
