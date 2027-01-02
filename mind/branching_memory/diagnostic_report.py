"""Render independent one-decision comparisons and the group switching bound."""
from innovation.report import HOMES
from pooling.tables import _UNIT


CELLS = ("Far, immature", "Far, mature", "Close, immature", "Close, mature", "All")
RATES = ("Runner vs leader", "Mix vs leader", "Foreign vs leader", "Foreign vs mix",
         "Foreign vs local")
CHOICES = ("Best mask and width", "Group choices, best width",
           "Group choices, uniform mixture", "Arbitrary starting weights, ceiling")
WIDTHS = range(2, 34)
N = 1600


def show(value):
    return "—" if value is None else f"{float(value):+.7f}"


def span(values):
    present = [v for v in values if v is not None]
    return f"[{show(min(present))}, {show(max(present))}]" if present else "—"


def rates(out, label, records):
    out.extend(["", f"| {label} | Groups | Ticks | " + " | ".join(RATES) + " |",
                "| --- |" + " ---: |" * 7])
    for name, (groups, ticks, *values) in records:
        out.append(f"| {name} | {groups:,} | {ticks:,} | " +
                   " | ".join(map(show, values)) + " |")


def probes(x, full, homes, single, pairs):
    groups, ticks = full[-1][:2]
    last = int((x["last"] < 4).sum())
    updates = len(HOMES) * sum(N // s - 1 for s in WIDTHS)
    out = ["## What changed on the very next group?", "",
           f"Of {updates:,} complete updates to the greedy history, {groups + last:,} had a "
           f"distinct runner. We scored the {groups:,} with a complete next group, covering "
           f"{ticks:,} ticks. The other {last:,} had no complete follow-up. Each probe reused "
           "the same prefix for the leader, runner and posterior mixture, then discarded both "
           "alternatives. No probe changed a later decision.", "",
           "Close means the runner had at least half the leader’s mass. Mature means the winning "
           "profile held at least five groups after the update. Positive rates favor the first "
           "named choice in bits saved per eligible tick. The foreign and local rules chose "
           "between the leader and the mixture at each greedy decision. Prices pool ticks across "
           "widths before mixing. Paired choices are averaged across 16 seeds. Counts include each "
           "width once, so observations overlap. A dash means no ticks."]
    rates(out, "Decision", zip(CELLS, full, strict=True))
    out.extend(["", "### Prices in raw bits", "",
                "Changed counts ticks whose wire code differed from the leader. Prices sum in "
                "integer units of 2⁻⁴⁹ bit before conversion.", "",
                "| Decision | Leader | Runner | Mix | Runner changed | Mix changed |",
                "| --- | ---: | ---: | ---: | ---: | ---: |"])
    prices = x["prices"].astype(object).sum(axis=(0, 1))
    changed = x["changed"].sum(axis=(0, 1))
    for name, costs, counts in zip(CELLS, [*prices, prices.sum(axis=0)],
                                   [*changed, changed.sum(axis=0)], strict=True):
        fields = [*(f"{int(v)/_UNIT:,.3f}" for v in costs), *(f"{v:,}" for v in counts)]
        out.append(f"| {name} | " + " | ".join(fields) + " |")
    out.extend(["", "### Sensitivity to omitting destinations", "",
                "Ranges span defined subsets after removing one or two queries without refitting. "
                "The count gives subsets with ticks. Weather uses the 2016–2025 continuation. "
                "Its historical segments remain available to other homes when weather is omitted.", "",
                "| Omitted | Decision | Subsets | " + " | ".join(RATES) + " |",
                "| --- | --- |" + " ---: |" * 6])
    for k, rows in ((1, single), (2, pairs)):
        for i, cell in enumerate(CELLS):
            n = sum(r[i][1] > 0 for r in rows)
            values = [span(r[i][j] for r in rows) for j in range(2, 7)]
            out.append(f"| {k} | {cell} | {n}/{len(rows)} | " + " | ".join(values) + " |")
    out.extend(["", "### By destination"])
    rates(out, "Home and decision",
          ((f"{name}, {cell.lower()}", row)
           for name, rows in zip(HOMES, homes, strict=True)
           for cell, row in zip(CELLS, rows, strict=True)))
    return out


def bound(x, pooled, omissions):
    weather = HOMES.index("Weather")
    out = ["## How much could switching among complete trajectories save?", "",
           "These choices use the answers. Each visit retains the cheapest whole query among "
           "columns 0–117 as a free fallback. The denominator is the original pooled price plus "
           "5,504 + 51,200 / 65,536 bits per visit. Search and additional evaluation are free "
           "in this calculation.", "",
           "| Analyst choice | Charged savings | Drop one home | Without weather |",
           "| --- | ---: | ---: | ---: |"]
    for i, (name, rate) in enumerate(zip(CHOICES, pooled, strict=True)):
        vals = [float(r[i]) for r in omissions]
        out.append(f"| {name} | {float(rate):.7f}% | [{min(vals):.7f}%, {max(vals):.7f}%] "
                   f"| {vals[weather]:.7f}% |")
    out.extend(["", "### Query prices before fallback", "",
                "Prices are bits with the first minimizing width in parentheses. Distinct counts "
                "mask indices used at the best schedule width. The smallest mask wins ties. "
                "Allowance gives the integer rounding allowance in bits.", "",
                "| Home | Best fixed mask | Best schedule | Distinct | Uniform mix | Allowance | Ceiling if omitted |",
                "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"])
    for w, name in enumerate(HOMES):
        values = [name]
        for cost in x["totals"][w].T:
            i = int(cost.argmin())
            values.append(f"{int(cost[i])/_UNIT:,.3f} ({i + 2})")
        count = int((x["frequencies"][w, i] > 0).sum())
        values.extend([str(count), f"{int(x['costs'][w, 1])/_UNIT:,.3f}",
                       str(x["rounding"][w]), f"{float(omissions[w][-1]):.7f}%"])
        out.append("| " + " | ".join(values) + " |")
    out.extend(["", "Each width can take every group intact from any of 16 trajectories, "
                "including the initial and partial groups. Each trajectory keeps its own history. "
                "An analyst can choose the cheapest group each time, then select a width or mix "
                "the optimized paths from equal initial weights. The bound excludes policies "
                "that change the subsequent histories.", "",
                "The likelihood of an exact Bayesian mixture with arbitrary starting weights "
                "cannot exceed the best fixed schedule likelihood. If m is the smallest code "
                "assigned to the observed bit across masks and widths, a one-unit deviation from "
                "the exact posterior increases likelihood by at most (m+1)/m. The ceiling allows "
                "for the product of these factors and another 0.001 bit for tariff error."])
    return out


def render(d, a, x):
    from branching_memory.diagnostic import ratios, strata

    pooled, omissions = ratios(a, x)
    full, homes, single, pairs, passed = strata(a, x)
    outcome = "met" if passed else "missed"
    relation = "below" if pooled[-1] < 2 else "at or above"
    width_ticks = len(HOMES) * len(WIDTHS) * N
    updates = len(HOMES) * sum(N // s - 1 for s in WIDTHS)
    choices = len(HOMES) * sum((N + s - 1) // s for s in WIDTHS)
    out = ["# Does a close second history help?", "",
           f"The local cue **{outcome}** its registered criterion. Mixing saved "
           f"**{show(full[2][3])}** bit per tick against the leader for close immature decisions "
           f"and **{show(full[3][3])}** for close mature decisions. The immature saving must "
           "reach 0.001, exceed the mature saving and stay positive after every single omission.", "",
           f"The ceiling on charged savings from switching among the fixed paths was "
           f"**{float(pooled[-1]):.7f}%**, {relation} 2%. Neither diagnostic can establish "
           "transfer or change eligibility under the [primary screen](RESULTS.md).", "",
           *probes(x, full, homes, single, pairs), "", *bound(x, pooled, omissions), "",
           "## Verification and cost", "",
           "The [independent replay](../shadow.py) used literal change histories and merged "
           "successors by their counts. It reproduced the decision histograms, transition "
           "statistics, mixed forecast hashes and prefix prices for all 16 masks on all nine "
           "queries. Integer posterior checks covered every mask and the optimized mixture. "
           "The archive includes forecast digests for the best schedule width and uniform mix.", "",
           f"The diagnostic took {d['cpu_s']:.2f} CPU seconds and {d['elapsed_s']:.2f} elapsed "
           f"seconds, reusing {len(d['reused'])} of nine query checkpoints. Counts below describe "
           "the full reconstruction. The independent replay shares identical parent reads. "
           "Separate audit and rendering time is excluded.", "",
           "| Work | Count |", "| --- | ---: |",
           f"| Width ticks | {width_ticks:,} |",
           f"| Complete mask updates | {16 * updates:,} |",
           f"| Mask codes and group search prices each | {16 * width_ticks:,} |",
           f"| Probe prices across three alternatives | {3 * full[-1][1]:,} |",
           f"| Probe prices rechecked before partitioning | {3 * full[-1][1]:,} |",
           f"| Group choices including boundaries | {choices:,} |",
           f"| Selected schedule tick prices | {width_ticks:,} |",
           f"| Width mixture terms across 17 paths | {17 * width_ticks:,} |",
           f"| Exact posterior checks | {17 * len(HOMES) * N:,} |",
           f"| Mask mixture prices | {16 * len(HOMES) * N:,} |",
           f"| Mask prices across three prefixes | {16 * len(HOMES) * (200 + 800 + N):,} |",
           f"| Best schedule and uniform mixture prices | {2 * len(HOMES) * N:,} |", "",
           "[Registration](../SCREEN.md) · [Analysis](../diagnostic.py) · "
           "[Receipt](diagnostic.json) · [Evidence](diagnostic.npz)"]
    return "\n".join(out) + "\n"
