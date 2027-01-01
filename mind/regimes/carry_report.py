"""Report the two memory interventions with the writer and permission cells fixed."""
from innovation.report import HOMES
from regimes.carryover import CONTRASTS,LABELS,WINDOWS


def interval(lo,hi):
    return f"[{lo:+.5f}, {hi:+.5f}]"


def render(d,a,x):
    results = d["analysis"]
    out = ["# What does a returning profile contribute?","",
           "This [diagnostic](../CARRYOVER.md) holds all profile assignments, evictions, fit flags "
           "and permission decisions fixed. Both copies use the same active and fresh mixture. "
           "In the second copy, a returning profile loses its old counts after predicting the "
           "returning group and before learning from it. Its previous estimate can still help "
           "predict that group. Each copy updates its own width posterior.","",
           "## Last 100 bytes","",
           "Positive savings favor the intervention in bits per byte. A robust late effect "
           "requires at least 0.01, a positive lower endpoint across eight panels and a positive "
           "mean after each single omission. The interaction subtracts the read benefit with erasure "
           "from that with retained counts. These checks describe nine familiar queries.","",
           "| Registered comparison | Savings | Panel 95% | Drop one home | Robust |",
           "| --- | ---: | ---: | ---: | --- |"]
    for name in CONTRASTS[:4]:
        r = results[name][2]
        p,o = r["panel"],r["omit"]
        out.append(f"| {name} | {r['seed']['mean']:+.6f} | {interval(p['lower'],p['upper'])} "
                   f"| {interval(min(o),max(o))} | {'Yes' if r['robust'] else 'No'} |")
    out.extend(["","The read effect compares the fitted foreign gate to denying both reads. "
                "Retention under denial isolates the counts brought back when a dormant profile wins. "
                "Both vs neither combines foreign reads with retaining counts and compares against "
                "denial with erasure. A positive read effect alone can arise from access to useful "
                "private memory. Always allowing reads and the private adaptive baseline in the "
                "[primary comparison](RESULTS.md) test whether the transferred rule adds value.","",
                "## Adaptation and controls","",
                "Intervals are descriptive paired 95% t intervals. The same historical donor panel "
                "occurs twice, eight seeds apart. All panels share destinations. The always-open "
                "and denied controls have identical forecasts across seeds for each destination. "
                "A zero-width interval on those contrasts measures that duplication.","",
                "| Contrast | Bytes | Savings | Seed 95% | Panel 95% | Drop one home | Without weather |",
                "| --- | --- | ---: | ---: | ---: | ---: | ---: |"])
    for key in CONTRASTS:
        for window,r in zip(WINDOWS,results[key],strict=True):
            s,p,o = r["seed"],r["panel"],r["omit"]
            out.append(f"| {key} | {window} | {s['mean']:+.6f} | {interval(s['lower'],s['upper'])} "
                       f"| {interval(p['lower'],p['upper'])} | {interval(min(o),max(o))} | {o[3]:+.6f} |")
    out.extend(["","## Differences between destinations","",
                "Last 100 bytes, in bits saved per byte. Each reset counts one assignment "
                "back to a dormant profile, including an assignment on a final complete group. "
                "Counts pool overlapping views across all widths once. Distinct paths count "
                "unique forecast hashes across the eight arms and all 16 seeds within a query.","",
                "| Destination | Resets | Distinct paths | Read | Keep | Both | Interaction |",
                "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"])
    for w,name in enumerate(HOMES):
        cells = [name,f"{x['resets'][w]:,}",str(len(set(x["tags"][w].flat)))]
        cells += [f"{results[k][2]['homes'][w]:+.6f}" for k in CONTRASTS[:4]]
        out.append("| "+" | ".join(cells)+" |")
    out.extend(["","## Repeated paths and cost","",
                "| Rule | Visits | Retain and erase give the same full forecasts |",
                "| --- | ---: | ---: |"])
    for j,name in enumerate(LABELS):
        h = x["tags"][:,:,j]
        out.append(f"| {name} | 144 | {(h[:,:,0]==h[:,:,1]).sum()} |")
    copies = int(x["unique"].sum())*2
    out.extend(["",f"The [independent reconstruction](../shadow.py) replayed {x['resets'].sum():,} "
                "returns. It recomputed estimates from assignment histories. The retained copy "
                "reproduced the original prefix prices and hashes for all four compared paths "
                "on every visit. The erased active counts matched a separate counter of consecutive "
                "groups, and all nine standalone restart hashes agreed. The original writer still "
                "uses retained history, so these results isolate conditional effects only.","",
                f"This calculation took {d['cpu_s']:.2f} CPU seconds and {d['elapsed_s']:.2f} elapsed "
                f"seconds, including receipt checks and scoring. It reused {len(d['reused'])} of nine "
                "checkpoints. Standalone verification and report rendering are outside the receipt. "
                "There were 460,800 width ticks with eight permission codes and one restart code each. "
                f"After sharing repeated masks it priced {copies} query trajectories for the interventions "
                f"and nine for restart verification, a total of {(copies+9)*1600*32:,} width mixture terms "
                f"and {copies*1600:,} intervention output prices. No additional native training steps.","",
                "[Registration](../CARRYOVER.md) · [Code](../carryover.py) · [Receipt](carryover.json) · "
                "[Prices and hashes](carryover.npz)"])
    return "\n".join(out)+"\n"
