"""Render the registered word and action comparisons from aggregate evidence."""
import numpy as np

from gaps.analysis import observations,summary
from innovation.report import HOMES
from ridge import capacity

NAMES = ("Isotropic","Online","Local","Uniform","Ridge","Displaced","Diagonal",
         "No prefix","No past","No products","Shared","No second","No shrinkage")
PERIODS = ("Overall","Through byte 25","After byte 25")
EVENTS = ("First appearances","Returns","All words")
REQUIRED = ((0,6),(1,2))


def contrasts(x):
    """Divide each event's contribution by *all* complete bytes assigned to the window."""
    size = x["counts"].sum(axis=3)*x["widths"][...,None]/8
    rows = []
    for period in (slice(None),slice(1),slice(1,None)):
        costs = x["prices"][:,:,period].sum(axis=2)
        total = size[:,:,period].sum(axis=2)
        delta = (costs-costs[...,4,None])/total[...,None,None]
        rows.append(np.concatenate((delta,delta.sum(axis=2,keepdims=True)),axis=2))
    return rows


def checks(rows):
    for t in (0,2):
        for group,controls in enumerate(REQUIRED):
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
    out = ["# Do transferred precisions help predict new words while preserving returns?", "",
           f"Ridge **{verdict} the registered event test**. First appearances must cost less than "
           "under both Isotropic and Diagonal. Return costs must be no higher than under either "
           "Online or Local. Every comparison must hold overall and after byte 25, including each "
           "single-home omission. The [replay](../REPLAY.md) reuses previously scored data. "
           "It cannot qualify a learner.","",
           "Select the width with the lowest Ridge loss over the preceding 200 support bytes "
           "for each home and historical panel. Ties favor smaller widths. Compare every rule at "
           "that width after a reset on the query. A complete word is new if it has never previously appeared "
           "as a complete word in this query. Only the judge uses these labels after prediction. "
           "The [primary comparison](RESULTS.md) mixes widths and scores all bits.","",
           "Positive values give raw bits saved by Ridge per byte. Assign a word to the window containing its last bit. Divide "
           "each event's savings by all complete word bytes in that window, including fractional bytes. "
           "The two contributions add up to the complete word savings. Homes and panels receive equal "
           "weight. The descriptive 95% t intervals use eight paired historical panels sharing the same "
           "nine queries. They do not measure uncertainty on unseen domains.","",
           "| Window | Event | Control | Savings | Panel 95% | Drop one home | Passed |",
           "| --- | --- | --- | ---: | ---: | ---: | --- |"]
    for window,event,rule,stats,success in required:
        out.append(f"| {window} | {event} | {rule} | {stats} | {'yes' if success else 'no'} |")
    out += ["","## Coverage at the chosen width","",
            "Widths follow panel order. Totals include repeated observations when panels select "
            "the same width. Early covers words ending by byte 25.","",
            "| Home | Widths | Early first | Early return | Later first | Later return | Tail bits |",
            "| --- | --- | ---: | ---: | ---: | ---: | ---: |"]
    counts = x["counts"].sum(axis=1)
    tails = (1600%x["widths"]).sum(axis=1)
    for name,ws,n,t in zip((*HOMES,"All"),[*x["widths"],[]],[*counts,counts.sum(axis=0)],
                            [*tails,tails.sum()],strict=True):
        line = " | ".join(str(int(v)) for v in n.flat)
        out.append(f"| {name} | {', '.join(map(str,ws))} | {line} | {t} |")
    for title,v in zip(PERIODS,rows,strict=True):
        out += ["",f"## {title}","",
                "| Control | Event | Savings | Panel 95% | Drop one home |",
                "| --- | --- | ---: | ---: | ---: |"]
        for j,rule in enumerate(NAMES):
            if j!=4:
                for k,event in enumerate(EVENTS):
                    out.append(f"| {rule} | {event} | {summary(v[:,:,k,j])} |")
        for k,controls in enumerate(REQUIRED):
            out += ["",f"### {EVENTS[k]} by home and panel"]
            observations(out,v[:,:,k,list(controls)],tuple(NAMES[j] for j in controls))
    out += ["","## Unfinished words","",
            "Absolute bits per query average over 72 panel and home pairs, including empty tails. "
            "The last column includes both the complete words and any partial tail at the chosen width.","",
            "| Rule | Complete | Tail | Total |","| --- | ---: | ---: | ---: |"]
    complete = x["prices"].sum(axis=(2,3)).mean(axis=(0,1))
    for j,name in enumerate(NAMES):
        out.append(f"| {name} | {complete[j]:.6f} | {x['tail'][...,j].mean():.6f} | "
                   f"{x['width_price'][...,j].mean():.6f} |")
    out += ["","## Checks and costs","",
            "Direct solves use the past design matrix at each position to check the recursive "
            "regressions. The first two numeric columns report the maximum absolute discrepancy in normalized "
            "predictions. The last four count posterior checks against exact likelihood products. "
            "Ridge query includes the eight paired fits and the final fit. Uniform includes both support and query.","",
            "| Home | Support drift | Query drift | Ridge query | Ridge support | Uniform inner | Uniform outer |",
            "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for name,drift,counts in zip(HOMES,x["drift"],x["checked"],strict=True):
        out.append(f"| {name} | {drift[0]:.3e} | {drift[1]:.3e} | "+
                   " | ".join(f"{int(n):,}" for n in counts)+" |")
    out += ["",f"The [replay with capacity analysis](diagnostic.json) used {d['cpu_s']:.3f} CPU seconds "
            f"in {d['elapsed_s']:.3f} elapsed seconds. [Evidence](diagnostic.npz) · [Limits](CAPACITY.md) "
            "· [Registration](../SCREEN.md)"]
    return "\n".join(out)+"\n"


def ceiling(a,x):
    ideal,limits = capacity.limits(x,a)
    def interpretation(j):
        if limits[0][j][1]>=2:
            return "The overall allowance reaches 2%, leaving the possibility open."
        if any(row[j][1]>=2 for row in limits[1:]):
            return "The overall allowance falls below 2%, though at least one omission reaches it."
        return "The allowance falls below 2% overall and in all nine omissions."
    out = ["# Could changing precisions more often reach the threshold?", "",
           f"The replay leaves at most **{float(limits[0][1][1]):.6f}%** charged savings "
           f"with two revisions and **{float(limits[0][2][1]):.6f}%** with free per-bit choices "
           "under the wire allowance. Both limits grant access to answers.","",
           "## Why fixed settings cannot qualify","",
           "Uniform starts with equal weights on the 17 regression trajectories at each position. "
           "Its ideal likelihood there is at least one seventeenth of any one trajectory's likelihood. "
           "For a width of at most 17 positions, a fixed table can therefore save at most 17 log₂17 "
           "bits before rounding. The comparison survives the common mixture of widths. Allow one "
           "code unit of error on outcomes with codes of at least 512, once inside Uniform and once "
           "at the output of each predictor. The [registered bound](../REPLAY.md) is","",
           "    17 log₂17 + 4,800 log₂(513/512) + 0.002 < 83.002 bits per visit.","",
           "Even dividing by just the fixed charge of 5,504 + 51,200 / 65,536 bits gives less than "
           "1.508%. Base already contains Uniform. This argument closed the fixed family before the "
           "replay. All measurements here reuse the spent Partial queries. No answer-dependent "
           "choice or exploratory diagnostic can qualify a learner.","",
           "## Charged savings with free fallback","",
           "Give each query and width its own table. Fixed chooses one setting per position in hindsight. "
           "Allow two revisions with a new table after bytes 25 and 100. Free chooses again on every bit. "
           "Each choice reads the 17 original private regression trajectories without changing their "
           "histories. Allow the cheapest width and fallback to the cheapest of 233 complete Base paths "
           "on each visit. Omission removes a destination from scoring only.","",
           "| Omit | Fixed ideal | Fixed wire | Two revisions ideal | Two revisions wire | Free ideal | Free wire |",
           "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for home,row in zip(("None",*HOMES),limits,strict=True):
        out.append(f"| {home} | "+" | ".join(f"{float(v):.6f}%" for pair in row for v in pair)+" |")
    for j,name in enumerate(("Fixed","Two revisions","Free per bit")):
        out += ["",f"**{name}** permits at most {float(limits[0][j][1]):.6f}% charged savings "
                f"overall under the wire allowance. {interpretation(j)}"]
    out += ["","These are upper limits on possible savings for these queries. Even a limit above "
            "2% cannot demonstrate that any causal rule can identify the useful settings. The omissions "
            "measure sensitivity to individual homes. The same nine queries recur across seeds.","",
            "## Minimum ideal costs by home","",
            "Lower bounds on bits per query include all opening bits and incomplete tails. "
            "The integer logarithm enclosures round downward in units of 10⁻¹² bits.","",
            "| Home | Fixed | Two revisions | Free |","| --- | ---: | ---: | ---: |"]
    for name,row in zip(HOMES,ideal,strict=True):
        out.append(f"| {name} | "+" | ".join(f"{v/capacity.S:.6f}" for v in row)+" |")
    out += ["","## Rounding assumptions","",
            "The exact Bayesian mixture likelihood cannot exceed the best member likelihood. The "
            "[wire allowance](../../partial/CAPACITY.md) multiplies the lower cost bound by 219/220 "
            "and subtracts 0.038 bits per query. The required probability floor of 2⁻¹¹ follows "
            "from the minimum code of 512 on the 65,536 grid. The one-unit error tolerance is "
            "checked on actual mixtures by exact integer likelihood products. It remains an assumption "
            "for hypothetical policies. New feature histories and new forecasts fall outside these limits.","",
            "[Calculation](../capacity.py) · [Aggregate costs](diagnostic.npz) · [Replay](EVENTS.md)"]
    return "\n".join(out)+"\n"


def reports(d,a,x):
    return {"EVENTS.md":attribution(d,x),"CAPACITY.md":ceiling(a,x)}
