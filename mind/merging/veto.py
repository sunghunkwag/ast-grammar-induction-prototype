"""Unrestricted acceptance ceiling and transfer from the first half of a block."""
import argparse
from fractions import Fraction
import json
from math import fsum,prod
import multiprocessing
from pathlib import Path
import signal
import time

import numpy as np

from carry.prior import MARGIN,ceil_bits,judge_check
from compare import cpu,digest,lock
from hiring.controls import check
from hiring.run import interrupt,worker_start
from innovation.report import HOMES
from innovation.screen import sha
from interleave import mix
from judge import home,merging
from judge.cycle import LOSS
from merging import pairs,screen
from pooling.tables import _UNIT,_PRICES
from renewal.report import write
from specialize.score import CHARGE

ARCHIVE = screen.DEST/"veto.npz"
RECEIPT = screen.DEST/"veto.json"
FILES = ("merging/VETO.md","merging/veto.py","merging/pairs.py","carry/prior.py",
         "tests/test_merging_veto.py","tests/test_merging_pairs.py",
         "merging/results/paths.npz","merging/results/summary.json")
NAMES = ("Separate","Always","Validation","Fresh","Hindsight mixture","Hindsight width")


def ceiling(assigned):
    """Smallest k with product (1+1/min_code) <= 2**k."""
    check(assigned.ndim==2 and assigned.size>0 and assigned.dtype.kind in "iu" and
          np.all((assigned>0)&(assigned<65536)),"Invalid assigned code")
    floor = assigned.min(axis=1).tolist()
    return ceil_bits(prod(x+1 for x in floor),prod(floor))


def fees(y,q):
    return _PRICES[np.where(y[:,None],q,65536-q)].sum(axis=0,dtype=np.uint64)


def replay(job):
    data,ref = job
    y = np.unpackbits(np.frombuffer(data,dtype=np.uint8)).astype(np.int64)
    row = merging.bank(y)
    table,grid,tags = screen.paths(y,row)
    for key,values in dict(grid=grid,tags=tags,trace=home.price(y,table),stats=row["stats"],
                           gains=row["gains"],work=row["work"]).items():
        check(np.array_equal(values,ref[key]),f"Changed {key}")
    detail = pairs.reconstruct(y,row)
    chosen = int(detail["totals"][:,1].argmin())
    q = np.column_stack((table[:,[0,255,170]],mix.mixture(y,np.ascontiguousarray(detail["fresh"])),
                         mix.mixture(y,np.ascontiguousarray(detail["optimal"])),detail["optimal"][:,chosen]))
    second = detail["second"]
    exact = fees(y,q)
    # Reprice the minimum at the winning fixed width in chronological order.
    a = [int(p) if bit else 65536-int(p) for p,bit in zip(q[:,-1],y,strict=True)]
    check(sum(int(_PRICES[x]) for x in a)==int(exact[-1])==int(detail["totals"][chosen,1])
          and fsum(float(LOSS[x]) for x in a)==int(exact[-1])/_UNIT,"Fixed path drift")
    members = row["codes"][:,:,3:].reshape(len(y),64)
    rounding = ceiling(np.where(y[:,None],members,65536-members))
    return dict(**{k:detail[k] for k in ("totals","counts","first","late")},
                hashes=np.array([sha(p,"<u2") for p in q.T],dtype="S64"),
                rounding=np.int64(rounding),costs=exact,second=fees(y[second],q[second]))


def inputs():
    return {k:digest(Path(k)) for k in FILES}


def validate(a,x):
    shapes = dict(totals=((9,32,2),"<u8"),counts=((9,32,8),"<i8"),
                  first=((9,32),"<f8"),late=((9,32),"<f8"),hashes=((9,6),"S64"),
                  rounding=((9,),"<i8"),costs=((9,6),"<u8"),second=((9,6),"<u8"))
    check(set(shapes)==set(x),"Missing evidence")
    for k,(shape,dtype) in shapes.items():
        check(x[k].shape==shape and x[k].dtype==np.dtype(dtype),k)
    t,c,f=x["totals"],x["costs"],x["second"]
    check(np.all((f>0)&(f<c)&(f<=672*16*_UNIT)) and np.all((t>0)&(t<=1600*16*_UNIT))
          and np.all(t[:,:,0]>=t[:,:,1]) and np.all(c[:,5]==t[:,:,1].min(axis=1))
          and np.all((x["rounding"]>0)&(x["rounding"]<=1600)),"Invalid price")
    for i,k in enumerate((0,255,170)):
        check(np.array_equal(c[:,i],a["grid"][:,1,k]) and
              np.array_equal(x["hashes"][:,i],a["tags"][:,1,k]),"Baseline drift")
    check(all(len(bytes.fromhex(h.decode()))==32 for h in x["hashes"].flat),"Malformed digest")
    proposed,used,positive,first,later,wins,losses,ties = np.moveaxis(x["counts"],2,0)
    check(np.all(x["counts"]>=0) and np.all((positive<=used)&(used<=proposed)&
          (later==wins+losses+ties)&(later<=first)&(first<=used)),"Pair counts")
    check(np.array_equal(x["counts"][:,:,:3].sum(axis=1),a["stats"][:,1].sum(axis=1)[:,[0,1,3]]),
          "Primary pair inventory")
    check(np.all((x["first"]>0)==(first>0)) and np.all(x["first"]>=0) and
          np.all((x["late"]<=0)|(wins>0)) and np.all((x["late"]>=0)|(losses>0)) and
          np.isfinite(x["late"]).all() and np.isfinite(x["first"]).all(),"Invalid pair gain")
    check(np.all((t[:,:,0]>t[:,:,1])==(positive>0)),"Nonpositive option claimed")


