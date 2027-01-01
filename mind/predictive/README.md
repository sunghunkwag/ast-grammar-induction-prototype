# Predictable internal change did not improve the forecast

**Omit this rank-two predictive state.** Across all 144 visits the external judge found **0.001005%** charged headroom against the strongest registered whole-fragment reference. The optimization bounds were [0.00100478%, 0.00100508%], far below 2%. Without free fallback the candidate lost 0.28888% of the original charge. This result rules out the specified compact readout under this decision rule. Other forms of state remain open.

## What the state learned

For each seed the transition was estimated on the earlier fragments of eight *other* homes. All 144 matrices had rank two. Predicting the next change in private voices reduced squared error by **10.11%** against predicting zero change, with a paired 95% seed interval of [9.68%, 10.53%]. The effect appeared in every home and seed mean. This statistic measures the internal dynamics. The forecast of the next external bit is the task that matters here. First differencing alone can create negative autocorrelation, so the internal statistic also admits a simple explanation unrelated to transferable skill.

When we fitted only the readout on the held home's earlier support and froze it for the following query, the predicted state improved on the original pool. A direct difference could explain that gain. Disrupting the temporal order even helped slightly on the main query. The strongest prior delayed reader remained ahead on every seed mean. The private recipients started empty, and all original predictions and final states matched a second, unmodified worker.

| Reference | Forward savings as % of pool charge | Paired 95% interval |
| --- | ---: | ---: |
| Pool | +0.15230 | [+0.14113, +0.16347] |
| Direct difference | −0.00350 | [−0.00960, +0.00260] |
| Same matrix without recurrence | −0.00252 | [−0.00840, +0.00336] |
| Same model with a fixed 64-tick delay | −0.01010 | [−0.01574, −0.00446] |
| Same factors with scrambled time | −0.00945 | [−0.01513, −0.00376] |
| Prior delayed AdaGrad | −0.37475 | [−0.41880, −0.33068] |

The stored summary pools bits for the primary percentages. Seed intervals give equal weight to the 16 paired ratios, conditional on these particular streams. They are exploratory. Starting a different fragment three bits out of phase yielded 9.51% less internal error and a forward loss of 0.42828% of charges against prior delayed AdaGrad. The content also changed. On the original query, the 64-tick matched readout saved 0.00315% [−0.00259%, +0.00890%] against the mean of 63 and 65 ticks. The evidence does not isolate a universal timing relation.

## Prices, search and reproducibility

The primary query pool cost 168,772.78 raw bits and 961,461.28 charged bits. The best reference cost 163,227.58 raw bits and the state readout 166,005.08 before fallback. All readout fits receive free parameters in the opportunity calculation. With standalone float32 parameters the program charges per visit would be 5,504 for pool, 5,536 with the intercept alone, 5,792 with a direct readout, 6,816 with the two factors and readout, and 14,752 for the original dense delay. Add 0.78125 bits per visit for 51,200 neuron steps. A rank-two transition has up to 28 independent degrees of freedom and the readout nine. External solver cost is included in CPU measurements. Dynamic memory rent remains unpriced.

A completed run on four workers made 144 transition estimates, 3,456 bounded fits, 228,080 solver evaluations and 2,304 forward scores. Eight fits did not signal convergence. The reported decision uses bounds that include unresolved optimization error. Including reconstruction this run used 46,728,960 physical neuron steps, 342.81 CPU seconds and 115.49 seconds elapsed. The [earlier restart failure and diagnosis](RESTART.md) added 46,780,160 steps. Its exact CPU cost was unavailable. All four seed-16 donor states, 36 home visits and 952 post-restart packets were reproduced. A redundant cache refresh explains why an extra stream entry changed a snapshot digest.

[Registration](SCREEN.md) · [All scalar results](results/visits.csv) · [Every seed and home](results/summary.json) · [Independent bound audit](verify.py) · [Restart evidence](restart.py)

## Follow-up on the apparent 10.11% internal improvement

A [registered post-result test](NULL.md) replicated the voice digests, final states, transition hashes and original squared errors on all 288 support and query visits. One learned scalar coefficient trained on the other eight supports reduced error by **13.52%**, beating the rank-two matrix on every seed mean. Simply multiplying the current difference by −0.5 reduced error by **12.62%**. Even when training levels were shuffled before differencing, the same matrix estimator still saved 9.09%. Compared with shuffled training, real order added 1.02 percentage points [0.49, 1.52]. Compared with the single learned coefficient the rank-two model lost 3.41 points [3.02, 3.76].

Differencing reuses the middle measurement with opposite signs. Even independent levels can give predictable changes. These controls show why a reduction versus zero change alone is weak evidence for transferable temporal knowledge. This analysis used the original fragments and did not affect eligibility. It consumed another 29,491,200 steps and 226.80 CPU seconds in 76.62 seconds.

[All controls](results/null.json) · [Per-visit residual errors](results/null.csv) · [Reproduction commands](REPRODUCE.md)
