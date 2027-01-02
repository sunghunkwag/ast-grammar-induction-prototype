# Would a different order of experience change the learning curve?

The mean prefix loss **missed the registered robustness criterion**. The original order met the requirement for three sustained gains. The final fit missed the late control requirement. The paired foreign fit missed the same requirement. Each of 2,520 orders adds a pair of historical segments from every donor per round. The order within a pair is immaterial. All four-round fits receive exactly the same evidence. No order can change eligibility or replace the original chronology.

## How many orders improve?

Positive requires three strict gains. Sustained also requires each gain to be at least as large as the preceding one. Endpoint counts a lower loss in round four than in round one. At least original compares that endpoint saving with the observed one, including ties. Brackets give the minimum and maximum count after dropping any one destination from scoring.

| Objective | Positive | Sustained | Endpoint | At least original |
| --- | ---: | ---: | ---: | ---: |
| Prefix mean | 328 [250, 346] | 20 [11, 26] | 1,350 [1,260, 1,440] | 990 [450, 1,080] |
| 200 bytes | 339 [323, 451] | 16 [11, 28] | 1,530 [1,440, 1,890] | 1,080 [810, 2,160] |
| Last 100 | 388 [324, 395] | 25 [11, 20] | 1,350 [1,260, 1,350] | 1,260 [1,080, 1,620] |

These are finite sensitivities. The observations overlap across schedules and real time segments may differ systematically. Counts describe the archived segments and fixed queries. They give no independent replication or significance level.

## Raw loss in bits per byte

Prefix mean gives the 25, 100 and 200-byte rates equal weight. Each historical fit averages independently trained policies over the selected segments, rounding each coefficient once after summing all the quantized weights. The other two rates isolate the complete query and its final half. Positive gains indicate lower cost. Each bracket here omits one destination.

| Objective | Order | R1 | R2 | R3 | R4 | R1 → R2 | R2 → R3 | R3 → R4 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | Original | 5.863174 | 5.862109 | 5.861013 | 5.859647 | +0.001064 [-0.000556, +0.004313] | +0.001096 [+0.000349, +0.001860] | +0.001366 [+0.000839, +0.002141] |
| Prefix mean | Average | 5.860956 | 5.860090 | 5.859800 | 5.859647 | +0.000866 [+0.000767, +0.000921] | +0.000290 [+0.000258, +0.000308] | +0.000153 [+0.000129, +0.000174] |
| 200 bytes | Original | 5.343842 | 5.341051 | 5.341724 | 5.341990 | +0.002791 [+0.000350, +0.005235] | -0.000672 [-0.001224, -0.000321] | -0.000267 [-0.000659, +0.000111] |
| 200 bytes | Average | 5.343536 | 5.342512 | 5.342174 | 5.341990 | +0.001024 [+0.000961, +0.001093] | +0.000338 [+0.000317, +0.000361] | +0.000183 [+0.000171, +0.000197] |
| Last 100 | Original | 4.929779 | 4.925246 | 4.927306 | 4.928892 | +0.004533 [+0.001720, +0.007141] | -0.002061 [-0.002680, -0.001743] | -0.001586 [-0.001970, -0.001242] |
| Last 100 | Average | 4.930670 | 4.929498 | 4.929116 | 4.928892 | +0.001172 [+0.001083, +0.001253] | +0.000382 [+0.000352, +0.000409] | +0.000224 [+0.000212, +0.000236] |

## Does retaining earlier evidence help?

The two controls retain only the newest two historical segments per donor or keep the first pair throughout. They encounter the same segments and discard data. This is a diagnostic about retained evidence. It cannot establish retention of old capabilities. The number after each mean saving counts strict wins by accumulation out of 2,520 schedules.

| Objective | Against | R1 | R2 | R3 | R4 |
| --- | --- | ---: | ---: | ---: | ---: |
| Prefix mean | Last pair | +0.000000 (0) | +0.000866 (1,344) | +0.001156 (1,350) | +0.001308 (1,350) |
| Prefix mean | First pair | +0.000000 (0) | +0.000866 (1,344) | +0.001156 (1,350) | +0.001308 (1,350) |
| 200 bytes | Last pair | +0.000000 (0) | +0.001024 (1,434) | +0.001363 (1,512) | +0.001546 (1,530) |
| 200 bytes | First pair | +0.000000 (0) | +0.001024 (1,434) | +0.001363 (1,512) | +0.001546 (1,530) |
| Last 100 | Last pair | +0.000000 (0) | +0.001172 (1,314) | +0.001554 (1,344) | +0.001777 (1,350) |
| Last 100 | First pair | +0.000000 (0) | +0.001172 (1,314) | +0.001554 (1,344) | +0.001777 (1,350) |

Every pair appears equally often at each position, explaining why the two control means agree even when their individual schedules differ. The final fit is order-invariant. The rows compare the final fit with the zero coefficients, local history, four or one step of private training at each replay boundary and a policy trained to minimize mean width loss. Local uses one eighth of the final fit’s historical volume.

