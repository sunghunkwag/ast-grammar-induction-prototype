# A better start with no sustained acceleration

**All three methods failed the transfer wall.** Pool, agree and residual produced the three required gains in 0, 1 and 0 of the same 16 seeds. The minimum was 12. Retire these implementations as breakthrough candidates. Keep them as measured references. No exam or replication kind was opened.

![Learning curves and paired intervals for the pooled policy](results/learning.png)

## A transfer benefit on the six development streams

At generation 4, after 200 fresh bytes, the pooled method averaged **6.55779 bits per byte**. The previous causal trust predictor needed 6.93175. The difference was 0.37396 [0.30144, 0.44649] bits per byte, a 5.39% reduction in raw prediction cost. All 16 seed means improved. The six stream means all improved, ranging from 0.10996 on sonar to 0.79886 on aviation. These are descriptive results on six public streams. The 95% intervals measure variation across seeds conditional on those streams.

| Control | What the comparison tests | Savings in bits per byte [95% interval] | Seed wins |
| --- | --- | ---: | ---: |
| Recent donor | Pooling beyond the last donor | 0.16501 [0.13208, 0.19793] | 16/16 |
| Shuffled prior | Preserving learned lag identities | 0.30177 [0.26798, 0.33556] | 16/16 |
| Private lag learning | Adding the pooled prior to otherwise transferred learning | 0.22498 [0.19478, 0.25518] | 16/16 |
| Prior joint trust | Changing the representation generator | 0.37396 [0.30144, 0.44649] | 16/16 |
| Local replay blend | Spending donor work locally with two replay schedules | 0.30233 [0.25743, 0.34724] | 16/16 |
| Local generator with replay | Spending donor work locally with generated addresses | 0.13803 [0.09482, 0.18125] | 15/16 |

All three methods beat all ten required controls at the final endpoint under the adjusted intervals. The raw reduction against the strongest listed replay control was 2.06%. The 25-byte pool score was 7.16663 versus 7.39517 for prior trust. Earlier sample checkpoints match observations and have different cumulative replay work. The cost of sending a new 2,048-bit prior exceeds the 74.79 raw bits saved per 200-byte target against prior trust. Even with padded equal program budgets, the saving over that control was 1.08% of the matched charge. At standalone rates including historical visits apportioned across six recipients, pool cost 199.23 bits per byte versus 127.93 for prior trust. The memory price is incomplete. These are experimental tariffs.

## Why the wall remains

Pool already scored 6.56115 at 200 bytes in generation 1. Its average learning cost across all three prefixes improved by only 0.00912 [−0.00710, 0.02535] bits per byte through generation 4. The first transition deteriorated. Better starting representations and sustained improvements in how quickly those representations are learned are separate hypotheses.

In the [additional replay](DIAGNOSTIC.md), 96.86% of the mean raw advantage came from the starting addresses. Later rewrites added 0.01174 [0.00272, 0.02075] bits per byte. Only 1,009 of 3,360 evaluable generated challengers entered the pool coalitions. The study distinguishes changed proposals from actual promotions. The [diversity check](results/RESULTS.md#how-the-generated-addresses-changed) found that the first-draw distribution moved by only 0.0265 in total variation between generations 3 and 4. Nevertheless 5.19 of seven nonconstant tap sets changed per seed. This observation motivates a new consolidation test. It does not establish that program turnover caused the plateau.

The original shared donor's repeated-prefix cost fell from 5.99326 to 5.92994 bits per byte. These probes use previously seen data and test only the common training trajectory. The three generators run at recipient birth. Long-term retention by the new generators remains unresolved.

## Execution and evidence

Four workers completed the main comparison in 410.823 seconds, using 1,455,292,416 measured neuron steps including donor learning, target evaluation, replay and retention. Each last-generation endpoint had 2,410,496 allocated steps. The [work summary](results/verification.json) accounts for 2,237,030,144 steps and about 1,629 CPU seconds including the separate screen, calibration, counterfactuals, checkpoint reconstruction and speed measurement. The single-core pool kernel reached 12.93 million neuron steps per CPU second in a separate speech timing fixture. This rate excludes the external per-bit judge.

[Screen](README.md) · [Registered design](PLAN.md) · [Full comparison](results/RESULTS.md) · [Individual observations](results/targets.csv) · [Reproduction](REPRODUCE.md) · [Remote restore](results/restore.json)
