"""Render the single-width and Bayesian bounds from verified aggregate prices."""
from innovation.report import HOMES
from regimes.bound import N,NAMES,WIDTHS,_UNIT,ratios


def render(d,a,x):
    pooled,omissions = ratios(a,x)
    conclusion = ("Even this relaxation stays below 2%." if pooled[-1]<2 else
                  "This bound leaves 2% possible for the larger class.")
    out = ["# Could perfect timing make these dormant profiles useful?","",
           f"**{float(pooled[-1]):.6f}%** is the upper bound on additional charged savings for "
           f"the registered archive with a choice at every group. {conclusion} The analyst can "
           "see the answers. These schedules cannot qualify a learner. The [primary screen](RESULTS.md) "
           "alone determines eligibility.","",
           "## Savings with free fallback","",
           "Each comparison retains the least costly full-query forecast among columns 0–95 "
           "on every visit. Savings use the original pooled charge. The first row selects one of "
           "256 masks and one width per query. The next rows grant separate permissions for each "
           "group at each width. They select the best single width or use a Bayesian mixture "
           "with equal initial weights on the 32 optimized width trajectories. The final row "
           "allows arbitrary starting weights over all fixed trajectories of these schedules. "
           "Every row waives the cost of search and specifying the choices.","",
           "| Analyst choice | Savings | Drop one destination | Without weather |",
           "| --- | ---: | ---: | ---: |"]
    for i,(name,r) in enumerate(zip(NAMES,pooled,strict=True)):
        vals = [float(o[i]) for o in omissions]
        out.append(f"| {name} | {float(r):.6f}% | [{min(vals):.6f}%, {max(vals):.6f}%] | {vals[3]:.6f}% |")
    out.extend(["","## Prices before fallback","",
                "Loss in bits per 200-byte query. Parentheses give the first minimizing width. "
                "The allowance bounds the likelihood advantage in bits at a one-unit wire tolerance. "
                "Excluding a destination leaves the other fits unchanged.","",
                "| Destination | Best mask | Best schedule | Uniform mixture | Allowance | Ceiling if omitted |",
                "| --- | ---: | ---: | ---: | ---: | ---: |"])
    for w,name in enumerate(HOMES):
        row = [name]
        for cost in x["totals"][w,:,4:].T:
            row.append(f"{int(cost.min())/_UNIT:.3f} ({int(cost.argmin())+2})")
        row.extend([f"{int(x['costs'][w,1])/_UNIT:.3f}",str(x["rounding"][w]),
                    f"{float(omissions[w][-1]):.6f}%"])
        out.append("| "+" | ".join(row)+" |")
    out.extend(["","## Which permission won at the best schedule width?","",
                "One decision covers a whole group. The first group and a possible partial final "
                "group both count. Ties favor neither, then recent, older and both. Every positive "
                "read count therefore represents a strict improvement over denying both for that "
                "group. The last column sums those savings against denial at the same width.","",
                "| Destination | Width | Neither | Recent | Older | Both | Bits saved |",
                "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"])
    for w,name in enumerate(HOMES):
        i = int(x["totals"][w,:,5].argmin())
        prices = x["totals"][w,i]
        row = [name,str(i+2),*map(str,x["counts"][w,i]),f"{(int(prices[0])-int(prices[5]))/_UNIT:.3f}"]
        out.append("| "+" | ".join(row)+" |")
    out.extend(["","## What the bound covers","",
                "Permissions affect only the forecast. The unrestricted archive still determines "
                "every write, so the sum of the least costly complete group paths is the lowest "
                "possible loss at a fixed width. Each path includes conditioning on earlier "
                "observations within the group. Granting different permissions at individual "
                "bits or changing which profiles are written or evicted would change the question.","",
                "A Bayesian mixture has likelihood equal to a weighted average of its fixed members’ "
                "likelihoods. The largest member likelihood is an upper bound even if the analyst "
                "chooses the initial distribution after seeing the query. At each bit let m be the "
                "minimum assigned code over the four permissions and 32 widths. An output within "
                "one wire unit of the exact posterior forecast can increase likelihood by at most "
                "(m+1)/m on that bit. Integer cross multiplication gives a ceiling in bits on the "
                "product across time. A further 0.001 bit covers the verified tariff precision. "
                "This does not cover arbitrary changes to the width weights during a query.","",
                "## Checks and cost","",
                "The [replay](../bound.py) decodes each permission from the recorded rule definition "
                "and the freshly reconstructed archive. All 2,304 mask trajectories matched the "
                "published full prices, prefix prices and forecast hashes. Exact integer posterior "
                "products checked the optimized mixture and the mask-zero and mask-255 mixtures "
                "at every bit. Public checks cover the aggregate archive, prices, fallback, "
                "inventory and receipt digests. Rebuilding forecasts requires the private streams.","",
                f"The diagnostic took {d['cpu_s']:.2f} CPU seconds and {d['elapsed_s']:.2f} elapsed "
                f"seconds with {len(d['reused'])} of nine query checkpoints reused. The receipt "
                "covers input verification, the primary audit, reconstruction, search and internal "
                "checks. Separate reporting and verification runs are outside this timing.","",
                "| Work | Count |","| --- | ---: |",
                f"| Archive width ticks | {9*32*N:,} |",
                f"| Generated permission and control codes | {9*32*N*6:,} |",
                f"| Mask mixture terms and individual width prices each | {9*32*256*N:,} |",
                f"| Mask output prices per full-grid pass | {9*256*N:,} |",
                f"| Mask output prices across three prefixes | {9*256*(200+800+N):,} |",
                f"| Group decisions including initial and partial groups | {9*sum((N+s-1)//s for s in WIDTHS):,} |",
                f"| Four-head prices | {9*32*4*N:,} |",
                f"| Selected group replay prices | {9*32*N:,} |",
                f"| Optimized mixture terms | {9*32*N:,} |",
                f"| Exact posterior checks | {9*3*N:,} |",
                f"| Wire tariffs verified | {65535:,} |","",
                "[Registration](../SCREEN.md) · [Receipt](bound.json) · [Aggregate prices and counts](bound.npz)"])
    return "\n".join(out)+"\n"