| Objective | Fixed | Local | Replay | Online | Mean |
| --- | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | +0.048266 | -0.060023 | +0.075892 | +0.041007 | +0.101436 |
| 200 bytes | +0.016544 | -0.066731 | +0.067474 | +0.015709 | +0.053831 |
| Last 100 | -0.012402 | -0.046730 | +0.057510 | +0.006870 | +0.007072 |

### Last 100 bytes by omitted destination

R4 must improve on all five controls with all destinations present and on every row below. The paired test uses the [16 paired visits per home](RESULTS.md#standalone-adaptation-over-disjoint-windows) and their own Mean fits. It requires positive mean savings overall and after each omission.

| Omitted | R4 vs fixed | R4 vs local | R4 vs replay | R4 vs online | R4 vs mean |
| --- | ---: | ---: | ---: | ---: | ---: |
| Speech | -0.006809 | -0.041323 | +0.069697 | +0.003450 | +0.015584 |
| ECG | -0.012925 | -0.071101 | +0.023297 | +0.001064 | +0.008483 |
| EEG | -0.027699 | -0.063881 | +0.043607 | +0.002487 | -0.015821 |
| Weather | -0.012821 | -0.071147 | +0.036263 | +0.004148 | +0.006900 |
| Microscopy | -0.025310 | -0.052182 | +0.061818 | -0.003686 | -0.011302 |
| Astronomy | -0.005305 | -0.039236 | +0.077342 | +0.008746 | +0.016003 |
| Seismogram | +0.023616 | +0.018861 | +0.134118 | +0.064836 | +0.045191 |
| Satellite | -0.036091 | -0.047869 | +0.020039 | -0.025638 | -0.017796 |
| Multilingual | -0.008275 | -0.052695 | +0.051407 | +0.006423 | +0.016407 |

The paired figures below average over 16 seeds. The row labelled None includes all nine destinations.

| Omitted | Paired vs fixed | Paired vs local | Paired vs replay | Paired vs online | Paired vs mean |
| --- | ---: | ---: | ---: | ---: | ---: |
| None | -0.016560 | -0.050888 | +0.053352 | +0.002712 | +0.005067 |
| Speech | -0.010947 | -0.045461 | +0.065559 | -0.000687 | +0.013555 |
| ECG | -0.017370 | -0.075546 | +0.018853 | -0.003380 | +0.005999 |
| EEG | -0.032044 | -0.068227 | +0.039262 | -0.001859 | -0.017536 |
| Weather | -0.017165 | -0.075491 | +0.031919 | -0.000196 | +0.004579 |
| Microscopy | -0.029281 | -0.056153 | +0.057846 | -0.007658 | -0.013119 |
| Astronomy | -0.009470 | -0.043401 | +0.073178 | +0.004581 | +0.013985 |
| Seismogram | +0.019389 | +0.014634 | +0.129891 | +0.060609 | +0.042995 |
| Satellite | -0.039926 | -0.051705 | +0.016204 | -0.029474 | -0.019274 |
| Multilingual | -0.012222 | -0.056642 | +0.047460 | +0.002476 | +0.014419 |

### Without weather as a destination

Omit the recipient on the reserved period and retain original training histories. Gains average over all orders. The final fit is identical across orders.

| Objective | Sustained | R1 → R2 | R2 → R3 | R3 → R4 | R4 vs fixed | R4 vs local | R4 vs replay | R4 vs online | R4 vs mean |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | 26 | +0.000873 | +0.000292 | +0.000147 | +0.050334 | -0.066007 | +0.074995 | +0.044691 | +0.098743 |
| 200 bytes | 17 | +0.001068 | +0.000352 | +0.000185 | +0.012784 | -0.079355 | +0.053806 | +0.012797 | +0.046272 |
| Last 100 | 14 | +0.001224 | +0.000400 | +0.000230 | -0.012821 | -0.071147 | +0.036263 | +0.004148 | +0.006900 |

## Repeated behavior

A joint rule is the ordered vector of nine optimizer digests. A joint path is the corresponding vector of full forecast digests. Per-home counts sum distinct entries within each home.

| Round | Subsets | Policies | Joint rules | Joint paths | Per-home policies | Per-home paths |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 28 | 252 | 28 | 28 | 252 | 252 |
| 2 | 70 | 630 | 70 | 70 | 630 | 630 |
| 3 | 28 | 252 | 28 | 28 | 252 | 252 |
| 4 | 1 | 9 | 1 | 1 | 9 | 9 |

## Computation and interpretation

The [screen](../SCREEN.md) adopts the [original schedules](../../merging/ORDER.md). The robustness check requires more than half the schedules to have sustained gains, positive average gains at all three transitions and a positive mean round-four advantage over the newest pair, including every single-home omission. The original gate remains fixed.

The primary receipt includes 1,143 destination fits for 127 even subsets. Every subset contributes the same number of segments from each of the eight donors. The 2,520 schedules and controls use lookup without additional forecast generation. Every comparison uses a common exact grid for the archived binary64 prefix costs. The 25, 100 and 200-byte prices have weights 8, 2 and 1 before division by 600. This calculation used 15.85 CPU seconds and 15.96 elapsed seconds including the public primary audit. No new native steps or observations. Recomputing all schedules requires only the public archive.

[Receipt](order.json) · [Code](../order.py) · [Tests](../../tests/test_metastep_order.py)
