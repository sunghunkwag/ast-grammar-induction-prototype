"""Hindsight block selection and an upper bound for arbitrary periodic Bayesian starts."""
import argparse
from fractions import Fraction
import json
from math import prod
import multiprocessing
from pathlib import Path
import signal
import time

import numpy as np

from carry.prior import ceil_bits,judge_check,MARGIN
from causes import policies,screen
from compare import cpu,digest,lock
from hiring.controls import check
from hiring.run import interrupt,worker_start
from innovation.report import HOMES
from innovation.screen import sha
from interleave import mix
from judge import causes,home
from pooling.tables import _PRICES,_UNIT
from renewal.report import write
from specialize.score import CHARGE

CLOCKS = (200,100,50,25,10,5,1)
FILES = ("causes/TIMESCALE.md","causes/timescale.py","tests/test_causes_timescale.py",
         "carry/prior.py","causes/results/paths.npz","causes/results/summary.json")
OUTPUT = screen.DEST/"timescale.json"


def bound(assigned,blocks):
    """Exact single-path costs on each block, allowing independent choices."""
    a = np.asarray(assigned)
    check(a.ndim==2 and 1<=len(a)<=1600 and a.shape[1]>0 and a.dtype.kind in "iu" and
          np.all((a>0)&(a<65536)),"Wire bank")
    losses = _PRICES[a]
    floor = a.min(axis=1).tolist()
    ceiling = ceil_bits(prod(x+1 for x in floor),prod(floor))
    best = []
    for n in blocks:
        check(n>0 and len(a)%n==0,"Block clock")
        costs = losses.reshape(-1,n,a.shape[1]).sum(axis=1,dtype=np.uint64)
        best.append(sum(map(int,costs.min(axis=1))))
    return dict(best=best,rounding=ceiling,bank=sha(a,"<u2"))


def replay(job):
    data,bins,grid,choices,rules,prices,hashes,maximum = job
    y = np.unpackbits(np.frombuffer(data,dtype=np.uint8)).astype(np.int64)
    q,b,_ = causes.bank(y)
    check(np.array_equal(bins,b),"Replay bin")
    def take(rule,offset=0):
        return screen.choose(q,policies.picks(b,rule),offset)
    fixed = [q[:,:,i] for i in (17,0,18)]+[take(screen.PRIVATE)]
    forced = list(q[:,:,:5].transpose(2,0,1))
    totals = policies.prices(y,np.stack(fixed+forced,axis=2)).T
    check(np.array_equal(totals,grid),"Changed fixed prices")
    best = []
    for paths in (fixed,forced):
        best.append(screen.density.best(y,paths)[0])
    exhaustive = take((int(maximum)>>np.arange(12))&1)
    selected = [mix.mixture(y,p) for p in fixed]
    hindsight = [*best,mix.mixture(y,exhaustive)]
    for i,rs in enumerate(rules):
        actions = np.array([policies.picks(b,r) for r in rs])
        check(np.array_equal(actions,choices[i]),"Replay rule")
        learned = [take(r) for r in rs]+[take(rs[0],offset) for offset in (4,8,12)]
        paths = np.column_stack([*selected,*[mix.mixture(y,p) for p in learned],*hindsight])
        tags = np.array([sha(p,"<u2") for p in paths.T],dtype="S64")
        check(np.array_equal(home.price(y,paths),prices[i]) and np.array_equal(tags,hashes[i]),
              "Wire replay mismatch")
    bank = q.reshape(len(y),-1)
    return bound(np.where(y[:,None],bank,65536-bank),[8*k for k in CLOCKS])


def files():
    return {f:digest(Path(f)) for f in FILES}


def run():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        start,used = time.monotonic(),cpu()
        check(not OUTPUT.exists(),"Timescale result exists")
        pinned = files()
        _,a = home.audit(screen,True)
        offset = screen.OFFSETS[1]
        jobs = [(s[offset:offset+200],a["bins"][w,1],a["grid"][w,1],a["choices"][:,w,1],
                 a["rules"][:,w,1],a["costs"][:,w,1,51:],a["hashes"][:,w,1,51:],
                 a["search"][w,1,0]) for w,s in enumerate(home.streams())]
        with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as pool:
            rows = pool.map(replay,jobs,chunksize=1)
            pool.close()
            pool.join()
        judge_check()
        check(pinned==files(),"Replay source drift")
        doc = dict(files=pinned,rows=rows,cpu_s=cpu()-used,elapsed_s=time.monotonic()-start)
        tmp = OUTPUT.with_suffix(".tmp")
        tmp.write_text(json.dumps(doc,indent=2,allow_nan=False)+"\n")
        tmp.replace(OUTPUT)


def ratios(visits):
    """Each tuple has denominator, attainable savings and ceiling after fallback."""
    d,lo,hi = map(sum,zip(*visits,strict=True))
    return 100*lo/d,100*hi/d


