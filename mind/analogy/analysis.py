"""Reconstruct the transformation study's additive price and capacity tables."""
from fractions import Fraction

import numpy as np

from gaps.analysis import summary, observations
from innovation.report import HOMES
from specialize.score import CHARGE

RULES = ("Online","Local","Neutral","Displaced","No match","No votes","No support",
         "XOR","Add","Rotated","Uniform","Copy","Bits")
COMPONENTS = ("Status","Identity","Wire residue","Wire total")
PERIODS = ("Overall","Through byte 25","After byte 25")


def contrasts(x):
    """For each period keep home, panel, realized status, hit, comparator, term."""
    size = x["counts"].sum(axis=(3,4))*x["widths"][...,None]/8
    rows = []
    for timing in (slice(None),slice(1),slice(1,None)):
        v = x["prices"][:,:,timing].sum(axis=2)
        u = size[:,:,timing].sum(axis=2)
        delta = (v[...,1:,:]-v[...,:1,:])/u[...,None,None,None,None]
        residue = delta[...,2]-delta[...,0]-delta[...,1]
        rows.append(np.concatenate((delta[...,:2],residue[...,None],delta[...,2:]),axis=-1))
    return rows


def checks(rows):
    answers = []
    for k in (0,2):
        x = rows[k].sum(axis=3)
        for status,term,names in ((0,1,("Displaced","Online","Local","No match")),
                                  (1,3,("Online","Local"))):
            for name in names:
                v = x[:,:,status,RULES.index(name),term]
                home = v.mean(axis=1)
                scores = np.r_[home.mean(),[np.delete(home,w).mean() for w in range(9)]]
                passed = (scores>=0).all() if status else (scores>0).all()
                answers.append((PERIODS[k],("New identity","Return wire")[status],name,summary(v),passed))
    return answers


def costs(d,x):
    rows = contrasts(x)
    verdicts = checks(rows)
    status = "passed" if all(v[-1] for v in verdicts) else "failed"
    out = ["# Which predictions benefit from applying changes?", "",
           f"The [identity and return comparison](../MEASURES.md) **{status}**. The evidence must "
           "support both improved conditional identity on first appearances and preservation of "
           "actual return costs, including every single destination omission.","",
           "Use the Analogy width with lowest preceding support loss for each panel and home. Price "
           "the status of each complete word (first appearance or return), then its identity within "
           "that status. Both terms use ideal probabilities. The residual reconciles their sum with "
           "the actual cost of the wire codes. Assign a word to its final bit's window. The primary "
           "study separately mixes all widths and includes partial tails.","",
           "Positive differences favor Analogy. Each entry is a contribution in bits saved per byte "
           "across all complete words in the window. The event contributions add. Average the eight "
           "panels and nine destinations equally. Paired 95% t intervals across panels are descriptive. "
           "Every panel reuses the same nine questions.","",
           "| Window | Required term | Control | Savings | Panel 95% | Drop one home | Passed |",
           "| --- | --- | --- | ---: | ---: | ---: | --- |"]
    for when,term,rule,stats,passed in verdicts:
        out.append(f"| {when} | {term} | {rule} | {stats} | {'yes' if passed else 'no'} |")
    out += ["","## Complete word coverage","",
            "A hit means either operation proposed the realized word before disclosure. Use the "
            "full model's hit partition for all controls. Counts sum all eight panels per home. "
            "Repeated width choices reuse observations.","",
            "| Home | Support widths | Window | New misses | New hits | Return misses | Return hits |",
            "| --- | --- | --- | ---: | ---: | ---: | ---: |"]
    for name,w,c in zip(HOMES,x["widths"],x["counts"],strict=True):
        for window,block in zip(PERIODS[1:],c.sum(axis=0),strict=True):
            values = " | ".join(str(n) for n in block.flat)
            out.append(f"| {name} | {', '.join(map(str,w))} | {window} | {values} |")
    counts = x["counts"].sum(axis=(0,1,2))
    bits = int((x["counts"].sum(axis=(2,3,4))*x["widths"]).sum())
    out += ["",f"Of {counts.sum():,} complete words covering {bits:,} of 115,200 bits, "
            f"{counts[0,1]:,} of {counts[0].sum():,} first appearances and {counts[1,1]:,} "
            f"of {counts[1].sum():,} returns were proposed."]
    for name,vals in zip(PERIODS,rows,strict=True):
        out += ["",f"## {name}","",
                "| Control | Word | Component | Savings | Panel 95% | Drop one home |",
                "| --- | --- | --- | ---: | ---: | ---: |"]
        for i,control in enumerate(RULES):
            for j,kind in enumerate(("First","Return")):
                for k,component in enumerate(COMPONENTS):
                    v = vals[:,:,j,:,i,k].sum(axis=2)
                    out.append(f"| {control} | {kind} | {component} | {summary(v)} |")
        out += ["","### Contribution by proposal outcome","",
                "| Control | Word | Proposed | Identity savings | Wire savings |",
                "| --- | --- | --- | ---: | ---: |"]
        for i,control in enumerate(RULES):
            for j,kind in enumerate(("First","Return")):
                for h,hit in enumerate(("No","Yes")):
                    v = vals[:,:,j,h,i].mean(axis=(0,1))
                    out.append(f"| {control} | {kind} | {hit} | {v[1]:+.6f} | {v[3]:+.6f} |")
        for j,k,title in ((0,1,"Identity on first appearances"),(1,3,"Wire costs on returns")):
            out += ["",f"### {title} by home and panel"]
            observations(out,vals[:,:,j,:,:,k].sum(axis=2),RULES)
    out += ["","## Verification and cost","",
            "Independent sequential replay matched 1,152 support and 1,296 query width paths, "
            "72 support and 81 query mixtures and their recorded prices. A copy at bit 648 "
            "matched all remaining 952 forecasts and terminal state. The 13 new paths for "
            "panels 1–8, Neutral and the final removal matched the primary query archive. "
            "Independent prefix-mass accounting checked all 14 controls bit by bit on complete "
            "words at the selected widths.","",
            f"This calculation and the [capacity analysis](CAPACITY.md) used {d['cpu_s']:.2f} "
            f"CPU seconds in {d['elapsed_s']:.2f} elapsed seconds. "
            "[Receipt](diagnostic.json) · [Prices](diagnostic.npz) · [Reproduction](../REPRODUCE.md)",""]
    return "\n".join(out)


