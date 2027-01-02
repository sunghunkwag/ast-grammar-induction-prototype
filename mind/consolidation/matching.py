"""Post hoc standardization of the local credit and size contrasts."""
from fractions import Fraction
from itertools import combinations
import json
from math import fsum

import numpy as np

from consolidation import validation
from hiring.controls import check
from innovation.report import HOMES
from pooling.tables import _UNIT
from renewal.report import write
from specialize.score import CHARGE

# High minus low. Hold the other two binary features fixed within home and width.
CONTRASTS = (("Credit",4,(0,1,2,3)),("Credit, 1–3",4,(0,2)),("Credit, 4+",4,(1,3)),
             ("Size",1,(0,2,4,6)))


def match(x,flag,cells):
    """Sufficient statistics per home. Fraction avoids overflow and early rounding."""
    rows = []
    for counts,prices in zip(x["counts"],x["prices"],strict=True):
        a,b = Fraction(),Fraction()
        available = used = strata = 0
        for s,(n,p) in enumerate(zip(counts,prices,strict=True),2):
            for i in cells:
                j = i+flag
                ni,nj = int(n[i]),int(n[j])
                available += s*(ni+nj)
                overlap = min(ni,nj)
                if overlap:
                    used += s*overlap
                    strata += 1
                    def value(k):
                        return int(p[k,1])-int(p[k,0])
                    a += Fraction(value(i)*overlap,ni)
                    b += Fraction(value(j)*overlap,nj)
        rows.append((available,used,strata,a,b))
    return rows


def rates(rows):
    total,n,strata,a,b = map(sum,zip(*rows,strict=True))
    check(0<=2*n<=total and strata<=n,"Invalid overlap")
    if not n:
        return total,n,strata,None,None,None
    den = n*_UNIT
    return total,n,strata,a/den,b/den,(b-a)/den


def checks():
    # One imbalanced cell at width 2, one unmatched cell, one balanced at width 3.
    c = np.zeros((1,2,8),dtype=np.int64)
    c[0,0,[0,4,1]] = [1,2,3]
    c[0,1,[2,6]] = 1
    p = np.zeros((1,2,8,2),dtype=np.uint64)
    p[0,0,[0,4,1]] = [[2,1],[4,8],[4,80]]
    p[0,1,[2,6]] = [[1,3],[4,1]]
    x = dict(counts=c,prices=p*_UNIT)
    result = rates(match(x,*CONTRASTS[0][1:]))
    check(result==(18,5,2,Fraction(1,5),Fraction(-1,5),Fraction(-2,5)),"Pair weighting drift")
    check(rates(match(x,*CONTRASTS[2][1:]))==(6,0,0,None,None,None),"Unpaired leakage")
    check(rates(match(x,*CONTRASTS[3][1:]))[:3]==(18,2,1),"Incorrect size pairing")


def precision(a):
    d = json.loads((validation.DEST/"summary.json").read_text())
    q = a["costs"][:,:,1,:,2]
    base = q[:,:,:107].min(axis=2)
    oracle = q[:,:,114]
    check(np.all(oracle<=q[:,:,107]),"Hindsight price exceeds fitted rule")
    gain = np.maximum(base-oracle,0)
    paid = fsum(q[:,:,0].flat)+base.size*CHARGE
    value = fsum(gain.flat)
    check(value==d["pooled"]["gain_bits"] and paid==d["pooled"]["paid_bits"],"Primary totals drift")
    k = "opportunity_pct"
    def interval(name):
        pair = d[name][k]
        return f"[{pair['lower']:.11f}, {pair['upper']:.11f}]"
    out = ["## Magnitude of the primary result","",
           "The frozen [report](RESULTS.md) rounds both descriptive intervals to zero. "
           f"The saving was {value:.10f} bits over {paid:.6f} charged bits "
           f"({100*value/paid:.11f}%). Paired 95% t intervals in percent were "
           f"{interval('paired_95')} across 16 seeds and {interval('grouped_95')} across "
           "eight historical panels. All reused the same nine queries. The interval measures "
           "variation under repeated fits on those queries.","",
           f"The transferred rule itself strictly beat the cheapest of the first 107 paths on "
           f"{np.sum(q[:,:,107]<base)} of 144 visits. The following destinations account for "
           "all strict improvements when a mask can be chosen after seeing the full query.","",
           "| Destination | Winning visits | First best mask | Bits saved |",
           "| --- | ---: | ---: | ---: |"]
    for w in np.flatnonzero(gain.sum(axis=0)):
        out.append(f"| {HOMES[w]} | {np.count_nonzero(gain[:,w])} | "
                   f"{a['grid'][w,1].argmin()} | {fsum(gain[:,w]):.10f} |")
    return out


def render(a,x):
    out = ["# Does profile size explain the negative credit gap?","",
           "This [post hoc analysis](../MATCHING.md) follows the [third-group test](VALIDATION.md). "
           "The outcome is the saving in bits per tick from keeping the tested vector for one "
           "group. Positive favors keeping. Within each home, width and validation assignment "
           "(stay or return), compare the two states of one feature at a fixed value of the other. "
           "Credit compares positive with nonpositive verdicts. Size compares 4+ prior groups "
           "with 1–3. Neither is randomly assigned.","",
           "Give both sides of each pair the same weight, equal to the smaller observed tick count. "
           "Keep the full cell mean on each side. Coverage is twice the weight divided by all "
           "relevant ticks. Strata count pairs with overlap. All widths overlap on the same queries. "
           "Omission ranges recompute the weighted difference on all 9 and 36 subsets respectively. "
           "A dash indicates no overlap.","",
           "| Contrast | Strata | Ticks per side | Coverage | Low | High | High − low | Drop one | Drop two |",
           "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    summaries = []
    def fmt(v):
        return "—" if v is None else f"{float(v):+.7f}"
    for name,flag,cells in CONTRASTS:
        rows = match(x,flag,cells)
        total,n,k,lo,hi,gap = rates(rows)
        check(total==int((x["counts"][:,:,list(cells)+[i+flag for i in cells]]*
                         np.arange(2,34)[None,:,None]).sum()),"Changed population")
        def span(number):
            values = [rates([r for i,r in enumerate(rows) if i not in skip])[-1]
                      for skip in combinations(range(9),number)]
            check(all(v is not None for v in values),"Empty paired coverage")
            return f"[{fmt(min(values))}, {fmt(max(values))}]"
        out.append(f"| {name} | {k:,} | {n:,} | {200*n/total:.2f}% | {fmt(lo)} | {fmt(hi)} | "
                   f"{fmt(gap)} | {span(1)} | {span(2)} |")
        summaries.append([fmt(rates([r])[-1]) for r in rows])
    out.extend(["","### Within-destination differences","",
                "| Destination | Credit | Credit, 1–3 | Credit, 4+ | Size |","| --- | ---: | ---: | ---: | ---: |"])
    for name,values in zip(HOMES,zip(*summaries,strict=True),strict=True):
        out.append("| "+" | ".join((name,*values))+" |")
    out.extend(["","Matching addresses composition across recorded strata. It leaves exact history, "
                "assignment selection and unobserved heterogeneity uncontrolled. It provides no new "
                "transfer evidence and changes no thresholds.","",*precision(a),"",
                "[Code](../matching.py) · [Prices](validation.npz) · [Primary evidence](paths.npz)"])
    return "\n".join(out)+"\n"


if __name__=="__main__":
    checks()
    _,a,x = validation.audit()
    write(validation.DEST/"MATCHING.md",render(a,x))
