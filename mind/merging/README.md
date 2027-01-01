# Can different histories share a predictive state?

**The 16-seed home screen found zero additional charged savings.** Even after seeing the answers, the best of 256 shared rules failed to improve on the reference in any of 144 visits. A separate calculation allowed every context to choose any available partner with hindsight. Its upper bound was **1.46788%**, below the 2% gate. No new native learner or independent exam qualified.

## What changed

The [previous experiment](../causes/README.md) showed how selecting predictions after seeing each answer can create spurious gains. We tested a different intervention. If two histories lead to similar continuations, the recipient may be able to learn from observations of either one.

Each private context describes a position and two recent changes. At fixed boundaries the recipient proposes pairs using counts of previously observed three-bit continuations. A later slice of the past, separated by a gap to avoid overlap, measures whether combining their counts helped. An eight-bit rule learned on the other homes decides which proposals to accept. Both members can then learn from the other's observations for the next block. Each future forecast uses only disclosed bits. Context identities and counts stay private.

The Python judge evaluated each rule's actual normalized forecasts over 32 possible widths and checked the existing sandboxed C controls. Nine familiar streams each received all 16 paired visits. The historical fits repeat after eight panels. Support and query each used 200 fresh bytes. No historical query, reserved continuation, newcomer or sealed data entered a fit.

## The apparent learning curve

In chronological order the equally weighted mean of the 25, 100 and 200-byte rates fell on all three transitions. Gains were **0.002507, 0.002829 and 0.000613 bits per byte**. The last gain shrank by 78% and reversed sign on some single-home omissions. Over the last 100 bytes the fourth round cost 0.003057 more than the third and worsened after every single-home omission. Reusing the same queries across rounds makes these descriptive comparisons.

![Mean prefix loss fell in each round. The final window regressed and both controls remained better.](results/curve.png)

When the order of acquisition changed, the pattern usually disappeared. We [exhaustively refitted all 2,520 schedules](results/ORDER.md) of four successive pairs of historical segments. Only 121 gave three strictly positive prefix-mean gains. Only 12 gave three positive, nonshrinking gains. None met the latter condition on the 200-byte endpoint or the final 100 bytes. The final fit used identical data in every order. On average it cost 0.000760 bits per byte more across prefixes than keeping just the newest pair. This intervention measures the use of accumulated evidence. It cannot establish forgetting or retention after native retraining.

## Which parts worked?

The [paired comparisons](results/RESULTS.md) below use one historical fragment from each other home for a given seed. This differs from the growing-history intervention above. Positive savings favor the transferred rule on the final 100 query bytes.

| Alternative | Bits saved per byte | Descriptive 95% interval over eight panels |
| --- | ---: | ---: |
| Randomly repartition the same endpoints | +0.304911 | [+0.20148, +0.40834] |
| Keep the counts separate | −0.004107 | [−0.01285, +0.00464] |
| Accept when private validation improves | −0.006546 | [−0.01529, +0.00220] |
| Fit on equal-volume historical local data | −0.013303 | [−0.02205, −0.00456] |

Pairing similar contexts avoided substantial harm from random grouping. That advantage was insufficient against stronger controls. Support chose the transferred addition zero times. All panels use the same destinations, so these intervals do not describe variation across new task families.

## How much could better pairing buy?

1. **Better acceptance alone.** With the proposed pairs fixed, a separate perfect decision per pair and block achieved 0.013762% at the best width. The [upper bound](results/VETO.md) including Bayesian width averaging and a rounding margin was 0.019359%. A causal control that learned from the first half of each block saved 0.022824 bits per byte over separate counts in second halves. Its advantage over private validation changed sign on destination omission.
2. **Better partners too.** We removed the proposal restrictions. Even unobserved contexts could be selected for any disjoint pair. Across 1,728 assignments we constructed feasible hindsight pairings saving 1.437658% and checked integer upper bounds limiting savings to 1.467877%. Dropping any one home kept the [upper bound](results/MATCHING.md) below 1.602%. This calculation fixes the context representation, count estimator, decision clock and class of width averages. It leaves open models that learn a different representation or update.

All four analyses are exploratory. The [primary registration](SCREEN.md) and [acceptance test](VETO.md) preceded the primary outcomes. The [order](ORDER.md) and [matching](MATCHING.md) questions followed inspection of earlier results. Only the primary screen could open the implementation gate. The [reproduction guide](REPRODUCE.md) covers all four receipts, 524.70 CPU seconds, restart checks and public limitations. The [research ledger](../CONTINUE_RESEARCH.md) records the next hypothesis.
