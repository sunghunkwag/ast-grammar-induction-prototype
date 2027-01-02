"""Recompute event, timing and capacity comparisons using only the published aggregates."""
from fractions import Fraction
from math import sqrt
from statistics import stdev

import numpy as np

from innovation.report import HOMES
from novelty import timing
from specialize.score import CHARGE

RULES = ("Foreign","Online","Local","Prefix","Private novelty","Private returns")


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


def events(d,x):
    widths,counts,prices = x["widths"],x["counts"],x["prices"]
    units = counts.sum(axis=-1)*widths/8
    savings = (prices[...,1:]-prices[...,:1])/units[...,None,None]
    means = savings.mean(axis=(0,1))
    out = ["# Which groups account for transfer?", "",
           f"Against private online learning, first appearances contributed {means[0,0]:+.6f} "
           f"and returns {means[1,0]:+.6f} bits saved per complete byte. "
           "Positive differences favor foreign training.","",
           "For each historical panel and home, select the lowest-loss width for the foreign "
           "rule on the preceding support. Compare all rules at that same width on a fresh query. "
           "The first appearance or return label is determined only after the word is complete. "
           "Each contribution divides total savings on the named events by **all** complete bytes. "
           "These two terms add to the complete-word comparison even for a panel with no returns. "
           "The [primary forecast](RESULTS.md) instead mixes all 16 widths online and includes "
           "the partial group.","",
           "Every destination and panel receives equal weight. The same outcomes recur for the two "
           "seeds in a panel. Brackets show descriptive 95% paired t intervals over eight panels "
           "and the range after omitting one destination at a time."]
    for label,vals in (("First appearances",savings[:,:,0]),("Returns",savings[:,:,1]),
                       ("All complete groups",savings.sum(axis=2))):
        out += ["",f"## {label}","","| Comparator | Savings | Panel 95% | Drop one home |",
                "| --- | ---: | ---: | ---: |"]
        for j,name in enumerate(RULES[1:]):
            out.append(f"| {name} | {summary(vals[:,:,j])} |")
        observations(out,vals,RULES[1:])
    out += ["","## Coverage","",
            "| Home | Support choices by panel | First | Returns | Complete bits | Omitted bits |",
            "| --- | --- | ---: | ---: | ---: | ---: |"]
    for name,row,n in zip(HOMES,widths,counts,strict=True):
        complete = int((row*n.sum(axis=1)).sum())
        out.append(f"| {name} | {', '.join(map(str,row))} | {n[:,0].sum()} | {n[:,1].sum()} | "
                   f"{complete} | {12800-complete} |")
    out += ["",f"Across the 72 distinct home and panel pairs there were {counts[...,0].sum():,} "
            f"first appearances and {counts[...,1].sum():,} returns. "
            f"Coverage was {100*units.sum()/14400:.4f}% of the query bits.","",
            "## Replay","",
            "Independent sequential replay matched 1,152 support and 1,296 query member digests, "
            "72 support and 81 query mixture paths and all corresponding prefix prices. A copy at "
            "tick 648 reproduced the next 952 forecasts and final state. Reconstructing all ten "
            "controls on queries for seeds 1–8 matched the original wire digests and prices. "
            "The [primary archive](paths.npz) also retains both seeds for each panel.","",
            f"Producing the three diagnostics together used {d['cpu_s']:.2f} CPU seconds in "
            f"{d['elapsed_s']:.2f} elapsed seconds, including the primary audit. "
            "[Receipt](diagnostic.json) · [Aggregates](diagnostic.npz) · [Reproduction](../REPRODUCE.md)",""]
    return "\n".join(out)


def ordering(x):
    values = timing.contrasts(x["nodes"],x["counts"].sum(axis=2)*x["widths"]/8)
    signals,advantage = ["passed" if b else "failed" for b in timing.checks(values)]
    out = ["# Do historical probabilities identify the ordering of events?", "",
           f"The foreign comparison with uniform assignments **{signals}**. The stronger "
           f"comparison against local assignment probabilities **{advantage}**. Both [criteria](../TIMING.md) "
           "require positive conditional savings on the first-appearance node and the return nodes "
           "in aggregate and after every single destination omission.","",
           "At the [support-selected width](EVENTS.md), condition on the observed number of "
           "left outcomes for each node. Holding encountered contexts fixed, multiply each "
           "trial's right code plus its left code times z. The coefficient of the observed "
           "degree divided by 256 raised to the trial count gives the probability of that total. "
           "Divide the original assignment probability by this count probability. This removes "
           "any common log odds offset per node. Uniform assignment costs log₂ of the binomial "
           "coefficient. Empty and one-sided branches contribute zero.","",
           "The last three rows compare local cost minus foreign cost. The assignment and count "
           "components sum to the total branch difference before rounding. Units are raw bits per "
           "complete byte. The intervals summarize eight paired historical panels. These contrasts "
           "hold the trial design fixed, even though changing an earlier event can alter the "
           "design itself. Observed totals are used only in this retrospective calculation."]
    for k,title in enumerate(("First appearances","Returns")):
        data = values[:,:,k]
        trials = x["nodes"][:,:,:1] if k==0 else x["nodes"][:,:,1:]
        out += ["",f"## {title}","",
                f"{int(trials[...,0].sum()):,} eligible branch decisions, "
                f"{int(trials[...,1].sum()):,} left outcomes.","",
                "| Contrast | Savings | Panel 95% | Drop one home |","| --- | ---: | ---: | ---: |"]
        for j,name in enumerate(timing.LABELS):
            out.append(f"| {name} | {summary(data[:,:,j])} |")
        observations(out,data,timing.LABELS)
    out += ["","[Calculation](../timing.py) · [Coverage and compute](EVENTS.md)",""]
    return "\n".join(out)


