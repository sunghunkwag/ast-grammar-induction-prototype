# Can domains share a prior over small transition programs?

**The foreign prior helped a slow private learner start faster. A simple private frequency estimate was stronger over the full query.** The [registered search](SCREEN.md) saved 4.632 bits out of 954,884.241 charged bits in hindsight, improving one query in 144. The **0.000485%** opportunity missed the 2% implementation cutoff. The gain was 0.002856% relative to raw pooled loss. Earlier support never chose the foreign addition over the full reference, even when all native options were removed.

## What the recipient learns

At each recurring raw-bit suffix the recipient starts with a distribution over 513 small programs. Each program predicts a change relative to the last observation at that suffix from the last three changes. After disclosure the recipient updates its private posterior for that suffix. Other homes supply only the initial distribution. The external judge fits it from historical segments by expectation maximization, excluding the destination. The [pooling rule](../pooling/README.md) had discarded all within-key order.

The full foreign fit beat uniform weights, the shuffled distribution, the orderless subset and use of the prior without posterior updating. The historical destination fit beat the foreign fit. Its training uses earlier bytes a new destination would lack. With independent support selection, 200-byte raw losses were 6.33916 bits per byte for the foreign fit, 6.50834 for private refitting every 400 ticks, 6.17257 for private counts of ones, and 5.44810 for the native reference menu. These alternatives have different costs. The first two use the same program family with different sources of training data.

## Did it reduce the need for observations?

![Savings by query window with uncertainty over eight repeated donor panels](results/windows.png)

In the [common-depth comparison](results/WINDOWS.md), transfer saved **0.27173 bits per byte** against private refitting in the first 25 bytes, with a 95% panel interval of [0.25993, 0.28354]. That clears the exploratory early threshold. The private refit was still using a uniform prior throughout that window. Against simple counts the early advantage was only 0.00893 [−0.00509, 0.02295]. Over 200 bytes the count predictor saved **0.15651** [0.14410, 0.16892] relative to transfer.

The [confidence check](results/RANGE.md) reproduced all 1,728 paired paths and 5,184 prefix losses with a chronological implementation. Clamping private counts to the programs' range of 12.5% to 87.5% changed 22.06% of query forecasts. This closed **42.00%** of the gap, below the specified half. Counts still saved **0.09077** [0.07836, 0.10319] bits per byte. The residual remained positive on dropping any single home, although the programs won on ECG and seismogram. The selected depth at each home was identical across all donor panels, so the clipping penalty has zero panel variation. Its mean ranges from 0.05004 to 0.07512 on dropping one home. This intervention cannot establish how a different noise model would train.

## What limits improvement?

A [likelihood calculation](results/RESULTS.md) estimated at most **0.002462%** charged savings even with an arbitrary static prior fitted separately to each query. Its numerical slack includes favorable wire rounding. It applies only when all keys in the same query start with a common prior at the selected fixed depth. It provides little reason to spend more iterations on fitting that distribution.

More donor history changed over 10,000 of 14,400 forecasts on each round. Adjacent mean prefix savings were −0.002039, +0.003100 and +0.000977 bits per byte. Changes in the prior did not yield consistently growing gains. Each history curve uses one deterministic sequence per destination. It measures no retention on old tasks.

## Decision and scope

Omit this program family. Both studies used 16 paired seeds, eight distinct donor panels and the same nine familiar homes. The judge generated candidate paths externally, then used only support losses to select a forward index. The archive records paths and prices as digests and totals. It does not provide a separately timestamped selection before query scoring. The checks include synthetic suffix tests and an independent recipient replay. No new C learner, matched-compute development wall, retention test or sealed exam was authorized. All comparisons remain exploratory.

[Detailed tables](results/RESULTS.md) · [Costs and replay](REPRODUCE.md) · [Receipt](results/summary.json) · [Archive](results/paths.npz) · [Research ledger](../CONTINUE_RESEARCH.md)
