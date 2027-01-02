"""Recompute event, identity and capacity comparisons using only the published aggregates."""
from fractions import Fraction
from math import sqrt
from statistics import stdev

import numpy as np

from innovation.report import HOMES
from specialize.score import CHARGE

RULES = ("Links","Direct","Online","Local","Uniform","Rewired","No bits","No frequency",
         "No direct","No reverse","No peers")
EVENTS = ("First appearances","First links to known values","Repeated links")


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


def units(x):
    return x["counts"].sum(axis=-1)*x["widths"]/8


def events(d,x):
    widths,counts,prices = x["widths"],x["counts"],x["prices"]
    savings = (prices[...,1:]-prices[...,:1])/units(x)[...,None,None]
    focal = savings[:,:,1][:,:,[9,4]]
    peers,rewired = focal.mean(axis=(0,1))
    result = "passed" if passes(focal) else "failed"
    out = ["# Can peers predict a new link to a known value?", "",
           f"On first links to known values, Links saved {peers:+.6f} bits per complete byte "
           f"against No peers and {rewired:+.6f} against Rewired. The [joint test](../SCREEN.md) "
           f"**{result}**. Both contrasts must remain positive after each home omission.","",
           "Use the width with the lowest foreign loss on support for each home and panel. "
           "Every path starts a new graph on query. Divide the savings on each class of "
           "completed words by the number of bytes in **all** complete words, including "
           "when the class has zero members. Positive values favor Links. These additive "
           "comparisons differ from the [primary screen](RESULTS.md), which mixes widths "
           "and includes partial words. Rewiring also changes direct and reverse votes.","",
           "Weight the nine homes and eight historical panels equally. The two seeds that "
           "share a panel agree on these paths. The context shuffle varies by seed and is "
           "reported separately in the primary screen. Intervals are descriptive paired "
           "95% t intervals over eight panels. The final column gives the range after "
           "omitting one destination at a time. All panels reuse the same destinations."]
    for vals,label in zip([*savings.transpose(2,0,1,3),savings.sum(axis=2)],
                          [*EVENTS,"All complete groups"],strict=True):
        out += ["",f"## {label}","","| Comparator | Savings | Panel 95% | Drop one home |",
                "| --- | ---: | ---: | ---: |"]
        for j,name in enumerate(RULES[1:]):
            out.append(f"| {name} | {summary(vals[:,:,j])} |")
        observations(out,vals,RULES[1:])
    out += ["","## Coverage","",
            "Available means some peer vote existed before fallback. A hit requires at least "
            "one vote for the observed value. These counts include repeated use of a width "
            "when multiple historical fits choose it.","",
            "| Event | Groups | Available | Hits | Hit rate given availability |",
            "| --- | ---: | ---: | ---: | ---: |"]
    for e,name in enumerate(EVENTS):
        avail,hits = x["coverage"][:,:,e].sum(axis=(0,1))
        rate = f"{100*hits/avail:.3f}%" if avail else "n/a"
        out.append(f"| {name} | {counts[...,e].sum():,} | {avail:,} | {hits:,} | {rate} |")
    out += ["","| Home | Widths from support | First | New link | Repeat | Complete bits | Tail bits |",
            "| --- | --- | ---: | ---: | ---: | ---: | ---: |"]
    for name,row,n in zip(HOMES,widths,counts,strict=True):
        complete = int((row*n.sum(axis=1)).sum())
        out.append(f"| {name} | {', '.join(map(str,row))} | {n[:,0].sum()} | {n[:,1].sum()} | "
                   f"{n[:,2].sum()} | {complete} | {12800-complete} |")
    out += ["",f"Complete groups covered {100*units(x).sum()/14400:.4f}% of query bits.","",
            "## Replay","",
            "Independent sequential replay matched 1,152 support and 1,296 query member paths, "
            "72 support and 81 query mixtures and their prefix prices. A copy at "
            "tick 648 reproduced the next 952 forecasts and final state. Reconstructing all 12 "
            "graph paths on queries for seeds 1–8 matched the original wire digests and prices. "
            "The [primary archive](paths.npz) retains both seeds for each panel.","",
            f"Producing all three diagnostics used {d['cpu_s']:.2f} CPU seconds in "
            f"{d['elapsed_s']:.2f} elapsed seconds, including the primary audit. "
            "[Receipt](diagnostic.json) · [Aggregates](diagnostic.npz) · [Reproduction](../REPRODUCE.md)",""]
    return "\n".join(out)