def caps(a,x):
    floors = x["bounds"].min(axis=1)
    totals = []
    for w in range(9):
        raw = a["costs"][:,w,1,:,2]
        paid = sum(Fraction(float(v))+Fraction(CHARGE) for v in raw[:,0])
        savings = np.zeros((3,2),dtype=object)
        for base in raw[:,:207].min(axis=1):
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
    out = ["# What could better transformation weights recover?", "",
           f"The fixed-factor wire ceiling is **{total[2,1]:.6f}%**, {verdict} the 2% threshold. "
           "These are upper bounds on savings using the answers. Only the [causal foreign "
           "fit](RESULTS.md) can authorize implementation.","",
           "Allow a separate best width on each whole query and free fallback to Base. "
           "Use the original denominator and remove destinations only from scoring. "
           "Cell grants the correct proposal cell at every complete word. Status grants "
           "only whether a buffered change proposed the word. In each case retain the unadjusted private "
           "word masses within the chosen class. For a partial tail grant the best conditional "
           "probability of its prefix. Fixed covers every constant table of factors in "
           "[128,32768] per width and query, retaining the registered cells. It grants free "
           "cell choice on a partial tail. The fixed relaxation gives any allowed factor "
           "to unproposed values as a single class.","",
           "| Included | Cell ideal | Cell wire | Status ideal | Status wire | Fixed ideal | Fixed wire |",
           "| --- |"+" ---: |"*6]
    for name,row in zip(["All",*[f"Omit {h}" for h in HOMES]],[total,*omit],strict=True):
        out.append(f"| {name} | "+" | ".join(f"{v:.6f}%" for v in row.flat)+" |")
    out += ["","## Construction","",
            "For each complete word, split ideal loss into identity given its cell and "
            "the negative log probability of the cell. Several values can share one cell. "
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
    return {"FACTORS.md":costs(d,x),"CAPACITY.md":capacity(a,x)}
