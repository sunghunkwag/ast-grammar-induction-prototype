"""Report assignment-level contrasts and a retrospective group schedule bound."""
from innovation.report import HOMES
from consolidation.bound import CATEGORIES,CONTROLS,N,NAMES,WIDTHS,_UNIT,locations,ratios


def show(x):
    return "—" if x is None else f"{float(x):+.6f}"


def attribution(x):
    full,homes,drops,passed = locations(x)
    outcome = "met" if passed else "missed"
    out = ["## Where did the effect occur?","",
           f"The fitted rule **{outcome}** the registered return criterion. It requires at least "
           "0.01 bit saved per observed return tick against each of immediate writes, unconditional "
           "delay and local fitting, with strictly positive savings after every omission of two homes. "
           "Return means either dormant identity won. Stay means the active profile won, including "
           "an initially empty active profile. Fresh means a new profile won. These labels use the "
           "completed group's outcome. They were unavailable to the forecasts.","",
           "Values are raw bits saved by the foreign rule per tick against the indicated control. "
           "Delay accepts every pending update, Positive accepts favorable credit, Never discards "
           "every pending update and Local fits the same rule on matched destination history. "
           "Sum losses before width mixing, pooling all corresponding observations over 32 widths "
           "once per seed and averaging over all 16 seeds. Tick counts show the inventory for one "
           "seed. The widths overlap on the same raw bits. The comparisons are descriptive. "
           "A dash means no observations.","",
           "| Assignment | Ticks | "+" | ".join(CONTROLS)+" |","| --- |"+" ---: |"*6]
    def row(name,n,values):
        out.append(f"| {name} | {n:,} | "+" | ".join(show(v) for v in values)+" |")
    for name,(n,values) in zip(CATEGORIES,full,strict=True):
        row(name,n,values)
    out.extend(["","### Sensitivity to deleting two destinations","",
                "Each range spans the 36 possible pairs, without refitting the historical rules. "
                "Only omissions with observations are included in that row's range.","",
                "| Assignment | Pairs with ticks | "+" | ".join(CONTROLS)+" |",
                "| --- |"+" ---: |"*6])
    for j,name in enumerate(CATEGORIES):
        cells = [v[j][1] for v in drops if v[j][0]]
        fields = [f"[{show(min(col))}, {show(max(col))}]" for col in zip(*cells,strict=True)]
        out.append(f"| {name} | {len(cells)} | "+" | ".join(fields or ["—"]*5)+" |")
    out.extend(["","### Raw savings by destination","",
                "| Destination and assignment | Ticks | "+" | ".join(CONTROLS)+" |",
                "| --- |"+" ---: |"*6])
    for label,home in zip(HOMES,homes,strict=True):
        for name,(n,values) in zip(CATEGORIES,home,strict=True):
            row(f"{label}, {name.lower()}",n,values)
    return out


