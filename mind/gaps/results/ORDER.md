# Would a different order of experience change the learning curve?

The prefix mean **missed the registered robustness criterion**. The original order missed the requirement for three sustained gains. The final fit missed the late control requirement. The paired foreign fit missed the same requirement. Each of 2,520 orders adds a pair of historical segments from every donor per round. The order within a pair is immaterial. All four-round fits receive exactly the same evidence. No order can change eligibility or replace the original chronology.

## How many orders improve?

Positive requires three strict gains. Sustained also requires each gain to be at least as large as the preceding one. Endpoint counts a lower loss in round four than in round one. At least original compares that endpoint saving with the observed one, including ties. Brackets give the minimum and maximum count after dropping any one destination from scoring.

| Objective | Positive | Sustained | Endpoint | At least original |
| --- | ---: | ---: | ---: | ---: |
| Prefix mean | 1,785 [1,384, 1,797] | 17 [12, 29] | 2,520 [2,430, 2,520] | 2,520 [2,250, 2,520] |
| 200 bytes | 1,741 [1,380, 1,794] | 9 [8, 34] | 2,520 [2,520, 2,520] | 2,340 [2,250, 2,520] |
| Last 100 | 1,504 [1,124, 1,590] | 18 [14, 30] | 2,520 [2,340, 2,520] | 2,430 [2,160, 2,520] |

These are finite sensitivities. The observations overlap across schedules and real time segments may differ systematically. Counts describe the archived segments and fixed queries. They give no independent replication or significance level.

## Raw loss in bits per byte

Prefix mean gives the 25, 100 and 200-byte rates equal weight. Each historical fit pools hits and exposures across the eligible segments. Each eight segments add eight trials at the parent hazard per cell. The other two rates isolate the complete query and its final half. Positive gains indicate lower cost. Each bracket here omits one destination.

| Objective | Order | R1 | R2 | R3 | R4 | R1 → R2 | R2 → R3 | R3 → R4 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | Original | 5.286134 | 5.286156 | 5.283188 | 5.282477 | -0.000022 [-0.004299, +0.005917] | +0.002969 [+0.001307, +0.004315] | +0.000711 [-0.002087, +0.002143] |
| Prefix mean | Average | 5.302671 | 5.288781 | 5.284509 | 5.282477 | +0.013890 [+0.012003, +0.015450] | +0.004271 [+0.003661, +0.004756] | +0.002033 [+0.001748, +0.002263] |
| 200 bytes | Original | 4.957373 | 4.954479 | 4.953117 | 4.948818 | +0.002894 [+0.000614, +0.004066] | +0.001362 [-0.000539, +0.003154] | +0.004299 [+0.000985, +0.006257] |
| 200 bytes | Average | 4.976119 | 4.957189 | 4.951515 | 4.948818 | +0.018930 [+0.016375, +0.021318] | +0.005674 [+0.004867, +0.006385] | +0.002697 [+0.002320, +0.003005] |
| Last 100 | Original | 4.826535 | 4.826560 | 4.825016 | 4.820930 | -0.000024 [-0.005624, +0.005225] | +0.001544 [-0.001982, +0.004685] | +0.004086 [+0.001090, +0.006259] |
| Last 100 | Average | 4.853754 | 4.830960 | 4.824180 | 4.820930 | +0.022795 [+0.020049, +0.025678] | +0.006779 [+0.006033, +0.007628] | +0.003251 [+0.002911, +0.003608] |

## Does retaining earlier evidence help?

The two controls retain only the newest two historical segments per donor or keep the first pair throughout. They encounter the same segments and discard data. This is a diagnostic about retained evidence. It cannot establish retention of old capabilities. The number after each mean saving counts strict wins by accumulation out of 2,520 schedules.

| Objective | Against | R1 | R2 | R3 | R4 |
| --- | --- | ---: | ---: | ---: | ---: |
| Prefix mean | Last pair | +0.000000 (0) | +0.013890 (2,478) | +0.018161 (2,520) | +0.020194 (2,520) |
| Prefix mean | First pair | +0.000000 (0) | +0.013890 (2,478) | +0.018161 (2,520) | +0.020194 (2,520) |
| 200 bytes | Last pair | +0.000000 (0) | +0.018930 (2,484) | +0.024603 (2,520) | +0.027301 (2,520) |
| 200 bytes | First pair | +0.000000 (0) | +0.018930 (2,484) | +0.024603 (2,520) | +0.027301 (2,520) |
| Last 100 | Last pair | +0.000000 (0) | +0.022795 (2,376) | +0.029574 (2,478) | +0.032824 (2,520) |
| Last 100 | First pair | +0.000000 (0) | +0.022795 (2,376) | +0.029574 (2,478) | +0.032824 (2,520) |

