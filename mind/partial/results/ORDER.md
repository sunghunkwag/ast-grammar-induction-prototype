# Would a different order of experience change the learning curve?

The mean prefix loss **missed the registered robustness criterion**. The original order missed the requirement for three sustained gains. The final fit missed the late control requirement. The paired foreign fit missed the same requirement. Each of 2,520 orders adds a pair of historical segments from every donor per round. The order within a pair is immaterial. All four-round fits receive exactly the same evidence. No order can change eligibility or replace the original chronology.

## How many orders improve?

Positive requires three strict gains. Sustained also requires each gain to be at least as large as the preceding one. Endpoint counts a lower loss in round four than in round one. At least original compares that endpoint saving with the observed one, including ties. Brackets give the minimum and maximum count after dropping any one destination from scoring.

| Objective | Positive | Sustained | Endpoint | At least original |
| --- | ---: | ---: | ---: | ---: |
| Prefix mean | 863 [566, 943] | 24 [15, 53] | 2,160 [1,890, 2,520] | 1,080 [270, 1,710] |
| 200 bytes | 1,028 [755, 1,142] | 93 [50, 140] | 2,430 [1,890, 2,520] | 2,070 [1,080, 2,340] |
| Last 100 | 1,057 [697, 1,298] | 167 [63, 208] | 2,520 [1,980, 2,520] | 2,070 [1,530, 2,520] |

These are finite sensitivities. The observations overlap across schedules and real time segments may differ systematically. Counts describe the archived segments and fixed queries. They give no independent replication or significance level.

## Raw loss in bits per byte

Prefix mean gives the 25, 100 and 200-byte rates equal weight. Each historical fit pools the prices of 17 possible weights over the eligible segments. The penalty for moving away from an even blend grows in proportion to the number of segments. The other two rates isolate the complete query and its final half. Positive gains indicate lower cost. Each bracket here omits one destination.

| Objective | Order | R1 | R2 | R3 | R4 | R1 → R2 | R2 → R3 | R3 → R4 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | Original | 5.651747 | 5.644193 | 5.644548 | 5.646122 | +0.007554 [+0.004259, +0.010414] | -0.000355 [-0.002132, +0.002038] | -0.001574 [-0.002451, +0.000353] |
| Prefix mean | Average | 5.650654 | 5.647729 | 5.646554 | 5.646122 | +0.002926 [+0.001481, +0.003276] | +0.001175 [+0.000692, +0.001375] | +0.000431 [-0.000079, +0.000876] |
| 200 bytes | Original | 5.233866 | 5.229674 | 5.229569 | 5.229960 | +0.004192 [+0.002023, +0.007378] | +0.000105 [-0.001440, +0.002582] | -0.000391 [-0.002304, +0.002300] |
| 200 bytes | Average | 5.236547 | 5.233119 | 5.231635 | 5.229960 | +0.003428 [+0.001603, +0.003908] | +0.001484 [+0.000863, +0.001757] | +0.001674 [+0.000872, +0.002272] |
| Last 100 | Original | 4.964670 | 4.961765 | 4.961086 | 4.959922 | +0.002905 [+0.000180, +0.007363] | +0.000679 [-0.001454, +0.003557] | +0.001164 [-0.000774, +0.002299] |
| Last 100 | Average | 4.967847 | 4.965171 | 4.963604 | 4.959922 | +0.002676 [+0.001459, +0.003171] | +0.001567 [+0.001038, +0.001899] | +0.003683 [+0.002876, +0.004465] |

## Does retaining earlier evidence help?

The two controls retain only the newest two historical segments per donor or keep the first pair throughout. They encounter the same segments and discard data. This is a diagnostic about retained evidence. It cannot establish retention of old capabilities. The number after each mean saving counts strict wins by accumulation out of 2,520 schedules.

| Objective | Against | R1 | R2 | R3 | R4 |
| --- | --- | ---: | ---: | ---: | ---: |
| Prefix mean | Last pair | +0.000000 (0) | +0.002926 (2,094) | +0.004101 (2,244) | +0.004532 (2,160) |
| Prefix mean | First pair | +0.000000 (0) | +0.002926 (2,094) | +0.004101 (2,244) | +0.004532 (2,160) |
| 200 bytes | Last pair | +0.000000 (0) | +0.003428 (2,088) | +0.004912 (2,352) | +0.006587 (2,430) |
| 200 bytes | First pair | +0.000000 (0) | +0.003428 (2,088) | +0.004912 (2,352) | +0.006587 (2,430) |
| Last 100 | Last pair | +0.000000 (0) | +0.002676 (1,884) | +0.004243 (2,226) | +0.007925 (2,520) |
| Last 100 | First pair | +0.000000 (0) | +0.002676 (1,884) | +0.004243 (2,226) | +0.007925 (2,520) |

Every pair appears equally often at each position, explaining why the two control means agree even when their individual schedules differ. The final fit is order-invariant. Below are its mean savings against private online fitting, local history, an even blend and a rule that cannot distinguish how much the two private forecasts disagree. That intervention pools the historical action prices across all three disagreement bins before fitting. Local uses one eighth of the final fit’s historical volume.

