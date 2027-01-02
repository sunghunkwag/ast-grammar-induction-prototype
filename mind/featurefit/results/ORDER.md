# Would a different order of experience change the learning curve?

The mean prefix loss **missed the registered robustness criterion**. The original order missed the requirement for three sustained gains. The final fit missed the late control requirement. The paired foreign fit missed the same requirement. Each of 2,520 orders adds a pair of historical segments from every donor per round. The order within a pair is immaterial. All four-round fits receive exactly the same evidence. No order can change eligibility or replace the original chronology.

## How many orders improve?

Positive requires three strict gains. Sustained also requires each gain to be at least as large as the preceding one. Endpoint counts a lower loss in round four than in round one. At least original compares that endpoint saving with the observed one, including ties. Brackets give the minimum and maximum count after dropping any one destination from scoring.

| Objective | Positive | Sustained | Endpoint | At least original |
| --- | ---: | ---: | ---: | ---: |
| Prefix mean | 165 [123, 239] | 15 [8, 20] | 990 [720, 1,080] | 2,340 [2,340, 2,340] |
| 200 bytes | 285 [260, 287] | 29 [13, 33] | 1,080 [990, 1,260] | 2,340 [2,250, 2,340] |
| Last 100 | 319 [200, 352] | 28 [13, 39] | 990 [900, 1,260] | 2,340 [1,890, 2,340] |

These are finite sensitivities. The observations overlap across schedules and real time segments may differ systematically. Counts describe the archived segments and fixed queries. They give no independent replication or significance level.

## Raw loss in bits per byte

Prefix mean gives the 25, 100 and 200-byte rates equal weight. Each historical fit averages independently trained maps over the selected segments, rounding each matrix element once after summing all the quantized weights. The other two rates isolate the complete query and its final half. Positive gains indicate lower cost. Each bracket here omits one destination.

| Objective | Order | R1 | R2 | R3 | R4 | R1 → R2 | R2 → R3 | R3 → R4 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | Original | 5.749091 | 5.767241 | 5.766938 | 5.769515 | -0.018150 [-0.021002, -0.016258] | +0.000303 [-0.000811, +0.001048] | -0.002577 [-0.003565, -0.001611] |
| Prefix mean | Average | 5.764894 | 5.767924 | 5.768984 | 5.769515 | -0.003030 [-0.003582, -0.002547] | -0.001060 [-0.001251, -0.000898] | -0.000531 [-0.000629, -0.000448] |
| 200 bytes | Original | 5.530554 | 5.553455 | 5.552575 | 5.555374 | -0.022902 [-0.025646, -0.015279] | +0.000880 [-0.000208, +0.001666] | -0.002799 [-0.003623, -0.000939] |
| 200 bytes | Average | 5.552552 | 5.554265 | 5.554966 | 5.555374 | -0.001712 [-0.002160, -0.001139] | -0.000701 [-0.000867, -0.000389] | -0.000408 [-0.000500, -0.000195] |
| Last 100 | Original | 5.491958 | 5.517588 | 5.515532 | 5.520782 | -0.025630 [-0.031453, -0.009599] | +0.002056 [+0.000417, +0.003235] | -0.005250 [-0.006886, -0.001792] |
| Last 100 | Average | 5.519018 | 5.519814 | 5.520351 | 5.520782 | -0.000796 [-0.001914, +0.000972] | -0.000537 [-0.000909, +0.000290] | -0.000431 [-0.000600, +0.000091] |

## Does retaining earlier evidence help?

The two controls retain only the newest two historical segments per donor or keep the first pair throughout. They encounter the same segments and discard data. This is a diagnostic about retained evidence. It cannot establish retention of old capabilities. The number after each mean saving counts strict wins by accumulation out of 2,520 schedules.

| Objective | Against | R1 | R2 | R3 | R4 |
| --- | --- | ---: | ---: | ---: | ---: |
| Prefix mean | Last pair | +0.000000 (0) | -0.003030 (972) | -0.004090 (924) | -0.004621 (990) |
| Prefix mean | First pair | +0.000000 (0) | -0.003030 (972) | -0.004090 (924) | -0.004621 (990) |
| 200 bytes | Last pair | +0.000000 (0) | -0.001712 (1,200) | -0.002413 (1,134) | -0.002822 (1,080) |
| 200 bytes | First pair | +0.000000 (0) | -0.001712 (1,200) | -0.002413 (1,134) | -0.002822 (1,080) |
| Last 100 | Last pair | +0.000000 (0) | -0.000796 (1,224) | -0.001333 (1,182) | -0.001764 (990) |
| Last 100 | First pair | +0.000000 (0) | -0.000796 (1,224) | -0.001333 (1,182) | -0.001764 (990) |

Every pair appears equally often at each position, explaining why the two control means agree even when their individual schedules differ. The final fit is order-invariant. The rows compare the final fit with the initial map, local history, eight or one step of private training at each replay boundary and a map trained without differentiating through readout updates. Local uses one eighth of the final fit’s historical volume.

