"""Independent integer replay, and ideal likelihood floors for arbitrary band probabilities."""
import argparse
from decimal import Decimal,localcontext
from fractions import Fraction
import json
from math import isfinite,prod
import multiprocessing
import os
from pathlib import Path
import signal
import time

import numpy as np

from compare import cpu,digest,lock
from displacement import replay as sequential,verify
from hiring.controls import check
from hiring.run import interrupt,worker_start
from innovation.report import HOMES
from innovation.screen import arrays_digest,sha
from judge import extended,home
from merging.matching import load_cell
from renewal.report import write
from specialize.score import CHARGE

ROOT = Path("local/displacement/diagnostic")
DEST = Path("displacement/results")
ARCHIVE = DEST/"diagnostic.npz"
RECEIPT = DEST/"diagnostic.json"
FILES = ("displacement/SCREEN.md","displacement/diagnostic.py","displacement/replay.py",
         "displacement/verify.py","displacement/screen.py","judge/displacement.py","judge/home.py",
         "tests/test_displacement_diagnostic.py","tests/test_displacement_replay.py",
         "merging/matching.py","innovation/report.py",
         "displacement/results/paths.npz","displacement/results/summary.json")
MICRO = 1_000_000
FITS = [*range(8),verify.ROUND[-1]]


def entropy_floor(table):
    """Floor sum n log2(n_row / n_cell) down to microbits, using exact products."""
    def power(counts):
        return prod(int(n)**int(n) for n in counts if n)
    top = power(table.sum(axis=1))
    bottom = power(table.flat)
    check(top>=bottom>0,"Invalid multinomial mass")
    if top==bottom:
        return 0
    with localcontext() as ctx:
        ctx.prec = 48
        # ln is correctly rounded to nearest. Round subsequent operations outward.
        diff = (Decimal(top).ln().next_minus()-Decimal(bottom).ln().next_plus()).next_minus()
        bits = (diff/Decimal(2).ln().next_plus()).next_minus()
        return max(0,int((bits*MICRO).next_minus()))