def caps(a,x):
    floors = x["bounds"].min(axis=2)
    totals = []
    for w in range(9):
        raw = a["costs"][:,w,1,:,2]
        paid = sum(Fraction(float(v))+Fraction(CHARGE) for v in raw[:,0])
        savings = np.zeros((3,2),dtype=object)
        for seed,base in enumerate(raw[:,:161].min(axis=1)):
            for k,j in np.ndindex(3,2):
                loss = Fraction(int(floors[w,seed%8,k,j]),1_000_000)
                savings[k,j] += max(0,Fraction(float(base))-loss)
        totals.append((paid,savings))
    def ratio(group):
        fees,benefit = map(sum,zip(*group,strict=True))
        return (100*benefit/fees).astype(float)
    return ratio(totals),np.stack([ratio(totals[:w]+totals[w+1:]) for w in range(9)])


def capacity(a,x):
    total,omit = caps(a,x)
    verdict = "below" if total[2,1]<2 else "at or above"
    out = ["# Can an improved fixed event model clear the gate?", "",
           f"With free fallback, the relaxed fixed law has a conservative wire ceiling of "
           f"**{total[2,1]:.6f}%**, {verdict} the 2% requirement. The [primary decision](RESULTS.md) "
           "uses only the trained foreign predictor. A large ceiling alone cannot justify implementation.",
           "", "Values are percentages of the original charged cost. Every visit can choose the "
           "best width for the whole query after disclosure. The private distribution of values "
           "within each event stays fixed. Excluding a destination removes it only from scoring.","",
           "| Included | Free event ideal | Free event wire | Free novelty ideal | Free novelty wire | "
           "Fixed ideal | Fixed wire |","| --- |"+" ---: |"*6]
    for name,row in zip(["All",*[f"Omit {h}" for h in HOMES]],[total,*omit],strict=True):
        out.append(f"| {name} | "+" | ".join(f"{v:.6f}%" for v in row.flat)+" |")
    out += ["","## Ideal and rounded limits","",
            "Free event grants the correct leaf for every completed group. Free novelty grants "
            "the correct first-appearance decision but keeps the trained return distribution. "
            "For a partial group choose the best compatible mass under the same freedom. These "
            "calculations can reveal much of an answer at narrow widths.","",
            "The fixed relaxation permits a separate distribution over leaves for each encountered "
            "context and set of occupied leaves, allowing every fixed four-node table. Use the "
            "empirical event frequencies within each such cell. These maximize the ideal likelihood "
            "on complete groups because the within-event factors are fixed. Grant free event choice "
            "on the partial tail. The [registered calculation](../CAPACITY.md) also bounds member "
            "rounding by adding 1/65,536 to every group probability and applying the tangent of "
            "the shifted log likelihood at the empirical frequencies. Each cell's correction is "
            "bounded above by its largest gradient coordinate minus its frequency-weighted mean. "
            "Integer divisions round these terms outward in units of 10⁻¹⁵ nats. Products are "
            "exact integers and decimal log bounds use 48 digits.","",
            "The wire allowance uses one grid unit of error for member codes and one for "
            "the final Bayesian mixture of rounded paths. Subtract 0.037 bits from each shifted "
            "loss floor, multiply by 15/16, then subtract 0.038 including tariff tolerance. "
            f"Exact prefix products verified the posterior condition at {x['checked'].sum():,} "
            "mixture decisions. Its extension to hypothetical fits is conditional on that tolerance. "
            "No ceiling here covers changing private token generation or learning new branch "
            "probabilities during a query.","",
            "[Implementation](../capacity.py) · [Coverage and compute](EVENTS.md)",""]
    return "\n".join(out)


def reports(d,a,x):
    return {"EVENTS.md":events(d,x),"TIMING.md":ordering(x),"CAPACITY.md":capacity(a,x)}