def assignment(x):
    nodes = x["nodes"]
    values = (nodes[...,6:]-nodes[...,5:6])/units(x)[...,None]
    status = "passed" if passes(values) else "failed"
    labels = ("Permuted","Smoothed")
    n,seen,vary,wins,size,raw,perm,mean = nodes.sum(axis=(0,1))
    out = ["# Which value gets the peer votes?", "",
           f"The [assignment test](../IDENTITY.md) **{status}**. Among {int(n):,} first "
           f"links to known values, {int(seen):,} had peer votes available and {int(vary):,} "
           f"had different votes within the matched set. The observed value beat the set "
           f"mean on {int(wins):,} trials.","",
           "Keep each recipient history and the support-selected width fixed. Among previously "
           "observed values with no edge from the current vertex and the observed frequency, "
           "permute only the peer votes. Average the negative log probability exactly over "
           "assignments, using their multiplicities. Smoothing instead puts the mean vote "
           "on each value. This is a stricter comparison because averaging probabilities "
           "cannot raise expected log loss. Prices here precede wire rounding. The identity "
           "calculation reconstructed every complete group independently.","",
           "A positive contrast favors the actual assignment. Include zero effects. The first "
           "three numeric columns use bits per complete byte as in the [event study](EVENTS.md). "
           "The last column divides pooled savings by the number of groups with varying ballots.","",
           "| Comparator | Savings | Panel 95% | Drop one home | Per varying group |",
           "| --- | ---: | ---: | ---: | ---: |"]
    for j,name in enumerate(labels):
        affected = f"{([perm,mean][j]-raw)/vary:+.6f}" if vary else "n/a"
        out.append(f"| {name} | {summary(values[:,:,j])} | {affected} |")
    observations(out,values,labels)
    out += ["","## Eligible observations","",
            "| Home | Links | Available | Varying | Above mean | Total candidates |",
            "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for name,row in zip(HOMES,nodes.sum(axis=1),strict=True):
        out.append(f"| {name} | "+" | ".join(f"{int(v):,}" for v in row[:5])+" |")
    out += ["","These interventions isolate the ranking of candidates within frequency classes. "
            "They do not test the total probability of a return. Groups are shared across "
            "panels and cannot be treated as independent observations.","",
            "[Implementation](../identity.py) · [Coverage and compute](EVENTS.md)",""]
    return "\n".join(out)


def caps(a,x):
    floors = x["bounds"].min(axis=1).reshape(9,4)
    totals = []
    for w in range(9):
        raw = a["costs"][:,w,1,:,2]
        paid = sum(Fraction(float(v))+Fraction(CHARGE) for v in raw[:,0])
        savings = np.zeros(5,dtype=object)
        for base in raw[:,:171].min(axis=1):
            for j,microbits in enumerate([*floors[w],x["upper"][w].min()]):
                loss = Fraction(int(microbits),1_000_000)
                savings[j] += max(0,Fraction(float(base))-loss)
        totals.append((paid,savings))

    def ratio(group):
        fees,benefit = map(sum,zip(*group,strict=True))
        return (100*benefit/fees).astype(float)
    return ratio(totals),np.stack([ratio(totals[:w]+totals[w+1:]) for w in range(9)])


def capacity(a,x):
    total,omit = caps(a,x)
    verdict = "below" if total[3]<2 else "at or above"
    gap = (x["upper"]-x["bounds"][...,1,0]).max()/1e6
    out = ["# Can refitting the graph weights reach 2%?", "",
           f"With free fallback, the fixed graph has a conservative wire ceiling of "
           f"**{total[3]:.6f}%**, {verdict} the requirement. The [primary decision](RESULTS.md) "
           "uses only the trained foreign predictor. These ceilings use the answers.",
           "", "Percentages use the original charged denominator. Select the best width for "
           "each query after disclosure, keep the same private proposals and allow fallback "
           "to Base. Omissions change scoring only. The first four columns give upper bounds "
           "on possible savings. The last gives a lower bound on savings achievable by a "
           "hindsight fit in the ideal unrounded model.","",
           "| Included | Free ideal | Free wire | Fixed ideal | Fixed wire | Ideal witness |",
           "| --- |"+" ---: |"*5]
    for name,row in zip(["All",*[f"Omit {h}" for h in HOMES]],[total,*omit],strict=True):
        out.append(f"| {name} | "+" | ".join(f"{v:.6f}%" for v in row)+" |")
    out += ["","## Ideal and rounded limits","",
            "Free selects the best proposal on each group, including the partial tail. "
            "Fixed gives each of 16 contexts its own unrestricted probability vector for "
            "each width and query. For each context, maximize the sum of log probabilities "
            "of the observed completions. Pairwise conditional gradient steps give an "
            "interior witness on a grid with denominator 2²⁶. Concavity bounds further "
            "improvement in nats by the largest gradient coordinate minus the number of "
            "groups in the cell. Round each gradient term up in units of 10⁻¹⁵ nats and "
            "use integer products with 48-digit outward logarithm bounds. Across all 144 "
            f"home and width combinations the largest ideal gap was {gap:.6f} bits.","",
            "For the wire floor add 1/65,536 to each group probability before optimizing. "
            "The [rounding inequalities](../../copula/results/WIRE.md) then subtract 0.037 bits, "
            "multiply by 15/16 and subtract 0.038 including tariff tolerance. Exact integer "
            f"prefix products verified the one-unit posterior tolerance on {x['checked'].sum():,} "
            "query decisions. The extension to hypothetical fits requires the same tolerance. "
            "These bounds leave open adaptive context weights beyond the fixed model and "
            "changes to the five proposals or private state.","",
            "[Implementation](../capacity.py) · [Coverage and compute](EVENTS.md)",""]
    return "\n".join(out)


def reports(d,a,x):
    return {"EVENTS.md":events(d,x),"IDENTITY.md":assignment(x),"CAPACITY.md":capacity(a,x)}