def run():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        start,used = time.monotonic(),cpu()
        check(not RECEIPT.exists(),"Already complete")
        files = inputs()
        _,a = home.audit(screen,True)
        start_byte = screen.OFFSETS[1]
        jobs = [(stream[start_byte:start_byte+200],{k:a[k][w,1] for k in
                ("grid","trace","tags","stats","gains","work")}) for w,stream in enumerate(home.streams())]
        with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as pool:
            x = home.stack(pool.map(replay,jobs,chunksize=1))
            pool.close()
            pool.join()
        judge_check()
        validate(a,x)
        check(inputs()==files,"Sources changed")
        tmp = ARCHIVE.with_suffix(".tmp")
        with tmp.open("wb") as out:
            np.savez_compressed(out,**x)
        tmp.replace(ARCHIVE)
        receipt = dict(files=files,sha256=digest(ARCHIVE),elapsed_s=time.monotonic()-start,cpu_s=cpu()-used)
        tmp = RECEIPT.with_suffix(".tmp")
        tmp.write_text(json.dumps(receipt,indent=2,allow_nan=False)+"\n")
        tmp.replace(RECEIPT)


def ratios(a,x):
    visits = []
    for w in range(9):
        fixed = Fraction(int(x["costs"][w,5]),int(_UNIT))
        mixed = Fraction(int(x["costs"][w,4]),int(_UNIT))
        lower = fixed-int(x["rounding"][w])-MARGIN
        def one(row):
            ref = Fraction(float(row[:70].min()))
            return [Fraction(float(row[0]))+Fraction(CHARGE),
                    *[max(0,ref-z) for z in (fixed,mixed,lower)]]
        visits.append([one(row) for row in a["costs"][:,w,1,:,2]])
    def summarize(rows):
        denom,*gains = map(sum,zip(*sum(rows,[]),strict=True))
        return [100*x/denom for x in gains]
    return summarize(visits),[summarize(visits[:i]+visits[i+1:]) for i in range(9)]