def render(d,a,x):
    pooled,omissions = ratios(a,x)
    conclusion = ("Even this relaxation stays below 2%." if pooled[-1]<2 else
                  "The bound leaves 2% possible in the enlarged class.")
    out = ["# Do the delayed writes help on returns?","",
           f"**{float(pooled[-1]):.6f}%** is the ceiling on additional charged savings when the "
           "analyst can select a different mask trajectory for each group with the answers in hand. "
           f"{conclusion} This diagnostic cannot qualify a learner. "
           "Only the [primary screen](RESULTS.md) governs eligibility.","",
           *attribution(x),"","## Answer-aware savings with free fallback","",
           "Keep the lowest full-query cost among columns 0–106 on each visit. Savings use the "
           "original pooled charge. The first row chooses a whole trajectory and width per query. "
           "The next two choose the cheapest group at every width and take the best width or mix "
           "all 32 optimized paths with equal initial weights. The last row bounds Bayesian mixtures "
           "with arbitrary initial weights over fixed schedules. All four waive search, specification "
           "and additional evaluation costs.","",
           "| Analyst choice | Savings | Drop one destination | Without weather |",
           "| --- | ---: | ---: | ---: |"]
    for i,(name,r) in enumerate(zip(NAMES,pooled,strict=True)):
        vals = [float(o[i]) for o in omissions]
        out.append(f"| {name} | {float(r):.6f}% | [{min(vals):.6f}%, {max(vals):.6f}%] | {vals[3]:.6f}% |")
    out.extend(["","### Prices before fallback","",
                "Loss in bits per query with the first minimizing width in parentheses. "
                "Distinct counts the different mask indices used at the best schedule width, including "
                "the first group. A tie selects the smallest mask. The allowance is an integer number "
                "of bits for a one-unit output tolerance.","",
                "| Destination | Best mask | Best schedule | Distinct | Uniform mixture | Allowance | Ceiling if omitted |",
                "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"])
    for w,name in enumerate(HOMES):
        row = [name]
        for cost in x["totals"][w].T:
            i = int(cost.argmin())
            row.append(f"{int(cost[i])/_UNIT:.3f} ({i+2})")
        distinct = int((x["frequencies"][w,i]>0).sum())
        row.extend([str(distinct),f"{int(x['costs'][w,1])/_UNIT:.3f}",str(x["rounding"][w]),
                    f"{float(omissions[w][-1]):.6f}%"])
        out.append("| "+" | ".join(row)+" |")
    out.extend(["","### Scope of the ceiling","",
                "The 256 trajectories each retain their own private counts and updates. Every group "
                "is taken intact from one trajectory, including the initial and any partial group. "
                "Choices never change later estimates. The sum of minimum group costs therefore "
                "attains the lowest possible single-width price under this relaxation. This leaves "
                "open changing the actual archive assignments or producing other count histories.","",
                "A Bayesian mixture likelihood is a weighted average of fixed trajectory likelihoods. "
                "At each tick let m be the lowest observed assigned code over all widths and masks. "
                "An output within one wire unit of the exact posterior prediction can increase the "
                "likelihood by at most (m+1)/m. Integer cross multiplication bounds the product over "
                "time. A further 0.001 bit covers tariff error. The bound assumes Bayesian updating "
                "after the initial choice of weights.","",
                "## Checks and cost","",
                "The [replay](../bound.py) recomputed each winning identity and credit cell from "
                "the chronological history of assignment vectors. All 2,304 mask paths and nine "
                "immediate paths matched the published prefix prices and hashes. Integer posterior "
                "products checked the immediate, never, delay, positive and optimized mixtures "
                "on every bit. The public audit checks aggregate prices, event counts, aliases, "
                "receipts and arithmetic. Rebuilding forecasts requires private streams.","",
                f"The diagnostic took {d['cpu_s']:.2f} CPU seconds and {d['elapsed_s']:.2f} elapsed "
                f"seconds with {len(d['reused'])} of nine query checkpoints reused. This includes "
                "input verification, primary audit, reconstruction, search and internal checks. "
                "Separate reporting and audit invocations are outside this timing.","",
                "| Work | Count |","| --- | ---: |",
                f"| Width ticks | {9*32*N:,} |",
                f"| Independent assignment checks | {9*sum(N//s-1 for s in WIDTHS):,} |",
                f"| Mask width codes and schedule search prices each | {9*32*256*N:,} |",
                f"| Assignment prices including repeated masks | {9*32*21*N:,} |",
                f"| Mask, immediate and optimized mixture terms | {9*32*258*N:,} |",
                f"| Full-grid mask output prices | {9*256*N:,} |",
                f"| Mask and immediate output prices across prefixes | {9*257*(200+800+N):,} |",
                f"| Group choices including initial and partial groups | {9*sum((N+s-1)//s for s in WIDTHS):,} |",
                f"| Selected group replay prices | {9*32*N:,} |",
                f"| Exact posterior checks | {9*5*N:,} |",
                f"| Wire tariffs verified | {65535:,} |","",
                "[Registration](../SCREEN.md) · [Receipt](bound.json) · [Aggregate prices and counts](bound.npz)"])
    return "\n".join(out)+"\n"