def report(doc,a):
    rows = doc["rows"]
    check(doc["files"]==files() and len(rows)==9,"Timescale receipt")
    prices = a["costs"][:,:,1,:,2]
    refs = prices[:,:,:51].min(axis=2)
    for w,r in enumerate(rows):
        v = r["best"]
        check(len(bytes.fromhex(r["bank"]))==32 and 0<r["rounding"]<=1600 and
              len(v)==7 and all(type(x)==int and 0<x<=1600*16*_UNIT for x in v),"Invalid cap")
        # Every partition in these pairs refines its predecessor. 25 and 10 cross.
        check(all(v[i]>=v[j] for i,j in ((0,1),(1,2),(2,3),(2,4),(3,5),(4,5),(5,6)))
              and v[0]<=int(a["grid"][w,1].min()),"Refinement or best path drift")
    lines = ["# How much answer access could rescue the existing forecasts?","",
             "This exploratory analysis followed the [two observed outcomes](../TIMESCALE.md). "
             "It gives the selector a separate hindsight decision at each fixed block boundary. "
             "The nine 200-byte queries, 16 visits per query and private trajectories stay fixed. "
             "Each visit can fall back to the best entire previous forecast from columns 0–50. "
             "The charge is unchanged. This is a more permissive comparison than the primary gate.","",
             "| Bytes per block | Choices per query | Best member per block | Bayesian upper bound | Upper bound omitting one home | Classification |",
             "| ---: | ---: | ---: | ---: | ---: | --- |"]
    for j,n in enumerate(CLOCKS):
        def visit(i,w):
            d = Fraction(float(prices[i,w,0]))+Fraction(CHARGE)
            ref = Fraction(float(refs[i,w]))
            oracle = Fraction(float(rows[w]["best"][j]/_UNIT))
            gap = ref-oracle
            return d,max(gap,0),max(gap+rows[w]["rounding"]+MARGIN,0)
        visits = [[visit(i,w) for i in range(16)] for w in range(9)]
        lo,hi = ratios(sum(visits,[]))
        omit = [ratios(sum(visits[:w]+visits[w+1:],[]))[1] for w in range(9)]
        verdict = "Excluded" if hi<2 else ("Crosses in hindsight" if lo>=2 else "Undecided")
        lines.append(f"| {n} | {200//n} | {float(lo):.6f}% | {float(hi):.6f}% | "
                     f"{float(min(omit)):.6f}–{float(max(omit)):.6f}% | {verdict} |")
    lines += ["","Exclusion means even the upper bound misses 2% for this clock. "
              "Crossing means an answer-aware selector can reach 2%. A successful learner would have "
              "to choose before observation and pay for its computation. The intervals here are sensitivity "
              "ranges. All 16 seed visits share each component bank. Clocks of 25 and 10 bytes have "
              "different boundaries and neither refines the other.","",
              "## Loss by home","",
              "Raw bits per byte before fallback. Previous averages the 16 individual minima. "
              "The next seven columns choose one path independently in each block. The final column "
              "bounds additional rounding savings per query in bits before the judge allowance.","",
              "| Home | Previous | 200 | 100 | 50 | 25 | 10 | 5 | 1 | Rounding |",
              "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for w,r in enumerate(rows):
        cells = " | ".join(f"{x/_UNIT/200:.5f}" for x in r["best"])
        lines.append(f"| {HOMES[w]} | {refs[:,w].mean()/200:.5f} | {cells} | {r['rounding']} |")
    lines += ["","## Why the ceiling holds","",
              "On one block, an exact Bayesian mixture assigns the sequence a weighted mean of "
              "the members’ sequence probabilities. This follows by cancelling consecutive posterior "
              "normalizers. Even choosing weights after seeing the answers cannot beat the largest "
              "member probability. A point mass on that member attains it. Membership covers every "
              "width and every schedule, including all ablations, with states updated from query start.","",
              "Let m be the smallest integer code assigned to the observed outcome by any path at a tick. "
              "A posterior mean is at least m. An output within one unit of that mean improves the "
              "assigned probability by a factor of at most 1 + 1/m. Multiply these factors over the "
              "whole query, take the ceiling of the base-two logarithm by integer comparison, and add "
              "0.001 bit per query for judge error. All 65,535 tariffs were checked within 10⁻¹² bit "
              "against 40-digit logarithms. This allowance covers even 1,600 terms and summation. "
              "The result covers outputs meeting the one-unit condition. No numerical claim is made "
              "for an arbitrary implementation outside that tolerance.","",
              "Different emissions, state resets, non-Bayesian updates and adaptive boundaries are outside "
              "this result. Selecting a winner with the answers can manufacture an advantage entirely "
              "from disagreement. No new data, native training or examination was used.","",
              "## Replay","",
              f"Measured {doc['cpu_s']:.2f} CPU and {doc['elapsed_s']:.2f} elapsed seconds including "
              "primary receipt verification. The bank used 8,294,400 latent forecasts with four configurations "
              "each and 460,800 independent forecasts. Seven partitions required 61,286,400 member prices "
              "in block sums, reusing one table of 8,755,200 losses. The replay checked all 2,592 "
              "primary query width and schedule totals across the nine grids for the five forced and four "
              "reference methods after seed reuse. Verification used 8,294,400 extra member prices across two grid passes, 28,800 fixed winner prices and 46,540,800 mixture terms. It checked 1,872 paths from columns 51–63 including "
              "all fitted ablations, prefix prices and forecast digests. The public check validates receipt "
              "structure, refinement and arithmetic. Recomputing minima and rounding products needs the "
              "original private queries.","","[Receipt](timescale.json) · [Implementation](../timescale.py) · "
              "[Tests](../../tests/test_causes_timescale.py)"]
    return "\n".join(lines)+"\n"


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--run",action="store_true")
    if cli.parse_args().run:
        run()
    _,data = home.audit(screen)
    write(screen.DEST/"TIMESCALE.md",report(json.loads(OUTPUT.read_text()),data))
    print("Verified the periodic selection report")
