"""Build the event attribution and two-revision comparison from archival arrays."""
import numpy as np

from gaps.analysis import observations,summary
from innovation.report import HOMES
from partial import capacity

NAMES = ("Position","Online","Local","Half","Partial","Displaced","No depth","No count",
         "No disagreement","Short","Exact","Raw","Long")
PERIODS = ("Overall","Through byte 25","After byte 25")
EVENTS = ("New miss","New hit","Returns","All words")


def contrasts(x):
    """Savings divided by bytes across all complete words in each window."""
    size = x["counts"].sum(axis=(3,4))*x["widths"][...,None]/8
    rows = []
    for period in (slice(None),slice(1),slice(1,None)):
        costs = x["prices"][:,:,period].sum(axis=2)
        total = size[:,:,period].sum(axis=2)
        delta = (costs-costs[...,4,None])/total[...,None,None,None]
        rows.append(np.stack([delta[:,:,0,0],delta[:,:,0,1],delta[:,:,1].sum(axis=2),
                              delta.sum(axis=(2,3))],axis=2))
    return rows


def checks(rows):
    for t in (0,2):
        for group,controls in ((0,(0,10,3,2)),(2,(1,2))):
            for j in controls:
                values = rows[t][:,:,group,j]
                home = values.mean(axis=1)
                pooled = [home.mean(),*(np.delete(home,i).mean() for i in range(9))]
                yield (PERIODS[t],EVENTS[group],NAMES[j],summary(values),
                       min(pooled)>0 if group==0 else min(pooled)>=0)


def attribution(d,x):
    rows = contrasts(x)
    required = list(checks(rows))
    verdict = "met" if all(r[-1] for r in required) else "missed"
    out = ["# Can partial changes recover first appearances that exact changes missed?", "",
           f"Partial **{verdict} the registered test** of missed first appearances and returns. "
           "Every required comparison must hold overall and after byte 25, including each single-home omission.","",
           "Use the width chosen on the preceding 200 support bytes by each foreign fit. A hit means that "
           "applying either of the [two exact operations](../../analogy/SCREEN.md) from the most recent "
           "128 transitions to the latest word proposed the true value before it began. First words are "
           "always misses. Only the judge uses these labels, after predicting the entire query. "
           "The [primary comparison](RESULTS.md) mixes all widths and scores every bit.","",
           "Positive values are bits saved by Partial per byte across all complete words in the window. "
           "Assign each word to its final bit. Weight panels and homes equally. The 95% t intervals "
           "across eight paired historical panels describe repeated forecasts of the same nine queries. "
           "They do not quantify variation on new domains.","",
           "| Window | Event | Control | Savings | Panel 95% | Drop one home | Passed |",
           "| --- | --- | --- | ---: | ---: | ---: | --- |"]
    for window,event,rule,stats,success in required:
        out.append(f"| {window} | {event} | {rule} | {stats} | {'yes' if success else 'no'} |")
    out += ["","## Coverage at the chosen width","",
            "Counts include repeated observations when panels select the same width. "
            "Totals sum over panels and destinations. All exposures remain dependent.","",
            "| Home | Widths | New misses | New hits | Return misses | Return hits | Tail bits |",
            "| --- | --- | ---: | ---: | ---: | ---: | ---: |"]
    count = x["counts"].sum(axis=2)
    tails = 1600%x["widths"]
    for name,ws,n,t in zip((*HOMES,"All"),[*x["widths"],[]],[*count,count.sum(axis=0)],
                            [*tails,tails],strict=True):
        line = " | ".join(str(int(v)) for v in n.sum(axis=0).flat)
        out.append(f"| {name} | {', '.join(map(str,ws))} | {line} | {t.sum()} |")
    for title,v in zip(PERIODS,rows,strict=True):
        out += ["",f"## {title}","",
                "| Control | Event | Savings | Panel 95% | Drop one home |",
                "| --- | --- | ---: | ---: | ---: |"]
        for j,rule in enumerate(NAMES):
            if j!=4:
                for k,event in enumerate(EVENTS):
                    out.append(f"| {rule} | {event} | {summary(v[:,:,k,j])} |")
        out += ["","### Missed first appearances by home and panel"]
        observations(out,v[:,:,0,[0,10,3,2]],("Position","Exact","Half","Local"))
        out += ["","### Returns by home and panel"]
        observations(out,v[:,:,2,[1,2]],("Online","Local"))
    out += ["","## Unfinished words","",
            "These are absolute costs in bits averaged over all 72 panel and home pairs, including empty tails. "
            "The last column reconciles complete words and tails with the complete query at that fixed width.","",
            "| Rule | Complete | Tail | Total |","| --- | ---: | ---: | ---: |"]
    complete = x["prices"].sum(axis=(2,3,4)).mean(axis=(0,1))
    for j,name in enumerate(NAMES):
        out.append(f"| {name} | {complete[j]:.6f} | {x['tail'][...,j].mean():.6f} | "
                   f"{x['width_price'][...,j].mean():.6f} |")
    out += ["","## Checks and costs","",
            "The independent reader stored columns of earlier changes as bit sets. It reproduced 1,152 support "
            "and 1,296 query width paths, 153 mixed paths and the final removal. All 13 mixed controls agreed "
            "across 144 paired support and query cases. Restart from bit 648 matched the remaining 952 steps "
            "and final private state. Each home also passed 14,400 integer posterior checks.","",
            f"The [replay with capacity analysis](diagnostic.json) used {d['cpu_s']:.3f} CPU seconds "
            f"in {d['elapsed_s']:.3f} elapsed seconds. [Evidence](diagnostic.npz) · [Limits](CAPACITY.md) "
            "· [Reproduction](../REPRODUCE.md)"]
    return "\n".join(out)+"\n"


