"""Recompute clock and capacity comparisons using only the published aggregates."""
from fractions import Fraction
from math import sqrt
from statistics import stdev

import numpy as np

from innovation.report import HOMES
from specialize.score import CHARGE

RULES = ("Online","Local","Neutral","Rotated","No relative","No spread","No age","No direct","No bits","Recency","Frequency")
COMPONENTS = ("Count","Identity given count","Wire residue","Wire total")


def summary(values):
    """Each cell is a paired home × historical panel contrast."""
    panel = values.mean(axis=0)
    home = values.mean(axis=1)
    mean = float(panel.mean())
    half = 2.3646242515927844*stdev(panel.tolist())/sqrt(8)
    omit = (home.sum()-home)/8
    return (f"{mean:+.6f} | [{mean-half:+.6f}, {mean+half:+.6f}] | "
            f"[{omit.min():+.6f}, {omit.max():+.6f}]")


def observations(out,values,names):
    label = " | ".join(names)
    for kind,rows,idx in (("Home",values.mean(axis=1),HOMES),
                          ("Panel",values.mean(axis=0),range(1,9))):
        out += ["",f"| {kind} | {label} |","| --- |"+" ---: |"*len(names)]
        for name,row in zip(idx,rows,strict=True):
            out.append(f"| {name} | "+" | ".join(f"{v:+.6f}" for v in row)+" |")


def passes(v):
    home = v.mean(axis=1)
    return (home.mean(axis=0)>0).all() and ((home.sum(axis=0)-home)>0).all()


def contrasts(x):
    """Savings over all complete words, then in the two final-bit windows."""
    prices = x["prices"]
    size = x["counts"][...,0]*x["widths"][...,None]/8
    rows = []
    for timing in (slice(None),slice(1),slice(1,None)):
        v = prices[:,:,timing].sum(axis=2)
        u = size[:,:,timing].sum(axis=2)
        delta = (v[:,:,1:]-v[:,:,:1])/u[...,None,None]
        remainder = delta[...,2]-delta[...,0]-delta[...,1]
        rows.append(np.concatenate((delta[...,:2],remainder[...,None],delta[...,2:]),axis=-1))
    return rows


def costs(d,x):
    rows = contrasts(x)
    status = "passed" if all(passes(rows[k][:,:,[0,3,4],1]) for k in (0,2)) else "failed"
    out = ["# Does timing help predict which value will come back?", "",
           f"The [identity comparison](../SCREEN.md) **{status}**. Gaps must reduce conditional identity loss "
           "against Rotated, No relative and Online for the full query and after byte 25, "
           "including every single destination omission.","",
           "For each home and historical panel, choose the Gaps width with lowest support "
           "loss. Use that width for every comparison on a fresh query. First price the previous "
           "number of appearances of the next word. Then price the word given that count. "
           "Both terms use ideal probabilities. The wire residue is the remaining difference "
           "in recorded bit costs. Within a count, Gaps can alter the probability of the "
           "realized word only if it appeared at least twice and another value appeared "
           "equally often. A tie alone need not lead to distinct multipliers.","",
           "Positive values favor Gaps, in bits per complete byte. Count each complete word "
           "in the window in which its final bit was revealed. Omit partial tails. The primary "
           "comparison instead uses all bits and a mixture of widths. Weight each home and panel "
           "equally. Brackets give descriptive 95% paired t intervals over eight historical "
           "panels and ranges after excluding one destination. Repeated observations on the "
           "same nine queries are dependent."]
    for name,vals in zip(("Overall","Through byte 25","After byte 25"),rows,strict=True):
        out += ["",f"## {name}","","| Comparator | Component | Savings | Panel 95% | Drop one home |",
                "| --- | --- | ---: | ---: | ---: |"]
        for i,control in enumerate(RULES):
            for j,component in enumerate(COMPONENTS):
                out.append(f"| {control} | {component} | {summary(vals[:,:,i,j])} |")
        out += ["","### Conditional identity savings by home and panel"]
        observations(out,vals[...,1],RULES)
    out += ["","## Group coverage","",
            "Each column counts a subset of the preceding column in that window. Known "
            "means at least one earlier appearance. Eligible means at least two. Tied means "
            "eligible with another candidate at the same exact count.","",
            "| Home | Width by panel | Early all | Known | Eligible | Tied | Later all | Known | Eligible | Tied | Tail bits |",
            "| --- | --- |"+" ---: |"*9]
    for name,w,c in zip(HOMES,x["widths"],x["counts"],strict=True):
        values = " | ".join(str(n) for n in c.sum(axis=0).flat)
        out.append(f"| {name} | {', '.join(map(str,w))} | {values} | {(1600%w).sum()} |")
    n = x["counts"][...,0].sum()
    bits = int((x["counts"][...,0].sum(axis=2)*x["widths"]).sum())
    _,known,eligible,tied = x["counts"].sum(axis=(0,1,2))
    out += ["",f"Across 72 home and panel combinations, {n:,} complete words covered "
            f"{bits:,} of 115,200 bits. Repeated width choices reuse observations. "
            f"Of {known:,} returns, {eligible:,} had an earlier completed interval and "
            f"{tied:,} also had a competitor of equal count ({100*tied/n:.2f}% of all complete words).","",
            "## Replay checks","",
            "Sparse sequential replay matched all 1,152 support and 1,296 query member "
            "digests, 72 support and 81 query mixture paths and associated prices. A state "
            "copy at bit 648 reproduced all remaining 952 forecasts and final state. The "
            "12 control paths for seeds 1–8 and the final removal matched the query archive. "
            "Another reconstruction checked twelve complete-word paths bit by bit at the selected "
            "width, including prior counts, individual waits, online updates and wire rounding.","",
            f"Producing this report and the [capacity analysis](CAPACITY.md) used {d['cpu_s']:.2f} "
            f"CPU seconds in {d['elapsed_s']:.2f} elapsed seconds, including the private primary audit. "
            "[Receipt](diagnostic.json) · [Prices](diagnostic.npz) · [Reproduction](../REPRODUCE.md)",""]
    return "\n".join(out)


