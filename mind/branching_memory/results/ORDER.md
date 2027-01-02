# Would a different order of experience change the learning curve?

The [chronological fit](RESULTS.md) **missed** the three-gain requirement. The prefix mean **missed** the order robustness criterion. R4 **missed** the final-window requirement against all three controls including every single-destination omission.

## Original chronology

The figures give the three adjacent savings in bits per byte, using exact differences before rounding. The prefix mean is primary.

| Objective | R1 → R2 | R2 → R3 | R3 → R4 |
| --- | ---: | ---: | ---: |
| Prefix mean | +0.061785 | -0.020183 | -0.001102 |
| 200 bytes | +0.044430 | -0.061910 | -0.001037 |
| Last 100 | +0.043736 | -0.117252 | +0.001692 |

Each of 2,520 orders adds a pair of historical segments from every donor per round. The order within a pair is immaterial. All four-round fits receive exactly the same evidence. We retain the original chronology as the sole primary result.

## How many orders improve?

Positive requires three strict gains. Sustained also requires each gain to be at least as large as the preceding one. Endpoint counts a lower loss in round four than in round one. At least original compares that endpoint saving with the observed one, including ties. Brackets give the minimum and maximum count after dropping any one destination from scoring.

| Objective | Positive | Sustained | Endpoint | At least original |
| --- | ---: | ---: | ---: | ---: |
| Prefix mean | 73 [1, 126] | 4 [0, 6] | 1,530 [450, 1,710] | 810 [630, 2,430] |
| 200 bytes | 62 [8, 147] | 4 [0, 10] | 810 [450, 1,350] | 1,440 [810, 2,430] |
| Last 100 | 49 [4, 101] | 1 [0, 5] | 720 [450, 990] | 1,710 [1,530, 2,430] |

These are finite sensitivities. The observations overlap across schedules and real time segments may differ systematically. Counts describe the archived segments and fixed queries. They give no independent replication or significance level.

## Raw loss in bits per byte

Prefix mean gives the 25, 100 and 200-byte rates equal weight. The objective in each historical fit remains total wire loss. The other two rates isolate the complete query and its final half. Positive gains indicate lower cost. Each bracket here omits one destination.

| Objective | Order | R1 | R2 | R3 | R4 | R1 → R2 | R2 → R3 | R3 → R4 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | Original | 5.741669 | 5.679884 | 5.700067 | 5.701168 | +0.061785 [+0.000000, +0.069508] | -0.020183 [-0.023003, -0.006923] | -0.001102 [-0.002085, +0.000192] |
| Prefix mean | Average | 5.718501 | 5.711401 | 5.705960 | 5.701168 | +0.007100 [-0.001265, +0.008903] | +0.005441 [-0.003222, +0.008319] | +0.004792 [-0.004444, +0.007809] |
| 200 bytes | Original | 5.447913 | 5.403482 | 5.465393 | 5.466429 | +0.044430 [+0.000000, +0.049984] | -0.061910 [-0.070052, -0.032621] | -0.001037 [-0.004842, +0.001495] |
| 200 bytes | Average | 5.453841 | 5.455224 | 5.458577 | 5.466429 | -0.001383 [-0.005977, +0.001693] | -0.003353 [-0.008801, +0.001487] | -0.007853 [-0.012095, -0.002018] |
| Last 100 | Original | 5.248599 | 5.204863 | 5.322116 | 5.320424 | +0.043736 [+0.000000, +0.049203] | -0.117252 [-0.132413, -0.068413] | +0.001692 [-0.005836, +0.006834] |
| Last 100 | Average | 5.279969 | 5.287769 | 5.298885 | 5.320424 | -0.007800 [-0.012102, -0.001785] | -0.011116 [-0.015285, -0.003352] | -0.021539 [-0.028318, -0.011123] |

## Does retaining earlier evidence help?

The two controls retain only the newest two historical segments per donor or keep the first pair throughout. They encounter the same segments and discard data. This is a diagnostic about retained evidence. It cannot establish retention of old capabilities. The number after each mean saving counts strict wins by accumulation out of 2,520 schedules.

