# Would a different order of experience change the learning curve?

The prefix mean **missed the registered robustness criterion**. The original order missed the requirement for three sustained gains. The final fit missed the late control requirement. The paired foreign fit missed the same requirement. Each of 2,520 orders adds a pair of historical segments from every donor per round. The order within a pair is immaterial. All four-round fits receive exactly the same evidence. No order can change eligibility or replace the original chronology.

## How many orders improve?

Positive requires three strict gains. Sustained also requires each gain to be at least as large as the preceding one. Endpoint counts a lower loss in round four than in round one. At least original compares that endpoint saving with the observed one, including ties. Brackets give the minimum and maximum count after dropping any one destination from scoring.

| Objective | Positive | Sustained | Endpoint | At least original |
| --- | ---: | ---: | ---: | ---: |
| Prefix mean | 709 [638, 792] | 38 [18, 50] | 2,160 [1,890, 2,160] | 2,160 [990, 2,340] |
| 200 bytes | 898 [723, 1,063] | 53 [21, 81] | 2,160 [2,070, 2,340] | 1,980 [630, 2,160] |
| Last 100 | 644 [575, 712] | 36 [19, 35] | 1,800 [1,710, 1,980] | 1,170 [720, 1,530] |

These are finite sensitivities. The observations overlap across schedules and real time segments may differ systematically. Counts describe the archived segments and fixed queries. They give no independent replication or significance level.

## Raw loss in bits per byte

Prefix mean gives the 25, 100 and 200-byte rates equal weight. Each historical fit pools hits and exposure across the eligible segments and adds two hits and two expected hits per cell for every eight segments. The other two rates isolate the complete query and its final half. Positive gains indicate lower cost. Each bracket here omits one destination.

| Objective | Order | R1 | R2 | R3 | R4 | R1 → R2 | R2 → R3 | R3 → R4 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | Original | 5.266303 | 5.270008 | 5.267346 | 5.266189 | -0.003705 [-0.005343, -0.001085] | +0.002661 [+0.000932, +0.003854] | +0.001157 [-0.000153, +0.002281] |
| Prefix mean | Average | 5.271092 | 5.267818 | 5.266722 | 5.266189 | +0.003274 [+0.002723, +0.003647] | +0.001095 [+0.000911, +0.001221] | +0.000533 [+0.000437, +0.000597] |
| 200 bytes | Original | 4.748854 | 4.747478 | 4.745599 | 4.744669 | +0.001376 [-0.001188, +0.003828] | +0.001879 [-0.000464, +0.003139] | +0.000930 [+0.000072, +0.001638] |
| 200 bytes | Average | 4.751908 | 4.747086 | 4.745465 | 4.744669 | +0.004822 [+0.004049, +0.005349] | +0.001622 [+0.001370, +0.001800] | +0.000796 [+0.000673, +0.000887] |
| Last 100 | Original | 4.463800 | 4.456837 | 4.455995 | 4.453788 | +0.006963 [+0.003747, +0.009809] | +0.000842 [-0.002628, +0.003031] | +0.002206 [+0.000755, +0.003174] |
| Last 100 | Average | 4.462857 | 4.456836 | 4.454806 | 4.453788 | +0.006020 [+0.005006, +0.006820] | +0.002030 [+0.001705, +0.002300] | +0.001018 [+0.000862, +0.001144] |

## Does retaining earlier evidence help?

The two controls retain only the newest two historical segments per donor or keep the first pair throughout. They encounter the same segments and discard data. This is a diagnostic about retained evidence. It cannot establish retention of old capabilities. The number after each mean saving counts strict wins by accumulation out of 2,520 schedules.