def floors(counts,n=1600):
    """First group, uniform sub-band cost, conditional floor and marginal floor."""
    check(counts.shape==(32,5,34) and counts.dtype==np.uint16 and 17<=n<=1600,"Count layout")
    result = []
    for k,table in enumerate(counts):
        w = k//2+2
        check(int(table.sum())==n//w-1 and not table[:,2*w:].any(),"Event or padding drift")
        lengths = np.array([0,*range(w-1),*range(w-1),0])
        joint = table[:,:2*w].astype(np.int64)
        pooled = joint.sum(axis=0,keepdims=True)
        uniform = int(pooled[0]@lengths)
        start = w+uniform
        cond = start*MICRO+entropy_floor(joint)
        marginal = start*MICRO+entropy_floor(pooled)
        check(cond<=marginal+1,"Conditioning increased ideal optimum")
        result.append([w,uniform,cond,marginal])
    return np.array(result,dtype=np.int64)


def expected(a,w):
    tables = verify.refits(a,w)[FITS]
    # The last fit includes every segment of every foreign donor.
    pooled = tables[-1].sum(axis=1,keepdims=True)
    check(pooled.max()<65536,"Marginal count overflow")
    flat = np.broadcast_to(pooled,tables[-1].shape).astype(np.uint16)
    return dict(tables=np.concatenate((tables,flat[None])),
                tags=np.r_[a["tags"][w,FITS],a["unconditional_tags"][w:w+1]],
                member_tags=a["member_tags"][w],
                trace=np.vstack((a["trace"][w,FITS],a["unconditional"][w])))


def replay(data,reference):
    y = np.unpackbits(np.frombuffer(data,dtype=np.uint8)).astype(np.int64)
    r = sequential.replay(y,reference["tables"])
    q = r["codes"]
    tags = np.array([sha(col,"<u2") for col in q.T],dtype="S64")
    members = np.array([[sha(col,"<u2") for col in row.T] for row in r["members"].transpose(1,0,2)],
                       dtype="S64")
    check(np.array_equal(members[:9],reference["member_tags"]) and
          np.array_equal(tags,reference["tags"]) and
          np.array_equal(home.price(y,q),reference["trace"]),"Independent forecast drift")
    check(np.array_equal(r["counts"],sequential.counts(y)),"Query histogram drift")
    return dict(counts=r["counts"],floor=floors(r["counts"],len(y)),tags=tags,members=members)


def validate(x,a):
    layout = dict(counts=((9,32,5,34),np.uint16),floor=((9,32,4),np.int64),
                  tags=((9,10),"S64"),members=((9,10,32),"S64"))
    check(set(x)==set(layout),"Changed fields")
    for k,(shape,dtype) in layout.items():
        check(x[k].shape==shape and x[k].dtype==dtype,"Changed layout")
    check(np.array_equal(x["members"][:,:9],a["member_tags"]),"Changed member forecasts")
    for w in range(9):
        check(np.array_equal(x["floor"][w],floors(x["counts"][w])) and
              np.array_equal(x["tags"][w],expected(a,w)["tags"]),"Changed bounds or prices")


def ratios(a,x):
    rows = []
    for w in range(9):
        floor = [Fraction(int(v),MICRO) for v in x["floor"][w,:,2:].min(axis=0)]
        def visit(row):
            ref = Fraction(float(row[:141].min()))
            return [Fraction(float(row[0]))+Fraction(CHARGE),*[max(0,ref-c) for c in floor]]
        rows.append(list(map(sum,zip(*(visit(row) for row in a["costs"][:,w,1,:,2]),strict=True))))
    def percentages(group):
        paid,*saved = map(sum,zip(*group,strict=True))
        return [100*s/paid for s in saved]
    return (percentages(rows),[percentages(rows[:w]+rows[w+1:]) for w in range(9)],
            [percentages([t]) for t in rows])


def cell(job):
    w,version,data,expected = job
    key = [version,w]
    target = ROOT/f"{w:02}.npz"
    if target.exists():
        return *load_cell(target,key),True
    t,used = time.monotonic(),cpu()
    row = replay(data,expected)
    d = dict(key=key,sha256=arrays_digest(row.values()),elapsed_s=time.monotonic()-t,cpu_s=cpu()-used)
    tmp = target.with_suffix(".tmp")
    with tmp.open("wb") as f:
        np.savez_compressed(f,**row,receipt=json.dumps(d))
        f.flush()
        os.fsync(f.fileno())
    tmp.replace(target)
    return *load_cell(target,key),False


def files():
    return {k:digest(Path(k)) for k in FILES}


def run():
    from displacement import screen,verify
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        start,used = time.monotonic(),cpu()
        check(not RECEIPT.exists(),"Completed diagnostic")
        ROOT.mkdir(exist_ok=True)
        pinned = files()
        version = home.version(pinned)
        verify.verify(True)
        with np.load(DEST/"paths.npz",allow_pickle=False) as f:
            a = dict(f)
        data = extended.supplied()
        offset = screen.OFFSETS[1]
        jobs = [(w,version,stream[offset:offset+200],expected(a,w))
                for w,stream in enumerate(data)]
        with multiprocessing.get_context("fork").Pool(3,initializer=worker_start) as pool:
            rows = pool.map(cell,jobs,chunksize=1)
            pool.close()
            pool.join()
        x = home.stack([r for r,_,_ in rows])
        validate(x,a)
        check(pinned==files(),"Source drift")
        tmp = ARCHIVE.with_suffix(".tmp")
        with tmp.open("wb") as f:
            np.savez_compressed(f,**x)
        tmp.replace(ARCHIVE)
        d = dict(files=pinned,sha256=digest(ARCHIVE),bytes=ARCHIVE.stat().st_size,numpy=np.__version__,
                 work=[info for _,info,_ in rows],reused=[w for w,(_,_,r) in enumerate(rows) if r],
                 elapsed_s=time.monotonic()-start,cpu_s=cpu()-used+sum(i["cpu_s"] for _,i,r in rows if r))
        tmp = RECEIPT.with_suffix(".tmp")
        tmp.write_text(json.dumps(d,indent=2,allow_nan=False)+"\n")
        tmp.replace(RECEIPT)


def audit(private=False):
    from displacement import verify
    verify.verify(private)
    with np.load(DEST/"paths.npz",allow_pickle=False) as f:
        a = dict(f)
    d = json.loads(RECEIPT.read_text())
    check(d["files"]==files() and digest(ARCHIVE)==d["sha256"] and
          ARCHIVE.stat().st_size==d["bytes"] and len(d["work"])==9
          and d["reused"]==sorted(set(d["reused"])&set(range(9))),"Changed evidence")
    with np.load(ARCHIVE,allow_pickle=False) as f:
        x = dict(f)
    validate(x,a)
    if private:
        from displacement import screen
        data = extended.supplied()
        offset = screen.OFFSETS[1]
    for w,receipt in enumerate(d["work"]):
        key = [home.version(d["files"]),w]
        check(receipt["key"]==key and receipt["sha256"]==arrays_digest(r[w] for r in x.values()),
              "Receipt mismatch")
        if private:
            _,r = load_cell(ROOT/f"{w:02}.npz",key)
            check(r==receipt,"Private receipt drift")
            fresh = replay(data[w][offset:offset+200],expected(a,w))
            check(all(np.array_equal(v,x[k][w]) for k,v in fresh.items()),"Private proof drift")
    check(all(isfinite(info[k]) and info[k]>0 for info in [d,*d["work"]]
              for k in ("cpu_s","elapsed_s")),"Invalid timing")
    return d,a,x


def render(d,a,x):
    total,omissions,homes = ratios(a,x)
    def fmt(values):
        return " | ".join(f"{float(v):.6f}%" for v in values)
    lines = ["# How much could perfect band probabilities save?", "",
             "These ceilings are for ideal, unrounded forecasts. They give the analyst a separate law "
             "for each query, width, bit order and conditioning row. Fitting even an arbitrary law this "
             "way cannot affect [eligibility](../SCREEN.md). The charged denominator and the free "
             "fallback to the original Base paths are unchanged.", "",
             "| Included homes | Conditional cap | Marginal cap |",
             "| --- | ---: | ---: |",f"| All | {fmt(total)} |"]
    for k,row in zip(HOMES,omissions,strict=True):
        lines.append(f"| Omit {k} | {fmt(row)} |")
    lines += ["","## Best ideal lower bounds in bits per query","",
              "The width and arrival order shown minimize the conditional floor. The marginal "
              "column separately minimizes the floor without a conditioning row. Uniform is the cost "
              "of specifying the exact value within the observed bands at the conditional optimum. "
              "High and low identify which end of the integer arrives first.", "",
              "| Home | Mean Base | Width | First | Uniform | Conditional | Marginal | Conditional cap |",
              "| --- | ---: | ---: | --- | ---: | ---: | ---: | ---: |"]
    for w,name in enumerate(HOMES):
        base = a["costs"][:,w,1,:141,2].min(axis=1).mean()
        floor = x["floor"][w]
        k = int(floor[:,2].argmin())
        width,uniform,cond,_ = floor[k]
        order = ("High","Low")[k%2]
        lines.append(f"| {name} | {base:.4f} | {width} | {order} | {uniform} | {cond/MICRO:.4f} | "
                     f"{floor[:,3].min()/MICRO:.4f} | {float(homes[w][0]):.6f}% |")
    lines += ["","## Derivation and scope","",
              "A complete change in a band of size B costs log₂ B bits plus the negative log "
              "probability of the band. For a row of observed event totals nᵢ with sum N, the "
              "maximum-likelihood mass is nᵢ/N. The ideal minimum row cost for choosing the band is", "",
              "    log₂(Nᴺ / ∏ nᵢⁿⁱ)", "",
              "Zero terms contribute one to the product. Compute the integer ratio exactly and "
              "bound the logarithm downward in microbits. Add the fair first group, sum all "
              "within-band costs and grant a free unfinished tail. An ideal Bayesian mixture assigns "
              "a convex combination of its members’ sequence probabilities, at most the largest "
              "member probability. This argument assumes exact mixture updates and real-valued "
              "member forecasts. The actual wire paths round after each bit. These bounds do not "
              "apply to arbitrary adaptive rows or different within-band laws.", "",
              "## Independent checks","",
              "A scalar chronological implementation replayed all 32 member paths of the eight "
              "foreign fits and the fourth pooled round in each home. All 2,592 member hashes and "
              "all 81 mixture paths matched. The additional nine full-history marginal mixtures "
              "also matched. Copying the partial groups, private counts, contexts and cumulative "
              "prices at byte 81 reproduced the remaining 952 forecasts per path and final state. "
              "The earlier native wake was checked separately.", "",
              f"Production used {d['cpu_s']:.2f} CPU seconds and {d['elapsed_s']:.2f} elapsed seconds. "
              "The [archive](diagnostic.npz) contains aggregate event counts, floors and digests. "
              "The [private check](../REPRODUCE.md) reruns the scalar forecasts.", ""]
    return "\n".join(lines)


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    flags = cli.add_mutually_exclusive_group()
    flags.add_argument("--run",action="store_true")
    flags.add_argument("--private",action="store_true")
    args = cli.parse_args()
    if args.run:
        run()
    else:
        result = audit(args.private)
        write(DEST/"DIAGNOSTIC.md",render(*result))
        print("Verified replay and ideal floors",list(map(float,ratios(*result[1:])[0])))
