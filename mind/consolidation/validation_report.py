"""Render the third-group paired intervention from its verified aggregate evidence."""
import numpy as np

from innovation.report import HOMES
from pooling.tables import _UNIT


def show(value):
    return "—" if value is None else f"{float(value):+.7f}"


def fraction(num,den):
    return f"{100*int(num)/int(den):.3f}%" if den else "—"


def span(rows,i):
    values = [r[i] for r in rows if r[i] is not None]
    return f"[{show(min(values))}, {show(max(values))}]" if values else "—"


def render(d,a,x):
    from consolidation.validation import summary
    full,homes,single,pairs,stay,ret,passed = summary(x)
    credits = a["credits"][:,1]
    complete = int(credits.sum())+credits.shape[0]*credits.shape[1]
    verdicts = int(credits[...,:8].sum())
    ng,ticks,positive = full[:3]
    last = int(np.count_nonzero(x["last"]<8))
    outcome = "met" if passed else "missed"
    out = ["# Does a delayed credit verdict predict the next group?","",
           f"The verdict **{outcome}** the [registered local criterion](../VALIDATION.md). "
           f"Following it saved **{show(full[6])}** bit per eligible tick against always keeping "
           f"and **{show(full[7])}** against always erasing. The criterion requires at least "
           "0.001 against both, positive savings after every single omission and a positive gap "
           "between credit strata. The [primary gate](RESULTS.md) is unchanged.","",
           "After a group validated a pending observation, the probe scored the next complete "
           "chronological group regardless of its eventual assignment. One path kept the observation. "
           "The other removed only that observation while preserving the validation group. Both "
           "conditioned on the disclosed prefix. Removal lasted one group and never changed assignments.","",
           f"There were {ng:,} eligible probes among {complete:,} complete groups including the "
           f"initial group at each width ({fraction(ng,complete)}). Of {verdicts:,} decisions with "
           f"pending evidence, {fraction(ng,verdicts)} had a complete next group. The remaining "
           f"{last:,} ended without one. Positive verdicts accounted for {positive:,} of "
           f"{ticks:,} paired ticks ({fraction(positive,ticks)}). Each of 32 widths counts once per "
           "query. Their observations overlap.","",
           "## Savings in bits per tick","",
           "Positive and Nonpositive give the benefit of keeping within each credit stratum. "
           "Nonpositive includes ties. Gap subtracts Nonpositive from Positive. The two final "
           "columns measure the verdict policy against a fixed action over all eligible ticks. "
           "Stay and Return describe the validation group's winning profile. A dash indicates "
           "an empty denominator.","",
           "| Sample | Probes | Ticks | Positive ticks | Positive | Nonpositive | Gap | vs Keep | vs Erase |",
           "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for label,row in zip(("All","Stay","Return",*HOMES),(full,stay,ret,*homes),strict=True):
        cells = [label,*[f"{n:,}" for n in row[:3]],*[show(v) for v in row[3:]]]
        out.append("| "+" | ".join(cells)+" |")
    out.extend(["","### Omission ranges","",
                "These are descriptive ranges over the same queries. The two-home ranges are "
                "sensitivity checks. Each interval uses only defined comparisons.","",
                "| Omitted | Subsets | Positive | Nonpositive | Gap | vs Keep | vs Erase |",
                "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"])
    for label,rows in (("One home",single),("Two homes",pairs)):
        out.append(f"| {label} | {len(rows)} | "+" | ".join(span(rows,i) for i in range(3,8))+" |")

    costs = x["prices"].astype(object).sum(axis=(0,1))
    groups = x["counts"].sum(axis=(0,1))
    changed = x["changed"].sum(axis=(0,1))
    by_cell = (x["counts"]*np.arange(2,34)[None,:,None]).sum(axis=(0,1))
    out.extend(["","## Wire prices before width mixing","",
                "Each cell identifies the sign of credit, the validation assignment and the number "
                "of groups already in the profile, including the pending observation. Changed counts "
                "individual ticks with different forecast codes. Prices sum in integer tariff units "
                "before conversion to bits.","",
                "| Credit | Assignment | Prior groups | Probes | Ticks | Changed | Keep bits | Erase bits |",
                "| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |"])
    for i,(keep,erase) in enumerate(costs):
        sign = "Positive" if i&4 else "Nonpositive"
        event = "Return" if i&2 else "Stay"
        size = "4+" if i&1 else "1–3"
        out.append(f"| {sign} | {event} | {size} | {groups[i]:,} | {by_cell[i]:,} | "
                   f"{changed[i]:,} | {keep/_UNIT:,.3f} | {erase/_UNIT:,.3f} |")
    always_keep,always_erase = costs.sum(axis=0)
    policy = costs[:4,1].sum()+costs[4:,0].sum()
    out.extend(["",f"Total loss was {always_keep/_UNIT:,.3f} bits keeping every vector, "
                f"{always_erase/_UNIT:,.3f} erasing every tested vector and {policy/_UNIT:,.3f} "
                f"following credit. Erasure changed {changed.sum():,} codes "
                f"({fraction(changed.sum(),ticks)} of paired ticks).","",
                "## Checks and work","",
                "The [independent replay](../probe.py) rebuilt the assignment history, checked "
                "the credit histogram and reproduced query digests and prefix prices after width "
                "mixing. The five paths per query were immediate writes, masks 0, 240 and 255, "
                "and the fourth chronological fit. The paired intervention measures one marginal "
                "effect with the original writer held fixed. It cannot establish the long-term "
                "value of changing a sequence of writes.","",
                f"The diagnostic used {d['cpu_s']:.2f} CPU seconds and {d['elapsed_s']:.2f} elapsed "
                f"seconds with {len(d['reused'])} of nine checkpoints reused. For nine queries "
                "the replay covered 460,800 width ticks with six code paths per tick, "
                f"{2*ticks:,} paired prices, 2,304,000 width mixture terms and 45 mixed traces. "
                "No new native training steps. Separate rendering and verification are outside "
                "the receipt.","",
                "[Registration](../VALIDATION.md) · [Analysis](../validation.py) · "
                "[Receipt](validation.json) · [Evidence](validation.npz)"])
    return "\n".join(out)+"\n"