def caps(a,x):
    floors = x["bounds"].min(axis=1)
    totals = []
    for w in range(9):
        raw = a["costs"][:,w,1,:,2]
        paid = sum(Fraction(float(v))+Fraction(CHARGE) for v in raw[:,0])
        savings = np.zeros((3,2),dtype=object)
        for base in raw[:,:195].min(axis=1):
            for k,j in np.ndindex(3,2):
                loss = Fraction(int(floors[w,k,j]),1_000_000)
                savings[k,j] += max(0,Fraction(float(base))-loss)
        totals.append((paid,savings))

    def ratio(group):
        fees,benefit = map(sum,zip(*group,strict=True))
        return (100*benefit/fees).astype(float)
    return ratio(totals),np.stack([ratio(totals[:w]+totals[w+1:]) for w in range(9)])


def capacity(a,x):
    total,omit = caps(a,x)
    verdict = "below" if total[2,1]<2 else "at or above"
    gap = x["gaps"].max(axis=(0,1))/1e6
    out = ["# What could a better return clock recover?", "",
           f"The fixed-factor wire ceiling is **{total[2,1]:.6f}%**, {verdict} the 2% threshold. "
           "These are upper bounds on savings using the answers. Only the [causal foreign "
           "fit](RESULTS.md) can authorize implementation.","",
           "Allow a separate best width on each whole query and free fallback to Base. "
           "Use the original denominator and remove destinations only from scoring. "
           "Cell grants the correct clock cell at every complete word. Status grants "
           "only whether the word has appeared at least twice. In each case retain the unadjusted private "
           "word masses within the chosen class. For a partial tail grant the best conditional "
           "probability of its prefix. Fixed covers every constant table of factors in "
           "[128,32768] per width and query, retaining the registered cells. It grants free "
           "cell choice on a partial tail. In the fixed relaxation, the factor for counts "
           "zero and one is also free. Unlike the exact count used in the identity test, "
           "a cell can separate equal counts and combine different counts.","",
           "| Included | Cell ideal | Cell wire | Status ideal | Status wire | Fixed ideal | Fixed wire |",
           "| --- |"+" ---: |"*6]
    for name,row in zip(["All",*[f"Omit {h}" for h in HOMES]],[total,*omit],strict=True):
        out.append(f"| {name} | "+" | ".join(f"{v:.6f}%" for v in row.flat)+" |")
    out += ["","## Construction","",
            "For each complete word, split ideal loss into identity given its cell and "
            "the negative log probability of the cell. Several counts can share one cell. "
            "The second term is convex in log factors. A numerical fit gives an integer "
            "witness. At that point enclose each derivative by integer division and minimize "
            "the tangent over the log factor box. The proof does not assume convergence. "
            "Log ratios use outward bounds at 10⁻¹² bit resolution.","",
            "To account for bit rounding, add δ = 1/65,536 to each group probability. "
            "Writing a for observed base mass, m for total base mass in the cell and T "
            "for total mass, the shifted loss is −log₂((a/m) 2^(−x) + δ) where x is the "
            "cell loss. Its chord on [0, log₂(1 + 256(T−m)/m)] is a lower bound by "
            "concavity. Use downward slopes and intercepts, including negative intercepts. "
            "Apply the same tangent check to the convex sum of weighted cell losses. "
            f"Maximum complete-group gaps between witness and plane were {gap[0]:.6f} bits "
            f"for ideal loss and {gap[1]:.6f} for the shifted chord objective. The latter "
            "excludes relaxation error from the chord and the remaining rounding allowance.","",
            "Keep the stronger of the fixed and cell floors. Subtract 0.037 bits from "
            "shifted floors, multiply by 15/16 and subtract 0.038 including tariff tolerance "
            "as in the [wire derivation](../../copula/results/WIRE.md). Exact integer "
            f"prefix likelihoods checked {x['checked'].sum():,} posterior decisions within one "
            "wire unit. The hypothetical extension requires the same tolerance. The fixed "
            "bound leaves changing the factors online or changing the private masses open.","",
            "[Protocol](../SCREEN.md) · [Convex certificate](../../spectrum/BOUND.md) · [Code](../capacity.py) · [Costs and coverage](FACTORS.md)",""]
    return "\n".join(out)


def reports(d,a,x):
    from gaps import identity
    return {"IDENTITY.md":identity.report(a,x),"FACTORS.md":costs(d,x),"CAPACITY.md":capacity(a,x)}