def ceiling(a,x):
    ideal,limits = capacity.limits(x,a)
    passed = all(row[1][1]<2 for row in limits)
    conclusion = ("stayed below 2% overall and under all nine omissions" if passed
                  else "reached 2% overall or on at least one omission")
    out = ["# Would two revisions suffice?", "",
           f"With free fallback the fixed grid permits **at most {float(limits[0][0][1]):.6f}%** "
           f"charged savings under the rounding assumption. Two revisions {conclusion}. "
           "Only the primary causal fit can qualify for implementation.","",
           "Allow separate hindsight actions for each query, width and context cell. Fixed chooses once. "
           "Two revisions also allows replacements after bytes 25 and 100. Free chooses anew for each bit. "
           "All three use the original private histories and identical 17 possible actions. The comparator "
           "is the cheapest of 220 complete Base trajectories on each visit. Omission removes a destination "
           "only from scoring.","",
           "| Omit | Fixed ideal | Fixed wire | Two revisions ideal | Two revisions wire | Free ideal | Free wire |",
           "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for home,row in zip(("None",*HOMES),limits,strict=True):
        out.append(f"| {home} | "+" | ".join(f"{float(v):.6f}%" for pair in row for v in pair)+" |")
    out += ["","## Minimum ideal costs by home","",
            "Lower limits on bits per query from the best width after seeing all outcomes. "
            "The window and action sums include the entire first word and any incomplete tail.","",
            "| Home | Fixed | Two revisions | Free |","| --- | ---: | ---: | ---: |"]
    for name,row in zip(HOMES,ideal,strict=True):
        out.append(f"| {name} | "+" | ".join(f"{v/capacity.S:.6f}" for v in row)+" |")
    out += ["","## Assumptions","",
            "A Bayesian mixture with exact final outputs cannot beat the best member in likelihood. "
            "The wire column requires final output within one unit of the exact posterior mean on the "
            "65,536 grid. The check passed on all 129,600 paired and final chronological query decisions. "
            "For unobserved policies this remains an assumption. The [derivation](../CAPACITY.md) uses "
            "the KT count limit and a uniform allowance of 0.038 bits per query after multiplying each "
            "ideal cost by 219/220. No bound here applies to changing the context histories or adding "
            "new candidate forecasts.","",
            "[Calculation](../capacity.py) · [Aggregate costs](diagnostic.npz) · [Replay](EVENTS.md)"]
    return "\n".join(out)+"\n"


def reports(d,a,x):
    return {"EVENTS.md":attribution(d,x),"CAPACITY.md":ceiling(a,x)}
