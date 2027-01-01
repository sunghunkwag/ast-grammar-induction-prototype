"""Exact conditional means for run-age counts with and without position effects."""
import argparse
from bisect import bisect_right
from fractions import Fraction
import json
from math import comb
from pathlib import Path
import signal
import time

import numpy as np

from compare import cpu,digest,lock
from duration import screen,verify
from hiring.controls import check
from hiring.run import interrupt
from innovation.report import HOMES
from judge import extended
from renewal.report import write

DEST = screen.DEST
OUT = DEST/"rates.json"
FILES = ("duration/RATES.md","duration/rates.py","tests/test_duration_rates.py",
         "duration/screen.py","duration/verify.py","duration/results/paths.npz",
         "duration/results/summary.json","judge/extended.py")
AGES = (1,2,3,4,5,9,17,33,65)


def expected(lengths,changes,private):
    """Count eligible placements of a preceding string of a-1 unchanged visits."""
    n,c = int(sum(lengths)),int(sum(changes))
    cumulative = np.full((10,2),Fraction(),dtype=object)
    for length,count in zip(lengths,changes,strict=True):
        length,count = int(length),int(count)
        check(0<=count<=length,"Bad change inventory")
        total,successes = (length,count) if private else (n,c)
        for i,age in enumerate(AGES):
            k = age-1
            if k>=length:
                break
            survival = Fraction(comb(total-successes,k),comb(total,k))
            exposure = (length-k)*survival
            cumulative[i,0] += exposure
            cumulative[i,1] += exposure * successes / (total-k)
    result = cumulative[:-1]-cumulative[1:]
    check(tuple(result.sum(axis=0))==(n,c),"Lost observations")
    return result


