"""Render the two nested age relaxations and their limitations."""
import numpy as np

from duration.partition import NAMES,ratios,_UNIT
from innovation.report import HOMES


def render(d,a,x):
    pooled,omissions = ratios(a,x)
    conclusion = ("The enlarged class still falls below 2%." if pooled[-1]<2 else
                  "The bound leaves 2% possible in this enlarged class.")
    out = ["# How much does the choice of age bins matter?","",
           f"**{float(pooled[-1]):.6f}%** is an upper bound on additional charged savings for fixed "
           f"partitions chosen separately for each position and query. {conclusion} "
           "Only the [primary search](RESULTS.md) governs eligibility.","",
           "## Savings with free fallback","",
           "Use the cheapest whole-query trajectory among columns 0–83 on each visit as reference. "
           "The denominator is the original pooled charge. All rows allow hindsight and waive the "
           "cost of search and specifying the answers. The nine-group row varies the width and "
           "the original eight cut bits. Common allows every possible cut, shared by all positions "
           "at one width. Separate gives each position its own cuts. In both cases counts remain "
           "private to the position. The uniform mixtures combine the 32 individually optimized "
           "trajectories. Each ceiling covers arbitrary starting weights on all fixed trajectories "
           "in its class, updated by Bayesian conditioning.","",
           "| Analyst choice | Savings | Drop one destination | Without weather |",
           "| --- | ---: | ---: | ---: |"]
    for i,(name,r) in enumerate(zip(NAMES,pooled,strict=True)):
        vals = [float(o[i]) for o in omissions]
        out.append(f"| {name} | {float(r):.6f}% | [{min(vals):.6f}%, {max(vals):.6f}%] | {vals[3]:.6f}% |")
    out.extend(["","## Best single width on each 200-byte query","",
                "Costs are bits before fallback or program charges. Parentheses show the first "
                "minimizing width in bits. Allowance is the rounded-up likelihood advantage in "
                "bits for a one-unit output tolerance. The last column gives the mean number of "
                "cuts per position at the best separate width.","",
                "| Destination | Nine groups | Common | Separate | Allowance | Cuts |",
                "| --- | ---: | ---: | ---: | ---: | ---: |"])
    for w,name in enumerate(HOMES):
        cells = []
        for price in x["totals"][w].T:
            s = int(price.argmin())+2
            cells.append(f"{int(price.min())/_UNIT:.3f} ({s})")
        i = s*(s-1)//2-1
        count = sum(int(v).bit_count() for v in x["separate"][w,i:i+s])
        out.append("| "+" | ".join([name,*cells,str(x["rounding"][w]),f"{count/s:.2f}"])+" |")
    totals = x["totals"].min(axis=1).astype(float)/_UNIT
    finer,individual = -np.diff(totals,axis=1).mean(axis=0)
    out.extend(["",f"Averaged over the nine queries before fallback, refining the bins saved "
                f"{finer:.3f} bits, then allowing a separate partition for each position saved "
                f"another {individual:.3f} bits. Each stage can change the best width.","",
                "## How the bound was checked","",
                "There are 2⁶⁴ partitions of capped ages 1 through 65. Each interval can be "
                "priced independently because only earlier observations within it affect its counts. "
                "For each last age, minimize over possible starts of the last interval plus the "
                "optimal price for earlier ages. The earliest start wins ties. Each position has "
                "a neutral first observation. Both optimal partitions were replayed chronologically. "
                "The restricted prices match all 73,728 width and mask costs. The "
                "2,304 width mixtures reproduce the original query hashes and prefix prices.","",
                "The likelihood of an exact Bayesian mixture is a weighted average of trajectory "
                "likelihoods. Its maximum is bounded by the best fixed member. At any tick the "
                "assigned probability in wire units is at least the minimum m over all allowed "
                "intervals and widths. Rounding can multiply the likelihood by at most (m+1)/m "
                "at that tick. Integer cross multiplication bounds the product over time. Another "
                "0.001 bit per query covers the verified tariff precision. The two reported mixtures "
                "were checked against exact posterior products for all 28,800 predictions. The bound "
                "assumes at most one unit of output error. It leaves open dynamic changes to the "
                "partition, alternative hazard laws and dependence between positions.","",
                "## Work","",
                f"The replay took {d['cpu_s']:.2f} CPU seconds and {d['elapsed_s']:.2f} elapsed seconds "
                f"with {len(d['reused'])} of nine query checkpoints reused. It includes input and "
                "primary receipt checks, the replay, the search and the tariff check. Separate "
                "report and audit invocations are outside this timing.","",
                "| Work | Count |","| --- | ---: |",
                f"| Noninitial exposures across widths | {9*50640:,} |",
                f"| Interval prices | {x['terms'].sum():,} |",
                f"| Dynamic programming candidates | {9*(32+560)*2145:,} |",
                f"| Restricted interval lookups including padding | {9*32*256*9:,} |",
                f"| Restricted width prices checked bit by bit | {9*32*256*1600:,} |",
                f"| Restricted mixture terms | {9*32*256*1600:,} |",
                f"| Selected partition replay ticks | {9*32*2*1600:,} |",
                f"| Optimized mixture terms | {9*32*2*1600:,} |",
                f"| Wire tariffs checked | {65535:,} |","",
                "[Registration](../PARTITION.md) · [Search](../intervals.py) · [Replay](../partition.py) · "
                "[Receipt](partition.json) · [Prices and cuts](partition.npz)"])
    return "\n".join(out)+"\n"