def savings(x,key,k):
    """Exact paired prices, measured in bits per byte before any rounding."""
    n = 672 if key=="second" else 1600
    delta = [int(a)-int(b) for a,b in x[key][:,[k,3]]]
    return [Fraction(sum(delta)-omit,(9 if i==0 else 8)*(n//8)*int(_UNIT))
            for i,omit in enumerate([0,*delta])]


def render(a,x,doc):
    (fixed,mixed,upper),omitted = ratios(a,x)
    bounds = [row[2] for row in omitted]
    caps = "excludes" if upper<2 else "does not exclude"
    persists = all(v>0 for k in (0,2) for v in savings(x,"second",k))
    passed = "met" if persists else "missed"
    out = ["# How much can a better choice of merges buy?","",
           f"Allowing a different decision for every proposed pair with full answer access saved "
           f"**{float(fixed):.6f}%** after choosing the best width. Mixing separately optimized widths saved "
           f"{float(mixed):.6f}%. The **{float(upper):.6f}% upper bound** {caps} 2% for the stated "
           "Bayesian class. The nine leave-one-home-out bounds range from "
           f"{float(min(bounds)):.6f}% to {float(max(bounds)):.6f}%. All comparisons allow fallback "
           "to the least whole-query cost among columns 0–69 and use the same 144 visit charges.","",
           "## Is the first half predictive of the second?","",
           "Fresh observes the first half of each block using separate counts. It merges a proposed pair "
           "for the remaining half only if sharing would have strictly reduced the pair’s earlier loss. "
           "Every width uses the same evidence clock. All mixture weights continue from the start of the "
           "query. First-half predictions can differ after earlier second halves through these weights.","",
           f"Fresh **{passed}** the registered persistence criterion. It requires positive gains over "
           "both Separate and Validation in the second halves on average and in all single-home omissions. "
           "Only the six post-boundary blocks contribute second halves, totaling 672 bits per query. "
           "The 16 seed visits do not provide independent repeats of these deterministic trajectories.","",
           "| Control | Whole query | Drop one home | Second halves | Drop one home |",
           "| --- | ---: | ---: | ---: | ---: |"]
    for k in (0,1,2):
        row = [NAMES[k]]
        for key in ("costs","second"):
            avg,*omit = map(float,savings(x,key,k))
            row.extend([f"{avg:+.6f}",f"[{min(omit):+.6f}, {max(omit):+.6f}]"])
        out.append("| "+" | ".join(row)+" |")
    out.extend(["","Positive differences favor Fresh in raw bits per byte. Below are uncharged losses "
                "before fallback. Lower is better. Last column gives the upper bound after omitting this home.","",
                "| Home | Separate | Always | Validation | Fresh | Hindsight mixture | Hindsight width | Width | Rounding bits | Omit |",
                "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"])
    for w,name in enumerate(HOMES):
        cells = " | ".join(f"{int(v)/_UNIT/200:.5f}" for v in x["costs"][w])
        out.append(f"| {name} | {cells} | {2+x['totals'][w,:,1].argmin()} | {x['rounding'][w]} | "
                   f"{float(bounds[w]):.6f}% |")
    out.extend(["","## Matched pairs before averaging over widths","",
                "Early wins are pairs with strictly positive savings from sharing in the first half. "
                "The subsequent win, loss and tie columns cover early winners observed again. "
                "Savings in bits sum over early winners before width averaging. Several widths can count "
                "the same tick. These diagnostics count opportunities across widths before the final forecast.","",
                "| Home | Proposed | Used | Whole wins | Early wins | Reused | Later wins | Losses | Ties | Early bits | Later bits |",
                "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"])
    for w,name in enumerate([*HOMES,"Total"]):
        j = w if w<9 else slice(None)
        cells = " | ".join(f"{v:,}" for v in x["counts"][j].reshape(-1,8).sum(axis=0))
        out.append(f"| {name} | {cells} | {x['first'][j].sum():+.3f} | {x['late'][j].sum():+.3f} |")
    out.extend(["","## Bound and audit","",
                "For a fixed width, disjoint pairs consult the counts of their original endpoints. "
                "Their costs are additive. Later proposals and counts are invariant to acceptance. "
                "Summing only the strictly positive gains gives the exact best whole trajectory at this width. "
                "The best of these 32 trajectories also bounds the likelihood of any Bayesian mixture over fixed "
                "trajectories. Each tick’s predictive ratio is the ratio of two successive total likelihoods. "
                "The product telescopes to a weighted average bounded by its largest member.","",
                "If m is the smallest integer code assigned to the observed outcome across both options "
                "at every width at this tick, an output within one unit of the exact posterior can improve "
                "its probability by a factor of at most 1 + 1/m. We rounded the base-two log of the product "
                "of these factors up once per query by integer comparisons. The additional 0.001-bit margin "
                "covers judging 1,600 ticks after checking the 65,535 tariffs to within 10⁻¹² bit. The "
                "bound excludes changes to pair formation, within-block timing, the underlying estimators "
                "and non-Bayesian width updates. Fresh changes the clock and is evaluated separately.","",
                f"The replay used {doc['cpu_s']:.2f} CPU and {doc['elapsed_s']:.2f} elapsed seconds including "
                "the private audit. It regenerated nine full banks, 2,304 mask paths, 117,964,800 width "
                "mixture terms and 3,686,400 mask prices, with separate prefix checks. It compared "
                "460,800 width ticks for the two actions and added 921,600 mixture terms for Fresh "
                "and the optimized members. For the nine queries the bank and independent reconstruction "
                f"each processed {a['work'][:,1,0].sum():,} proposal windows, {a['work'][:,1,1].sum():,} "
                f"candidate edges and {a['work'][:,1,3].sum():,} matched validation ticks. Final comparisons "
                "priced six paths over whole queries and second halves, plus 14,400 fixed-width checks. "
                "No extra training or native steps. The public audit checks "
                "aggregates and prices. Rebuilding per-pair trajectories requires private replay.","",
                "[Registration](../VETO.md) · [Evidence](veto.npz) · [Receipt](veto.json) · [Code](../veto.py)",""])
    return "\n".join(out)


def audit():
    _,a = home.audit(screen)
    doc = json.loads(RECEIPT.read_text())
    check(doc["files"]==inputs() and digest(ARCHIVE)==doc["sha256"],"Changed veto evidence")
    with np.load(ARCHIVE,allow_pickle=False) as f:
        x = dict(f)
    validate(a,x)
    return a,x,doc


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--run",action="store_true")
    if cli.parse_args().run:
        run()
    write(screen.DEST/"VETO.md",render(*audit()))
    print("Verified acceptance and persistence report")