| Objective | Against | R1 | R2 | R3 | R4 |
| --- | --- | ---: | ---: | ---: | ---: |
| Prefix mean | Last pair | +0.000000 (0) | +0.003274 (1,926) | +0.004370 (2,076) | +0.004903 (2,160) |
| Prefix mean | First pair | +0.000000 (0) | +0.003274 (1,926) | +0.004370 (2,076) | +0.004903 (2,160) |
| 200 bytes | Last pair | +0.000000 (0) | +0.004822 (2,142) | +0.006443 (2,202) | +0.007239 (2,160) |
| 200 bytes | First pair | +0.000000 (0) | +0.004822 (2,142) | +0.006443 (2,202) | +0.007239 (2,160) |
| Last 100 | Last pair | +0.000000 (0) | +0.006020 (1,800) | +0.008051 (1,848) | +0.009068 (1,800) |
| Last 100 | First pair | +0.000000 (0) | +0.006020 (1,800) | +0.008051 (1,848) | +0.009068 (1,800) |

Each pair appears equally often at each position, explaining why the two control means agree even when their individual schedules differ. The final fit is order-invariant. Below are its mean savings against private online fitting, local history, no correction and removing both movement features. The last intervention pools the final fit’s counts over movement before smoothing. Local uses one eighth of the final fit’s historical volume.

| Objective | Online | Local | Neutral | No movement |
| --- | ---: | ---: | ---: | ---: |
| Prefix mean | -0.009244 | -0.045456 | +0.082826 | +0.003475 |
| 200 bytes | -0.037150 | -0.055371 | +0.097119 | +0.023124 |
| Last 100 | -0.070391 | -0.056792 | +0.113570 | +0.056092 |

### Last 100 bytes by omitted destination

R4 must improve on all four controls with all destinations present and on every row below. The paired test instead uses the [16 single-panel fits](RESULTS.md#standalone-adaptation-over-disjoint-windows) and their own movement removals, requiring positive mean savings overall and after each omission.

| Omitted | R4 vs online | R4 vs local | R4 vs neutral | R4 vs no movement |
| --- | ---: | ---: | ---: | ---: |
| Speech | -0.068349 | -0.063136 | +0.136455 | +0.062315 |
| ECG | -0.080383 | -0.065661 | +0.130480 | +0.065523 |
| EEG | -0.078566 | -0.028228 | +0.098784 | +0.045979 |
| Weather | -0.078584 | -0.060421 | +0.125132 | +0.063007 |
| Microscopy | -0.061371 | -0.062006 | +0.112075 | +0.021176 |
| Astronomy | -0.072518 | -0.057431 | +0.127236 | +0.068630 |
| Seismogram | -0.067689 | -0.039636 | +0.138865 | +0.071393 |
| Satellite | -0.065032 | -0.075109 | +0.049516 | +0.032130 |
| Multilingual | -0.061026 | -0.059504 | +0.103586 | +0.074679 |

### Without weather as a destination

Omit the recipient on the reserved period and retain original training histories. Gains average over all orders. The final fit is identical across orders.

| Objective | Sustained | R1 → R2 | R2 → R3 | R3 → R4 | R4 vs online | R4 vs local | R4 vs neutral | R4 vs no movement |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | 47 | +0.003514 | +0.001176 | +0.000571 | -0.010932 | -0.049644 | +0.090770 | +0.003791 |
| 200 bytes | 39 | +0.005087 | +0.001709 | +0.000837 | -0.042591 | -0.058480 | +0.105608 | +0.025932 |
| Last 100 | 24 | +0.006263 | +0.002106 | +0.001053 | -0.078584 | -0.060421 | +0.125132 | +0.063007 |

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

The primary receipt includes 1,143 destination fits for 127 even subsets. Every fit uses the same effective volume of eight historical segments. The 2,520 schedules and controls use lookup without additional forecast generation. Every comparison uses a common exact grid for the archived binary64 prefix costs. The 25, 100 and 200-byte prices have weights 8, 2 and 1 before division by 600. This calculation used 7.97 CPU seconds and 8.03 elapsed seconds including the public primary audit. No new native steps or observations. Recomputing all schedules requires only the public archive.

[Receipt](order.json) · [Code](../order.py) · [Tests](../../tests/test_spectrum_order.py)
