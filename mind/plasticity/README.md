# How much do shared learning rates help?

**The foreign update scales improved the private predictor, but their additional opportunity was only 0.03220% of charged cost.** That is 308.59 bits in 144 queries, or 2.14 bits per query. The threshold required 133.09 bits per query. The [registered rule](SCREEN.md) therefore excludes this family from newcomer training.

The external judge estimated which of 64 lagged observations had stable correlations in disjoint halves of earlier training segments. It transferred positive rates only. A fresh predictor still had to learn every signed weight itself, after each outcome. The original sandboxed worker supplied baseline forecasts and learned from the same raw bits. The worker never received information from this analysis.

## Where the benefit survived

* On an earlier 200-byte support, the expanded menu selected a foreign rule for 89 of 144 queries. All 89 forecast sequences changed. Forward savings were **0.03322%** over the original menu and **0.03313%** over adding the same number of shuffled options. The respective eight-panel 95% intervals were [0.02365, 0.04277] and [0.02300, 0.04325] percent. Hindsight also improves the reference, so the difference of two hindsight minima need not bound the difference of two forward choices.
* Restricted to each rate family, transfer saved **0.02433%** against within-fragment adaptation, with panel interval [0.00500, 0.04366] percent. It lost **0.06618%** to a fit using 1,024 historical bytes from the destination. A newcomer would lack this local history. Continuing private updates helped. Stopping after 25 bytes or reverting to uniform rates with coefficients intact both increased 200-byte cost.
* With the neutral starting probability alone, foreign rates used 5.75865 bits per byte, private rates 5.80919, and the long local fit 5.69310. The difference against private rates narrowed to 0.00810 bits per byte when the stronger native offsets were available. These familiar streams are shared across every comparison. All 16 seeds were retained, with eight distinct panels of donor segments.

## Why a good initial bias falls short

The [history check](HISTORY.md) accumulated two more segments per source each round, holding fresh recipient settings fixed. Mean cost across 25, 100 and 200 bytes fell by 0.007032 bits per byte, rose by 0.000607, then fell by 0.000482. Dropping any one destination preserved the second transition's loss. Allowing each round to choose its settings from support yielded exactly the same settings. The total movement in rates also declined. More data refined a useful initial preference without sustaining improvement.

This check is deterministic. An independent implementation matched all 4,608 requested archived path comparisons including repeated seeds. The [tables](results/RESULTS.md) show every contrast, home, prefix and omission range. Neither the main screen nor the history check measures retention or transfer to unseen kinds.

## Cost and provenance

The [receipt](results/summary.json) records 44,369,664 native steps including restart, 288 static fits and 77,414,400 external forecast evaluations. Static fits used 2,064,384 complete rows. The 288 private fits additionally used 221,184 rows. Together this accounts for 146,276,352 lag products and 258,048 products of paired covariance estimates. The history check separately used 516,096 rows. One hypothetical rate vector alone costs 4,096 bits at binary64 precision before the 65 private coefficients, history and update code. The opportunity denominator waives these extra costs. See [verification and replay](REPRODUCE.md) for the charge, source versions, archives and recovery procedure.