| Objective | Against | R1 | R2 | R3 | R4 |
| --- | --- | ---: | ---: | ---: | ---: |
| Prefix mean | Last pair | +0.000000 (0) | +0.007100 (1,296) | +0.012540 (1,494) | +0.017333 (1,530) |
| Prefix mean | First pair | +0.000000 (0) | +0.007100 (1,296) | +0.012540 (1,494) | +0.017333 (1,530) |
| 200 bytes | Last pair | +0.000000 (0) | -0.001383 (960) | -0.004736 (1,038) | -0.012588 (810) |
| 200 bytes | First pair | +0.000000 (0) | -0.001383 (960) | -0.004736 (1,038) | -0.012588 (810) |
| Last 100 | Last pair | +0.000000 (0) | -0.007800 (906) | -0.018916 (942) | -0.040454 (720) |
| Last 100 | First pair | +0.000000 (0) | -0.007800 (906) | -0.018916 (942) | -0.040454 (720) |

Each pair appears equally often at each position, explaining why the two control means agree even when their individual schedules differ. The final fit is order-invariant. Below are its mean savings against three causal controls.

Brackets give the range after dropping each destination in turn.

| Objective | Private branch | Always branch | Local branch |
| --- | ---: | ---: | ---: |
| Prefix mean | -0.028017 [-0.032500, -0.016888] | -0.011030 [-0.012408, -0.004708] | +0.013241 [-0.014021, +0.022596] |
| 200 bytes | -0.073763 [-0.082923, -0.047160] | -0.038866 [-0.043724, -0.024349] | -0.026467 [-0.041659, -0.010400] |
| Last 100 | -0.128159 [-0.144662, -0.080726] | -0.081830 [-0.092059, -0.058231] | -0.052129 [-0.076781, -0.024817] |

### Last 100 bytes by omitted destination

R4 must improve on private adaptation, unconditional branching and local fitting with all destinations present and on every row below.

| Omitted | R4 vs private branch | R4 vs always branch | R4 vs local branch |
| --- | ---: | ---: | ---: |
| Speech | -0.143305 | -0.092059 | -0.058887 |
| ECG | -0.080726 | -0.062056 | -0.028642 |
| EEG | -0.144177 | -0.092059 | -0.058644 |
| Weather | -0.126464 | -0.092059 | -0.039081 |
| Microscopy | -0.111569 | -0.058231 | -0.024817 |
| Astronomy | -0.144122 | -0.092059 | -0.060060 |
| Seismogram | -0.144662 | -0.092059 | -0.058649 |
| Satellite | -0.133825 | -0.063832 | -0.076781 |
| Multilingual | -0.124579 | -0.092059 | -0.063602 |

### Without weather as a destination

Omit the recipient on the reserved period and retain original training histories. Gains average over all orders. The final fit is identical across orders.

| Objective | Sustained | R1 → R2 | R2 → R3 | R3 → R4 | R4 vs private | R4 vs always | R4 vs local |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | 5 | +0.008536 | +0.006246 | +0.005812 | -0.028403 | -0.012408 | +0.017879 |
| 200 bytes | 5 | +0.000418 | -0.003186 | -0.008343 | -0.073930 | -0.043724 | -0.020095 |
| Last 100 | 5 | -0.004639 | -0.011199 | -0.023924 | -0.126464 | -0.092059 | -0.039081 |

## Repeated behavior

A joint rule is the ordered vector of nine fitted masks. A joint path is the corresponding vector of full forecast digests. Per-home counts sum distinct entries within each home.

| Round | Subsets | Masks | Joint rules | Joint paths | Per-home masks | Per-home paths |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 28 | 13 | 27 | 27 | 63 | 63 |
| 2 | 70 | 12 | 44 | 44 | 65 | 65 |
| 3 | 28 | 6 | 24 | 24 | 36 | 36 |
| 4 | 1 | 2 | 1 | 1 | 9 | 9 |

## Computation and interpretation

The [order test](../../merging/ORDER.md) was specified in the [screen](../SCREEN.md). The robustness check requires more than half the schedules to have sustained gains, positive average gains at all three transitions and a positive mean round-four advantage over the newest pair, including every single-home omission. The original gate remains fixed.

All 127 nonempty even subsets use the exact training price grid with wide integer sums. Each of 1,143 destination fits compares 16 rules. The 2,520 schedules and controls use lookup without additional forecast generation. Every comparison uses a common exact grid for the archived binary64 prefix costs. The 25, 100 and 200-byte prices have weights 8, 2 and 1 before division by 600. This calculation used 4.35 CPU seconds and 4.37 elapsed seconds including the public primary audit. No new native steps or observations. Recomputing all schedules requires only the public archive.

[Receipt](order.json) · [Code](../order.py) · [Tests](../../tests/test_branching_memory_order.py)
