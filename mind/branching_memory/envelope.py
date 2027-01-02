"""Bound member selection against the actual online uniform comparator."""
from fractions import Fraction
from math import prod

import numpy as np

from carry.prior import MARGIN,ceil_bits
from hiring.controls import check
from innovation.report import HOMES
from innovation.screen import sha
from interleave import mix
from judge import home
from merging.matching import posterior_check
from specialize.score import CHARGE

N = 1600


def floor_codes():
    return 32768//np.maximum(1,np.arange(N)//2)-3


def allowance(codes):
    """Least integer upper bound on cumulative log2((p+1)/p)."""
    values = [int(v) for v in codes]
    check(len(values)>0 and all(1<=v<=65535 for v in values),"Invalid assigned code")
    return ceil_bits(prod(v+1 for v in values),prod(values))


def certify(y,table,ref):
    check(y.shape==(N,) and table.shape==(N,16),"Invalid uniform bank")
    private = mix.mixture(y,table)
    posterior_check(y,table,private)
    check(sha(private,"<u2").encode()==ref["private_tag"] and
          np.array_equal(home.price(y,private[:,None])[0],ref["private_price"]),
          "Private comparator changed")
    assigned = np.where(y,private,65536-private)
    gap = assigned-floor_codes()
    check(np.all(gap>=0),"Observed floor violated")
    return np.array([allowance(assigned),gap.min()],dtype=np.int64)


def verify(a,x):
    limits = x["envelope"]
    check(limits.shape==(9,2) and limits.dtype==np.int64 and np.all(limits[:,0]>=1)
          and np.all(limits[:,0]<=allowance(floor_codes())) and np.all(limits[:,1]>=0)
          and np.all(limits[:,1]<65536),"Bad rounding certificate")
    for w,(k,_) in enumerate(limits):
        for row in a["costs"][:,w,1,:,2]:
            check(Fraction(float(row[117]))-Fraction(float(row[125]))<=4+int(k)+MARGIN,
                  "Member exceeds private envelope")


def totals(a,x,rows):
    d = Fraction()
    gains = [Fraction()]*4
    for w in rows:
        for row in a["costs"][:,w,1,:,2]:
            d += Fraction(float(row[0]))+Fraction(CHARGE)
            best = Fraction(float(row[125]))
            for j,end in enumerate((114,117,118)):
                gains[j] += max(0,Fraction(float(row[:end].min()))-best)
            gains[-1] += 4+int(x["envelope"][w,0])+MARGIN
    check(gains[0]>=gains[1]>=gains[2] and gains[3]>=gains[2],"Nested menu drift")
    return d,gains


def render(d,a,x):
    verify(a,x)
    k = allowance(floor_codes())
    minimum = Fraction(CHARGE)/50
    required = minimum-k-MARGIN
    cap = 4+k+MARGIN
    paid,gains = totals(a,x,range(9))
    omitted = [totals(a,x,[w for w in range(9) if w!=skip]) for skip in range(9)]
    result = "falls below" if cap<minimum else "reaches"
    out = ["# How much can perfect rule selection save over the private mixture?","",
           f"**At most {float(100*gains[-1]/paid):.6f}%** of the original charge on these nine "
           f"queries. Even the more conservative count floor gives {float(100*cap/Fraction(CHARGE)):.6f}% "
           f"of the mandatory program and step charge alone. This {result} 2%. The [gate](RESULTS.md) "
           "is unchanged. All results here are explanatory.","",
           "## Which comparator mattered?","",
           "Each row keeps the original denominator and free fallback on every visit. The first "
           "three entries give hindsight savings from adding the cheapest full mask, using successively "
           "larger reference sets. The last row bounds possible savings against the complete Base. "
           "It may be loose because another reference can already beat Private.","",
           "| Reference | Bits | Charged savings | Drop one home |",
           "| --- | ---: | ---: | ---: |"]
    labels = ["Previous 0–113","With fixed branches 0–116","With Private 0–117, primary",
              "Upper bound from Private alone"]
    for i,label in enumerate(labels):
        vals = [100*v[i]/den for den,v in omitted]
        out.append(f"| {label} | {float(gains[i]):.7f} | {float(100*gains[i]/paid):.10f}% | "
                   f"[{float(min(vals)):.10f}%, {float(max(vals)):.10f}%] |")
    out.extend(["","## Why adaptive histories still have a ceiling","",
                "Take each causal rule's sequence of wire probabilities on the observed query. "
                "Every rule may change its own memory at every step. The ideal online Bayesian "
                "mixture starting with equal weights assigns the arithmetic mean of the 16 joint "
                "likelihoods to the entire sequence. This follows by cancellation of consecutive "
                "posterior normalizers. Any single member can therefore beat that ideal mixture "
                "by at most log₂(16) = 4 bits. This includes a member chosen after disclosure.","",
                "For every bit we checked the actual Private output against the exact posterior "
                "using integer prefix products. If p is Private’s wire code assigned to the outcome, "
                "the ideal assigned code is at most p + 1. The rounding allowance is the least "
                "integer k with ∏(p + 1) ≤ 2ᵏ ∏p over the query. The cap adds k and 0.001 bit "
                "of tariff tolerance to four bits. Each observed row below applies to all 16 "
                "seeds sharing its query. Slack is the minimum observed code above the floor.","",
                "| Home | Slack | Allowance, bits | Cap, bits | Private loss | Best member loss |",
                "| --- | ---: | ---: | ---: | ---: | ---: |"])
    for w,name in enumerate(HOMES):
        charge,slack = x["envelope"][w]
        row = a["costs"][0,w,1,:,2]
        out.append(f"| {name} | {slack} | {charge} | {charge+4.001:.3f} | {row[117]:.5f} | {row[125]:.5f} |")
    out.extend(["","## Conditional bound at this horizon","",
                "At bit t, each position in any profile has fewer than max(1, ⌊t/2⌋) preceding "
                "updates because the first group is neutral and the narrowest group has two bits. "
                "The half counts bound the unrounded probability of either outcome from below. "
                "Convex averaging preserves the minimum. We allow three wire units for rounding "
                "and check p ≥ ⌊32768 / max(1, ⌊t/2⌋)⌋ − 3 on every observed tick.","",
                f"For any 1,600-bit query satisfying this floor and the posterior tolerance the "
                f"rounding allowance is at most {k} bits. Thus one of 16 members can save at most "
                f"{float(cap):.3f} bits, whereas even a zero raw pooled loss requires "
                f"{float(minimum):.6f} bits per visit on average. With the same conditions, selecting "
                f"among K members against their uniform mixture would require log₂ K ≥ "
                f"{float(required):.6f} before counting raw pooled loss. This necessary condition "
                "does not predict success. Enlarging an enumerable menu also increases work.","",
                "A mechanism producing a new prediction outside the parallel bank or changing "
                "history in ways absent from every member evades this particular argument. The "
                "bound makes no claim about the cost of a practical implementation or generalization "
                "to other horizons. The private comparator has access only to earlier outcomes.","",
                "Costs are included in the [diagnostic](DIAGNOSTIC.md), including 14,400 additional "
                "posterior checks, 230,400 private mixture terms and 23,400 private prefix prices. "
                "Public replay recomputes the caps and comparisons. Checking the actual wire "
                "inequalities requires the original streams.","",
                "[Design](../ENVELOPE.md) · [Code](../envelope.py) · [Receipt](diagnostic.json)"])
    return "\n".join(out)+"\n"