Each pair appears equally often at each position, explaining why the two control means agree even when their individual schedules differ. The final fit is order-invariant. Below are its mean savings against private online fitting, local history, no correction and removing relative age. The last intervention pools the final fit’s counts over the ratio of age to typical gap before smoothing. Local uses one eighth of the final fit’s historical volume.

| Objective | Online | Local | Neutral | No relative |
| --- | ---: | ---: | ---: | ---: |
| Prefix mean | +0.016432 | -0.004096 | +0.017620 | +0.040307 |
| 200 bytes | +0.002845 | -0.036919 | -0.012646 | +0.027746 |
| Last 100 | -0.009889 | -0.050073 | -0.026998 | +0.016673 |

### Last 100 bytes by omitted destination

R4 must improve on all four controls with all destinations present and on every row below. The paired test instead uses the [16 single-panel fits](RESULTS.md#standalone-adaptation-over-disjoint-windows) and their own relative-age removals, requiring positive mean savings overall and after each omission.

| Omitted | R4 vs online | R4 vs local | R4 vs neutral | R4 vs no relative |
| --- | ---: | ---: | ---: | ---: |
| Speech | -0.005388 | -0.053339 | -0.031615 | +0.018877 |
| ECG | -0.013250 | -0.053541 | -0.026811 | +0.019398 |
| EEG | -0.014072 | -0.061635 | -0.030802 | +0.019521 |
| Weather | -0.009163 | -0.050103 | -0.031310 | +0.014932 |
| Microscopy | -0.022919 | -0.064882 | -0.044949 | -0.001742 |
| Astronomy | -0.003117 | -0.028552 | -0.000107 | +0.029078 |
| Seismogram | -0.002103 | -0.036494 | -0.038384 | +0.007211 |
| Satellite | +0.000563 | -0.049578 | -0.013293 | +0.025454 |
| Multilingual | -0.019557 | -0.052538 | -0.025711 | +0.017330 |

The paired figures below average over 16 seeds. The row labelled None includes all nine destinations.

| Omitted | Paired vs online | Paired vs local | Paired vs neutral | Paired vs no relative |
| --- | ---: | ---: | ---: | ---: |
| None | -0.089916 | -0.130099 | -0.107024 | -0.019021 |
| Speech | -0.095537 | -0.143488 | -0.121763 | -0.021172 |
| ECG | -0.094386 | -0.134677 | -0.107947 | -0.019519 |
| EEG | -0.102439 | -0.150002 | -0.119170 | -0.019639 |
| Weather | -0.093349 | -0.134288 | -0.115495 | -0.027757 |
| Microscopy | -0.093420 | -0.135383 | -0.115450 | -0.037988 |
| Astronomy | -0.077158 | -0.102593 | -0.074149 | -0.000902 |
| Seismogram | -0.085350 | -0.119741 | -0.121631 | -0.026972 |
| Satellite | -0.076220 | -0.126361 | -0.090076 | -0.005899 |
| Multilingual | -0.091381 | -0.124362 | -0.097534 | -0.011343 |

### Without weather as a destination

Omit the recipient on the reserved period and retain original training histories. Gains average over all orders. The final fit is identical across orders.

| Objective | Sustained | R1 → R2 | R2 → R3 | R3 → R4 | R4 vs online | R4 vs local | R4 vs neutral | R4 vs no relative |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | 20 | +0.014694 | +0.004484 | +0.002137 | +0.012353 | -0.002882 | +0.011936 | +0.036690 |
| 200 bytes | 23 | +0.019529 | +0.005694 | +0.002690 | +0.002925 | -0.036220 | -0.016969 | +0.026944 |
| Last 100 | 21 | +0.023544 | +0.006782 | +0.003228 | -0.009163 | -0.050103 | -0.031310 | +0.014932 |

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

The primary receipt includes 1,143 destination fits for 127 even subsets. Every fit uses the same effective volume of eight historical segments. The 2,520 schedules and controls use lookup without additional forecast generation. Every comparison uses a common exact grid for the archived binary64 prefix costs. The 25, 100 and 200-byte prices have weights 8, 2 and 1 before division by 600. This calculation used 7.06 CPU seconds and 7.06 elapsed seconds including the public primary audit. No new native steps or observations. Recomputing all schedules requires only the public archive.

[Receipt](order.json) · [Code](../order.py) · [Tests](../../tests/test_gaps_order.py)