def lengths(width):
    return [(1599-j)//width for j in range(width)]


def collect(stream,w,observed,tails):
    """Verify age counts one transition at a time. Erase position identities."""
    start = screen.OFFSETS[1]
    y = np.unpackbits(np.frombuffer(stream[start:start+200],dtype=np.uint8)).tolist()
    profile = []
    for s in range(2,34):
        counts = np.zeros((9,2),dtype=np.int64)
        ended = np.zeros(9,dtype=np.int64)
        events = []
        for j in range(s):
            age = 1
            changes = 0
            for t in range(s+j,len(y),s):
                event = int(y[t]!=y[t-s])
                counts[bisect_right(AGES,age)-1] += [1,event]
                changes += event
                age = 1 if event else min(age+1,65)
            ended[bisect_right(AGES,age)-1] += 1
            events.append(changes)
        check(np.array_equal(observed[w,s-2],counts) and np.array_equal(tails[w,s-2],ended),
              "Chronological counts differ")
        profile.append(sorted(zip(lengths(s),events,strict=True),reverse=True))
    return profile


def summarize(counts):
    """Ratios of expected counts. Inference stays on the exact fraction grid."""
    def rate(column):
        n,c = column
        check(n>0,"Empty age contrast")
        return Fraction(c,n)
    def compare(block):
        def delta(table):
            return rate(table[0])-rate(table[5:].sum(axis=0))
        observed,private,width = [delta(table) for table in block]
        passed = observed>0 and 4*private>=3*observed and 2*(private-width)>=observed
        return dict(contrasts=list(map(float,(observed,private,width,observed-private,private-width))),
                    share=float(private/observed) if observed else None,passed=bool(passed))
    complete = counts.sum(axis=0)
    full = compare(complete)
    omit = [compare(complete-x) for x in counts]
    return dict(tables=complete.astype(float).tolist(),full=full,omissions=omit,
                passed=all(x["passed"] for x in (full,*omit)))


def calculate(profiles,observed):
    check(len(profiles)==9,"Missing destination")
    counts = np.empty((9,3,9,2),dtype=object)
    for w,profile in enumerate(profiles):
        check(len(profile)==32,"Missing width")
        counts[w,0] = observed[w].sum(axis=0).astype(object)
        counts[w,1:] = Fraction()
        for s,row in enumerate(profile,2):
            n,c = zip(*row,strict=True)
            check(list(n)==lengths(s) and list(row)==sorted(row,reverse=True) and
                  all(type(x) is int for x in (*n,*c)) and
                  [sum(n),sum(c)]==observed[w,s-2].sum(axis=0).tolist(),"Bad profile")
            counts[w,1] += expected(n,c,True)
            counts[w,2] += expected(n,c,False)
    return summarize(counts)


def files():
    return {k:digest(Path(k)) for k in FILES}


def read(private):
    verify.verify(private)
    with np.load(DEST/"paths.npz",allow_pickle=False) as f:
        observed,tails = f["stats"][:,1],f["tails"][:,1]
    if private:
        return observed,[collect(data,w,observed,tails) for w,data in enumerate(extended.supplied())]
    return observed,None


def run():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        check(not OUT.exists(),"Completed conditional calculation")
        t,used = time.monotonic(),cpu()
        pinned = files()
        observed,profiles = read(True)
        result = calculate(profiles,observed)
        check(files()==pinned,"Source drift")
        doc = dict(files=pinned,profiles=profiles,analysis=result,
                   cpu_s=cpu()-used,elapsed_s=time.monotonic()-t)
        tmp = OUT.with_suffix(".tmp")
        tmp.write_text(json.dumps(doc,separators=(",",":"),allow_nan=False)+"\n")
        tmp.replace(OUT)


def audit(private):
    d = json.loads(OUT.read_text())
    observed,profiles = read(private)
    check(files()==d["files"] and d["analysis"]==calculate(d["profiles"],observed) and
          all(0<d[k]<float("inf") for k in ("cpu_s","elapsed_s")),"Conditional results changed")
    if private:
        check(json.loads(json.dumps(profiles))==d["profiles"],"Change counts drifted")
    return d


def render(d):
    a = d["analysis"]
    met = "met" if a["passed"] else "missed"
    out = ["# How much of the decline survives randomizing the order of changes?","",
           f"Preserving individual change counts reproduces **{100*a['full']['share']:.2f}%** of "
           f"the observed age contrast in conditional expectation. The [secondary criterion](../RATES.md) "
           f"was **{met}**. The question arose after inspection of the main study. It does not "
           "affect the opportunity gate.","",
           "## Conditional contrasts","",
           "The contrast subtracts the change rate at age nine or older from the rate at age one. "
           "The position control preserves the number of changes at each position. The width "
           "control preserves only the overall count for that width and destination. Each "
           "column reports percentage points except the fraction reproduced, shown as a percent.","",
           "| Omitted | Observed | Position | Width | Observed − position | Position − width | Reproduced | Passed |",
           "| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |"]
    for label,row in zip(("None",*HOMES),(a["full"],*a["omissions"]),strict=True):
        cells = [f"{100*x:+.3f}" for x in row["contrasts"]]
        out.append(f"| {label} | "+" | ".join(cells)+f" | {100*row['share']:.2f}% | {'Yes' if row['passed'] else 'No'} |")
    out.extend(["","Passing requires a positive observed decline, reproduction of at least 75% of "
                "that decline, and a difference between the two controls of at least half of the "
                "decline, overall and after every single omission.","",
                "## Contributions to the pooled rates","",
                "Each cell gives changes divided by exposures as a percentage. Control rates "
                "divide expected counts summed over positions, widths and homes. Expected "
                "exposures and changes can be fractional.","",
                "| Age | Observed | Position | Width | Observed exposures | Position expected | Width expected |",
                "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"])
    for label,block in zip(("1","2","3","4","5–8","9–16","17–32","33–64","65+"),
                           np.array(a["tables"]).transpose(1,0,2),strict=True):
        rates = [f"{100*c/n:.3f}%" if n else "—" for n,c in block]
        counts = [f"{n:,.4g}" if n<1 else f"{n:,.2f}" for n,c in block]
        out.append("| "+" | ".join([label,*rates,*counts])+" |")
    out.extend(["","## Calculation and limits","",
                "A transition at age at least k+1 needs k preceding nonchanges in its own position. "
                "A position of length L transitions has max(0,L−k) eligible sites. Among N slots "
                "with C changes, the chance of k specified nonchanges is choose(N−C,k) divided "
                "by choose(N,k). Conditional on those nonchanges, the chance of a change at the "
                "current slot is C/(N−k). Use the position or the whole width as the population. "
                "Subtract successive cumulative expectations to form the age bins. Arithmetic "
                "retains exact fractions until reporting. A final unobserved visit contributes nothing.","",
                "The controls condition on complete counts that a causal learner cannot know. "
                "Widths reuse the same observations and a rearrangement at one width need not agree "
                "with another. This comparison cannot establish a cause, independence of successive "
                "changes, generalization or a training gain.","",
                f"The diagnostic took {d['cpu_s']:.2f} CPU seconds and {d['elapsed_s']:.2f} elapsed "
                "seconds including private receipt checks, 455,760 chronological revisits and two "
                "exact calculations at each of 5,040 positions. No additional native steps. "
                "The receipt keeps sorted lengths and change totals with no raw bit values or order.","",
                "[Receipt](rates.json) · [Calculation](../rates.py) · [Exhaustive tests](../../tests/test_duration_rates.py)"])
    return "\n".join(out)+"\n"


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    flags = cli.add_mutually_exclusive_group()
    flags.add_argument("--run",action="store_true")
    flags.add_argument("--private",action="store_true")
    args = cli.parse_args()
    if args.run:
        run()
    else:
        write(DEST/"RATES.md",render(audit(args.private)))
        print("Verified conditional change counts")
