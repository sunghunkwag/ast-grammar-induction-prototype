# Can a learner transfer a better way to update itself?

**No candidate qualified.** Across nine familiar domains and 16 paired seeds, the transferred optimizer added **0%** to the best available baseline with free fallback. The [registration](SCREEN.md) required **2%** after charging for programs and computation. We trained historical policies and tested them in the external judge. We omitted a new native learner and kept development and both sealed panels closed.

One finding is worth following up. Remembering **how surprising** recent bits were helped in eight domains. Moving remembered gradient directions to the wrong coordinates also helped, in seven domains. The second result challenges the case for using the learned direction of earlier corrections. Both effects describe these nine domains and require fresh confirmation.

![Per-domain effects of removing or scrambling the optimizer's private memory](results/effects.png)

## What traveled across domains?

The [previous experiment](../featurefit/README.md) improved average predictor loss while hurting the mixture that actually made forecasts. Here we froze the input features and learned a rule for changing each predictor after disclosure. It could adjust the size of the next correction and add momentum from previous errors. Only eight coefficients traveled, occupying 16 bytes. Each recipient began with empty private memory and no information about its domain. The independent Python judge scored each prediction before revealing the next bit.

Each historical fit used four optimization steps through 128 bytes of private adaptation. We trained five conditions on each of 72 historical segments. The full update, called Step, minimized the ideal mixture's predictive loss. **All 72 training losses fell**, from 0.489800 to 0.476895 nats per bit on average. We combined one fit from each of eight other domains and compared it with an equal volume of local training. Seeds eight apart use the same historical panel. This gives eight panels with overlapping training domains.

## Where did the benefit disappear?

The [screen](results/RESULTS.md) added Step to 258 existing or local alternatives. Even granting the judge a free choice after scoring the entire 200-byte query, Step was more expensive in **all 144 visits**, by 93.60 bits at best and 175.89 on average. The 2% threshold required an average saving of 132.91 bits per visit. Choosing on an earlier support fragment never selected Step either.

The [selection bound](results/ENVELOPE.md) went further. Even choosing the best of 135 foreign histories after seeing each correct bit, with fallback to the best complete baseline, saved zero. This rules out selection alone among these fixed histories on these queries. Changing the predictions themselves remains open.

### What helped against individual controls?

Raw savings are the control's loss minus Step's, in bits per byte over the full query. Intervals are descriptive paired 95% Student intervals across nine destination means. The [full tables](results/RESULTS.md#does-the-training-objective-change-the-value-of-memory) also report historical panels, omissions, individual seeds and disjoint windows.

| Comparison | Saving | Across domains | Domains favoring Step |
|---|---:|---:|---:|
| Fixed update from scratch | +0.01293 | [−0.07914, +0.10500] | 5/9 |
| Same training volume from the recipient | −0.07035 | [−0.16755, +0.02685] | 3/9 |
| Refit from scratch every 256 disclosed bits | +0.06386 | [−0.07573, +0.20345] | 8/9 |
| Train on mean predictor loss | +0.05268 | [−0.06468, +0.17004] | 5/9 |
| Remove earlier surprise | +0.02631 | [+0.00807, +0.04456] | 8/9 |
| Shift the gradient memory one coordinate | −0.01965 | [−0.03892, −0.00037] | 2/9 |

Against the fixed update, savings fell from **+0.08028** for bytes 1–25 to **+0.02979** for bytes 26–100 and **−0.01656** for bytes 101–200. Dropping direct momentum saved 0.02341 over the last 100. The earlier feature replay control also beat Step by 0.12124 in this final window. These repeated comparisons share observations and have no correction for multiple exploratory analyses.

[Training on the mixture](results/WIDTHS.md) addressed part of the earlier mismatch. Step beat Fixed by 0.01272 comparing their best widths in hindsight and by 0.01293 after mixing, while losing 0.10432 on average width loss. The improvement attributable to memory under mixture training versus mean training was +0.02062 with an interval of [−0.00691, +0.04815].

The [directional check](results/DIRECTION.md) separates a useful initial direction from a useful complete move. At the fixed rule the derivative pointed toward lower loss in 64 of 72 panel and destination combinations. Only 38 improved after the full move. The initial linear estimate of +0.07305 fell to +0.01352 at the actual fitted parameters and +0.01293 after rounding. This locates most of the discrepancy before rounding. The judge computed derivatives after the predictions were fixed. They cannot guide any fit.

## Did learning accelerate?

![Order sensitivity and adaptation relative to five controls](results/curve.png)

The original sequence gave three increasing savings on the average of the 25, 100 and 200-byte rates. That pattern was sensitive to both ordering and measurement. Each round added 256 historical bytes per donor.

| Raw savings in bits per byte | 1 → 2 | 2 → 3 | 3 → 4 |
|---|---:|---:|---:|
| Mean of the three prefix rates, chronological | +0.001064 | +0.001096 | +0.001366 |
| Same measure averaged over all orders | +0.000866 | +0.000290 | +0.000153 |
| Full 200 bytes, chronological | +0.002791 | −0.000672 | −0.000267 |
| Final 100 bytes, chronological | +0.004533 | −0.002061 | −0.001586 |

Only [20 of 2,520 orders](results/ORDER.md) sustained three positive, nonshrinking prefix gains. Omitting one domain at a time gave 11 to 26 such orders. The original pattern survived five of nine omissions. These orders reuse the same observations. They provide a sensitivity check, with no independent replications.

A [post hoc control](results/AVERAGING.md) averaged the predictions of the separate pair policies instead of their weights. In round four it beat weight averaging on all three measures for the chronological order and the average over orders, including each single-domain omission. The chronological full-query advantage was just 0.00262 bits per byte (95% interval −0.00215 to +0.00739). Four separate policies cost four times the private readout storage and require four forecast paths. This comparison offers no evidence for an equal-compute advantage.

[One of three retention checks](results/RETENTION.md) passed. On early donor segments, accumulation beat keeping only the latest pair by 0.00408 bits per byte [0.00233, 0.00584]. On the omitted domain, the early comparison gave +0.00096 [−0.00524, +0.00717] and the late comparison against a frozen first pair gave −0.00080 [−0.01069, +0.00909]. General retention remains unproven.

## Decision and next question

Retire this recurrent optimizer. A more specific question is whether a recipient can learn how uncertain its **current readout** is. A private estimate of uncertainty could shrink corrections in well-observed directions and reopen learning when prediction errors exceed expected variation. The [research ledger](../CONTINUE_RESEARCH.md#next-mechanism-to-investigate) outlines how to distinguish that hypothesis from fixed regularization and simple error scaling. It needs its own registration and fresh observations.

[Reproduce the analysis, costs and restart checks](REPRODUCE.md) · [Primary decision](results/summary.json) · [Judge](../judge/metastep.py) · [Independent implementation](direct.py)