| Objective | Online | Local | Half | No disagreement |
| --- | ---: | ---: | ---: | ---: |
| Prefix mean | -0.040107 | -0.006392 | +0.076828 | +0.021127 |
| 200 bytes | -0.072143 | +0.002117 | +0.110653 | +0.028944 |
| Last 100 | -0.094611 | +0.025131 | +0.128845 | +0.026338 |

### Last 100 bytes by omitted destination

R4 must improve on all four controls with all destinations present and on every row below. The paired test uses the [16 paired visits per home](RESULTS.md#standalone-adaptation-over-disjoint-windows) and their own fits without disagreement, requiring positive mean savings overall and after each omission.

| Omitted | R4 vs online | R4 vs local | R4 vs half | R4 vs no disagreement |
| --- | ---: | ---: | ---: | ---: |
| Speech | -0.087390 | -0.014804 | +0.120689 | +0.023557 |
| ECG | -0.112154 | +0.016793 | +0.142093 | +0.024525 |
| EEG | -0.078754 | -0.001560 | +0.115796 | +0.029425 |
| Weather | -0.105120 | +0.022202 | +0.069853 | +0.009977 |
| Microscopy | -0.068077 | +0.067560 | +0.142381 | +0.024597 |
| Astronomy | -0.095225 | +0.033934 | +0.139375 | +0.030936 |
| Seismogram | -0.106682 | +0.028461 | +0.144954 | +0.029648 |
| Satellite | -0.088517 | +0.044602 | +0.136390 | +0.034443 |
| Multilingual | -0.109577 | +0.028990 | +0.148078 | +0.029932 |

The paired figures below average over 16 seeds. The row labelled None includes all nine destinations.

| Omitted | Paired vs online | Paired vs local | Paired vs half | Paired vs no disagreement |
| --- | ---: | ---: | ---: | ---: |
| None | -0.109147 | +0.010595 | +0.114309 | +0.026525 |
| Speech | -0.099336 | -0.026750 | +0.108743 | +0.022838 |
| ECG | -0.126377 | +0.002569 | +0.127869 | +0.022208 |
| EEG | -0.090788 | -0.013593 | +0.103762 | +0.030439 |
| Weather | -0.120641 | +0.006682 | +0.054333 | +0.009037 |
| Microscopy | -0.083454 | +0.052183 | +0.127003 | +0.026056 |
| Astronomy | -0.111024 | +0.018135 | +0.123576 | +0.032037 |
| Seismogram | -0.123017 | +0.012126 | +0.128619 | +0.029872 |
| Satellite | -0.102375 | +0.030745 | +0.122533 | +0.035526 |
| Multilingual | -0.125308 | +0.013258 | +0.132347 | +0.030714 |

### Without weather as a destination

Omit the recipient on the reserved period and retain original training histories. Gains average over all orders. The final fit is identical across orders.

| Objective | Sustained | R1 → R2 | R2 → R3 | R3 → R4 | R4 vs online | R4 vs local | R4 vs half | R4 vs no disagreement |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | 28 | +0.003113 | +0.001228 | -0.000079 | -0.048538 | -0.005110 | +0.031257 | +0.005827 |
| 200 bytes | 86 | +0.003789 | +0.001533 | +0.001365 | -0.082897 | +0.000528 | +0.055835 | +0.011541 |
| Last 100 | 122 | +0.003033 | +0.001639 | +0.003587 | -0.105120 | +0.022202 | +0.069853 | +0.009977 |

## Repeated behavior

A joint rule is the ordered vector of nine fitted table digests. A joint path is the corresponding vector of full forecast digests. Per-home counts sum distinct entries within each home.

| Round | Subsets | Tables | Joint rules | Joint paths | Per-home tables | Per-home paths |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 28 | 252 | 28 | 28 | 252 | 252 |
| 2 | 70 | 630 | 70 | 70 | 630 | 630 |
| 3 | 28 | 252 | 28 | 28 | 252 | 252 |
| 4 | 1 | 9 | 1 | 1 | 9 | 9 |

## Computation and interpretation

The [screen](../SCREEN.md) adopts the [original schedules](../../merging/ORDER.md). The robustness check requires more than half the schedules to have sustained gains, positive average gains at all three transitions and a positive mean round-four advantage over the newest pair, including every single-home omission. The original gate remains fixed.

The primary receipt includes 1,143 destination fits for 127 even subsets. Every subset contributes the same number of segments from each of the eight donors. The 2,520 schedules and controls use lookup without additional forecast generation. Every comparison uses a common exact grid for the archived binary64 prefix costs. The 25, 100 and 200-byte prices have weights 8, 2 and 1 before division by 600. This calculation used 10.38 CPU seconds and 10.38 elapsed seconds including the public primary audit. No new native steps or observations. Recomputing all schedules requires only the public archive.

[Receipt](order.json) · [Code](../order.py) · [Tests](../../tests/test_partial_order.py)
