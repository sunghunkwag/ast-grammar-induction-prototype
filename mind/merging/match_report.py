"""Report unrestricted matching witnesses and a checked assignment relaxation."""
from fractions import Fraction

import numpy as np

from innovation.report import HOMES


UNIT = 1<<49
SCALE = 1<<20


def _pct(x):
    return f"{float(x):.6f}%"


def _verdict(scores):
    fixed,mixed,upper = scores
    if upper<2:
        return "Excluded"
    if max(fixed,mixed)>=2:
        return "Reached in hindsight"
    return "Unresolved"


def _comparison(a,x,omitted):
    rows = ["## Loss on each destination","",
            "Loss is measured in bits per byte before fallback. Base averages the cheapest whole "
            "query in columns 0–69 at each seed. Separate chooses the cheapest width with no merging. "
            "Proposed chooses the cheapest width after perfect acceptance decisions restricted to the "
            "[previous proposals](VETO.md). Fixed uses the best constructed trajectory across widths. "
            "Mixed uses all 32 constructed trajectories with uniform starting weights. Floor gives a "
            "lower bound on fixed member loss before the mixture rounding allowance.","",
            "| Home | Base | Separate | Proposed | Fixed | Width | Mixed | Floor |",
            "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for i,name in enumerate(HOMES):
        base = a["costs"][:,i,1,:70,2].min(axis=1).mean()/200
        separate,chosen,floor = x["totals"][i].T
        fixed,mixed = map(int,x["costs"][i])
        proposed = min(int(value)-sum(map(int,block[:,0]))
                       for value,block in zip(separate,x["blocks"][i],strict=True))
        width = int(chosen.argmin())+2
        den = 200*UNIT
        rows.append(f"| {name} | {base:.6f} | {int(separate.min())/den:.6f} | "
                    f"{proposed/den:.6f} | {fixed/den:.6f} | {width} | {mixed/den:.6f} | "
                    f"{int(floor.min())/den:.6f} |")
    rows.extend(["","## Sensitivity to leaving out one destination","",
                 "Each row drops all 16 visits to the named home and recomputes the charge. These "
                 "are exact sensitivities to the nine familiar streams. Repeating a bank at 16 seeds "
                 "does not provide independent evidence for new domains.","",
                 "| Home omitted | Fixed savings | Mixed savings | Upper bound | Compared with 2% |",
                 "| --- | ---: | ---: | ---: | --- |"])
    for name,row in zip(HOMES,omitted,strict=True):
        rows.append(f"| {name} | "+" | ".join(map(_pct,row))+f" | {_verdict(row)} |")
    return rows


def _gaps(x):
    b = x["blocks"]
    values = b[...,:4]
    top = values[...,3]
    tied = (values[...,:3]==top[...,None]).sum(axis=-1)
    rows = ["## What the feasible constructions recover","",
            "Each of the 1,728 combinations of home, width and block receives three feasible solutions. "
            "Proposed accepts only profitable original pairs. Greedy scans all positive edges by decreasing "
            "gain with lexicographic tie breaking. Cycle optimizes over edges from cycles of a maximizing "
            "directed assignment. The witness takes the highest gain within each block. Unique wins count "
            "strict wins over the other two constructions. These sums over widths describe the search "
            "and do not measure the savings of a single predictor.","",
            "| Construction | Gain over separate in bits | Blocks tied or best | Unique wins |",
            "| --- | ---: | ---: | ---: |"]
    for k,label in enumerate(("Proposed","Greedy","Cycle")):
        wins = values[...,k]==top
        gain = sum(map(int,values[...,k].flat))/UNIT
        rows.append(f"| {label} | {gain:,.4f} | {wins.sum():,} | {np.count_nonzero(wins&(tied==1)):,} |")
    total = sum(map(int,top.flat))
    dual = sum(map(int,b[...,5].flat))
    slack = Fraction(dual,2*SCALE)-Fraction(total,UNIT)
    rows.extend(["",
        f"Together the witnesses saved {total/UNIT:,.4f} bits across widths. The relaxed gain ceiling "
        f"was {dual/(2*SCALE):,.4f} bits. The remaining {float(slack):,.4f} bits include upward "
        "rounding, the relaxation and any suboptimal construction. They need not be attainable.","",
        "Cycles count directed cycles of length at least three. Odd counts only odd cycles among them. "
        "Pairs count the selected undirected pairs in the witnesses. Width gap sums the difference "
        "between feasible and lower prices over the 32 widths. Best gap compares their separate minima "
        "over widths. Wire is the extra integer rounding allowance for Bayesian averaging. All three "
        "gap and allowance columns are in bits per 200-byte query.","",
        "| Home | Cycles | Odd | Pairs | Width gap | Best gap | Wire |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"])
    for i,name in enumerate(HOMES):
        _,chosen,floor = x["totals"][i].T
        width_gap = sum(int(a)-int(c) for a,c in zip(chosen,floor,strict=True))/UNIT
        best_gap = (int(chosen.min())-int(floor.min()))/UNIT
        cycles,odd,pairs = b[i,:,:,6:].sum(axis=(0,1))
        rows.append(f"| {name} | {cycles:,} | {odd:,} | {pairs:,} | {width_gap:.6f} | "
                    f"{best_gap:.6f} | {x['rounding'][i]} |")
    return rows


def _proof():
    return ["## Why the bound holds","",
            "At width s, each of 4s contexts retains its own history. Sharing changes the two endpoints’ "
            "predictions for one block. The underlying counts used after the block are invariant to "
            "that choice. Disjoint pairs have disjoint affected ticks, so savings add within each block "
            "and across blocks. The first 256 ticks always use separate counts.","",
            "Each undirected saving uses exact wire charges in units of 2⁻⁴⁹ bit. Replace negative gains "
            "with zero and round upward to multiples of 2⁻²⁰ bit. Any matching embeds in a permutation "
            "by swapping its paired endpoints and fixing every unpaired vertex. Its directed objective "
            "is at least twice the actual matching gain. Longer permutation cycles enlarge the feasible "
            "set. In particular, an odd cycle can make the relaxation strict.","",
            "For a rounded matrix A, integer row and column prices obey u[i] + v[j] ≥ A[i,j] for every "
            "entry. Summing along any permutation bounds its objective by the sum of all row and column "
            "prices. Equality on the proposed assignment certifies optimality in the relaxation. Subtract "
            "half this certificate from each width’s separate cost to bound its loss from below. Use "
            "the minimum over widths. The feasible prices come from repricing the constructed forecasts.","",
            "Inside a Bayesian width mixture the exact predictive probabilities telescope to a weighted "
            "average of complete path probabilities. Even allowing arbitrary starting weights, this "
            "cannot exceed the largest path probability. At a tick let m be the smallest integer code "
            "assigned to the observation under any width or possible partner, including staying separate. "
            "An output within one wire unit of the exact posterior can increase the assigned probability "
            "by a factor of at most 1 + 1/m. We subtract the integer ceiling of the base-two log of the "
            "product of these factors once per query and a further 0.001 bit for judge precision.","",
            "The bound covers disjoint pairs at the six fixed boundaries with unchanged counts and "
            "estimator. It excludes different contexts, timing, state updates, overlapping groups, "
            "non-Bayesian reweighting and numerical implementations outside the one-unit allowance."]


def _work(doc,a):
    n = [4*s for s in range(2,34)]
    windows,edges,valid,paired,proposed,ticks = a["work"][:,1].sum(axis=0)
    matched = a["stats"][:,1,:,4].sum()
    assignments = 9*32*6
    combinations = 9*6*sum(v*(v-1)//2 for v in n)
    partners = 9*1344*sum(n)
    tests = 9*6*sum(v*v for v in n)
    prices = 9*32*1600
    return ["## Computation and verification","",
            f"The replay used {doc['cpu_s']:.2f} CPU and {doc['elapsed_s']:.2f} elapsed seconds with "
            f"SciPy {doc['scipy']}. The compressed archive occupies {doc['bytes']:,} bytes. "
            f"The last invocation reused {len(doc['reused'])} of nine home receipts. CPU includes all "
            "reused measurements. Elapsed time covers the final invocation. "
            "The primary experiment and other diagnostics have separate receipts. This calculation "
            "uses the original nine queries and adds no native training.","",
            f"* The fresh primary bank produced {prices*5:,} member codes. Original pairing used "
            f"{windows:,} proposal windows, {edges:,} candidate edges and {proposed:,} proposals. "
            f"There were {valid:,} validation ticks including {paired:,} matched ticks, requiring "
            f"{2*paired:,} validation prices. The post-boundary blocks covered {ticks:,} width ticks "
            f"and {2*matched:,} additional prices for the original pair diagnostics.",
            f"* The enlarged search considered {combinations:,} undirected candidate edges over "
            f"{assignments:,} block assignments. The complete directed matrices have {tests:,} entries "
            f"to check, including self loops. Pricing all partners, including staying separate, "
            f"covered {partners:,} options over 1,344 ticks per width and query.",
            f"* Independent block verification used {2*ticks:,} prices. Whole-query repricing used "
            f"{prices:,} separate and {prices:,} witness prices. Averaging used {prices:,} mixture terms "
            f"and the one-unit check used {prices:,} exact member mass updates. "
            f"The fixed and mixed outputs add {9*1600*2:,} final prices. The public receipt retains "
            "aggregate bounds, equality checks and digests. Reconstructing the edge matrices, dual "
            "inequalities and forecasts requires replay of the original inputs."]


def render(doc,a,x):
    from merging.matching import ratios
    scores,omitted = ratios(a,x)
    fixed,mixed,upper = scores
    lower = max(fixed,mixed)
    verdict = _verdict(scores)
    text = {"Excluded":"Even the bound falls below 2%.",
            "Reached in hindsight":"At least one feasible construction reaches 2% with answer access.",
            "Unresolved":"The upper bound reaches 2% but neither feasible construction does."}
    out = ["# Can changing the proposed pairs rescue the model?","",
           f"**{verdict}.** {text[verdict]} The best constructed fixed width saved {_pct(fixed)} "
           f"and the mixture saved {_pct(mixed)}. The better of those two savings gives a feasible lower estimate of "
           f"**{_pct(lower)}**. The assignment relaxation certifies at most **{_pct(upper)}** charged savings "
           "in the enlarged class. Comparisons use exact fractions before rounding.","",
           "This [exploratory calculation](../MATCHING.md) followed the [acceptance](VETO.md) and "
           "[order](ORDER.md) diagnostics. It allows every context, even an unobserved one, to pair "
           "with any other at its width or stay separate. Choices can use all answers. The common "
           "reference is the cheapest whole query from columns 0–69 with free fallback on every visit. "
           "The denominator is pooled raw loss plus 144 × (5,504 + 51,200 / 65,536) bits. Search is "
           "free in this comparison. No witness can enter a learner or change the [primary decision](RESULTS.md).","",
           *_comparison(a,x,omitted),"",*_gaps(x),"",*_proof(),"",*_work(doc,a),"",
           "[Registration](../MATCHING.md) · [Receipt](matching.json) · [Evidence](matching.npz) · [Code](../matching.py) · [Report generator](../match_report.py)",""]
    return "\n".join(out)