| Objective | Random | Local | Replay | Online | Detached |
| --- | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | -0.104246 | -0.158247 | -0.141449 | -0.119088 | +0.020482 |
| 200 bytes | -0.051117 | -0.104536 | -0.116706 | -0.086267 | +0.022229 |
| Last 100 | -0.002721 | -0.061464 | -0.087877 | -0.063643 | +0.018005 |

### Last 100 bytes by omitted destination

R4 must improve on all five controls with all destinations present and on every row below. The paired test uses the [16 paired visits per home](RESULTS.md#standalone-adaptation-over-disjoint-windows) and their own Detached fits. It requires positive mean savings overall and after each omission.

| Omitted | R4 vs random | R4 vs local | R4 vs replay | R4 vs online | R4 vs detached |
| --- | ---: | ---: | ---: | ---: | ---: |
| Speech | +0.009191 | -0.096264 | -0.109477 | -0.064866 | +0.014702 |
| ECG | +0.016949 | -0.044636 | -0.083657 | -0.049084 | +0.019928 |
| EEG | +0.004403 | +0.022527 | +0.006961 | -0.009987 | +0.018379 |
| Weather | -0.011021 | -0.078038 | -0.112671 | -0.083723 | +0.015020 |
| Microscopy | +0.026500 | -0.064206 | -0.055638 | -0.033663 | +0.019953 |
| Astronomy | -0.019611 | -0.085907 | -0.106234 | -0.083278 | +0.019887 |
| Seismogram | -0.023385 | -0.054757 | -0.084248 | -0.083042 | +0.019812 |
| Satellite | -0.018433 | -0.080050 | -0.137581 | -0.087997 | +0.014421 |
| Multilingual | -0.009079 | -0.071842 | -0.108345 | -0.077146 | +0.019946 |

The paired figures below average over 16 seeds. The row labelled None includes all nine destinations.

| Omitted | Paired vs random | Paired vs local | Paired vs replay | Paired vs online | Paired vs detached |
| --- | ---: | ---: | ---: | ---: | ---: |
| None | -0.000307 | -0.059050 | -0.085463 | -0.061229 | +0.007761 |
| Speech | +0.011750 | -0.093705 | -0.106919 | -0.062308 | +0.005837 |
| ECG | +0.018531 | -0.043055 | -0.082076 | -0.047503 | +0.010596 |
| EEG | +0.001821 | +0.019944 | +0.004378 | -0.012570 | +0.007639 |
| Weather | -0.008793 | -0.075810 | -0.110444 | -0.081496 | +0.004993 |
| Microscopy | +0.028969 | -0.061736 | -0.053168 | -0.031193 | +0.009614 |
| Astronomy | -0.015961 | -0.082258 | -0.102585 | -0.079628 | +0.008025 |
| Seismogram | -0.019886 | -0.051257 | -0.080749 | -0.079543 | +0.007725 |
| Satellite | -0.012868 | -0.074485 | -0.132016 | -0.082432 | +0.007106 |
| Multilingual | -0.006321 | -0.069084 | -0.105588 | -0.074389 | +0.008310 |

### Without weather as a destination

Omit the recipient on the reserved period and retain original training histories. Gains average over all orders. The final fit is identical across orders.

| Objective | Sustained | R1 → R2 | R2 → R3 | R3 → R4 | R4 vs random | R4 vs local | R4 vs replay | R4 vs online | R4 vs detached |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | 15 | -0.002945 | -0.001035 | -0.000520 | -0.109404 | -0.170883 | -0.155164 | -0.124237 | +0.018465 |
| 200 bytes | 24 | -0.001373 | -0.000598 | -0.000365 | -0.045501 | -0.117133 | -0.125144 | -0.084568 | +0.017637 |
| Last 100 | 28 | -0.000758 | -0.000557 | -0.000460 | -0.011021 | -0.078038 | -0.112671 | -0.083723 | +0.015020 |

## Repeated behavior

A joint rule is the ordered vector of nine feature map digests. A joint path is the corresponding vector of full forecast digests. Per-home counts sum distinct entries within each home.

| Round | Subsets | Maps | Joint rules | Joint paths | Per-home maps | Per-home paths |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 28 | 252 | 28 | 28 | 252 | 252 |
| 2 | 70 | 630 | 70 | 70 | 630 | 630 |
| 3 | 28 | 252 | 28 | 28 | 252 | 252 |
| 4 | 1 | 9 | 1 | 1 | 9 | 9 |

## Computation and interpretation

The [screen](../SCREEN.md) adopts the [original schedules](../../merging/ORDER.md). The robustness check requires more than half the schedules to have sustained gains, positive average gains at all three transitions and a positive mean round-four advantage over the newest pair, including every single-home omission. The original gate remains fixed.

The primary receipt includes 1,143 destination fits for 127 even subsets. Every subset contributes the same number of segments from each of the eight donors. The 2,520 schedules and controls use lookup without additional forecast generation. Every comparison uses a common exact grid for the archived binary64 prefix costs. The 25, 100 and 200-byte prices have weights 8, 2 and 1 before division by 600. This calculation used 18.76 CPU seconds and 19.15 elapsed seconds including the public primary audit. No new native steps or observations. Recomputing all schedules requires only the public archive.

[Receipt](order.json) · [Code](../order.py) · [Tests](../../tests/test_featurefit_order.py)
