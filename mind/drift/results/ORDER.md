# Does the order of experience change how Drift learns?

Drift **missed the directional uncertainty criterion** for the last 100 bytes. The paired fit missed the six comparisons including every omission. The final fit missed the same requirement.

The mean prefix loss **missed the registered robustness criterion**. The original order missed the requirement for three sustained gains. Each of 2,520 orders adds a pair of historical segments from every donor per round. The order within a pair is immaterial. All four-round fits receive exactly the same evidence. No order can change eligibility or replace the original chronology.

## How many orders improve?

Positive requires three strict gains. Sustained also requires each gain to be at least as large as the preceding one. Endpoint counts a lower loss in round four than in round one. At least original compares that endpoint saving with the observed one, including ties. Brackets give the minimum and maximum count after dropping any one destination from scoring.

| Objective | Positive | Sustained | Endpoint | At least original |
| --- | ---: | ---: | ---: | ---: |
| Prefix mean | 291 [228, 415] | 21 [22, 41] | 1,620 [1,620, 1,980] | 2,340 [1,980, 2,520] |
| 200 bytes | 347 [306, 499] | 17 [13, 40] | 1,440 [1,170, 1,710] | 270 [180, 1,800] |
| Last 100 | 268 [120, 339] | 20 [11, 25] | 1,350 [1,170, 1,530] | 180 [90, 2,160] |

These are finite sensitivities. The observations overlap across schedules and real time segments may differ systematically. Counts describe the archived segments and fixed queries. They give no independent replication or significance level.

## Raw loss in bits per byte

Prefix mean gives the 25, 100 and 200-byte rates equal weight. Each historical fit averages independently fitted log parameters over the selected segments, rounding each coordinate once after summing all the quantized values. The other two rates isolate the complete query and its final half. Positive gains indicate lower cost. Each bracket here omits one destination.

| Objective | Order | R1 | R2 | R3 | R4 | R1 → R2 | R2 → R3 | R3 → R4 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | Original | 5.484788 | 5.486556 | 5.487834 | 5.488282 | -0.001769 [-0.005383, +0.000119] | -0.001277 [-0.003464, -0.000010] | -0.000448 [-0.001584, +0.000113] |
| Prefix mean | Average | 5.489570 | 5.488731 | 5.488458 | 5.488282 | +0.000838 [+0.000740, +0.001005] | +0.000274 [+0.000234, +0.000326] | +0.000176 [+0.000137, +0.000204] |
| 200 bytes | Original | 5.379523 | 5.378318 | 5.377074 | 5.376572 | +0.001205 [-0.000947, +0.002666] | +0.001244 [+0.000006, +0.002048] | +0.000501 [-0.000185, +0.000900] |
| 200 bytes | Average | 5.377033 | 5.376727 | 5.376635 | 5.376572 | +0.000306 [+0.000219, +0.000484] | +0.000093 [+0.000062, +0.000146] | +0.000062 [+0.000039, +0.000083] |
| Last 100 | Original | 5.346411 | 5.345097 | 5.343142 | 5.342558 | +0.001315 [-0.000849, +0.002472] | +0.001955 [-0.000351, +0.002945] | +0.000584 [-0.000121, +0.001075] |
| Last 100 | Average | 5.342351 | 5.342484 | 5.342543 | 5.342558 | -0.000132 [-0.000221, +0.000162] | -0.000059 [-0.000088, +0.000028] | -0.000015 [-0.000042, +0.000020] |

## Does retaining earlier evidence help?

The two controls retain only the newest two historical segments per donor or keep the first pair throughout. They encounter the same segments and discard data. This is a diagnostic about retained evidence. It cannot establish retention of old capabilities. The number after each mean saving counts strict wins by accumulation out of 2,520 schedules.

| Objective | Against | R1 | R2 | R3 | R4 |
| --- | --- | ---: | ---: | ---: | ---: |
| Prefix mean | Last pair | +0.000000 (0) | +0.000838 (1,326) | +0.001112 (1,422) | +0.001288 (1,620) |
| Prefix mean | First pair | +0.000000 (0) | +0.000838 (1,326) | +0.001112 (1,422) | +0.001288 (1,620) |
| 200 bytes | Last pair | +0.000000 (0) | +0.000306 (1,350) | +0.000398 (1,326) | +0.000461 (1,440) |
| 200 bytes | First pair | +0.000000 (0) | +0.000306 (1,350) | +0.000398 (1,326) | +0.000461 (1,440) |
| Last 100 | Last pair | +0.000000 (0) | -0.000132 (1,236) | -0.000191 (1,248) | -0.000206 (1,350) |
| Last 100 | First pair | +0.000000 (0) | -0.000132 (1,236) | -0.000191 (1,248) | -0.000206 (1,350) |

Every pair appears equally often at each position, explaining why the two control means agree even when their individual schedules differ. The final fit is order-invariant. The following table gives the savings of the final Drift fit against six controls, in bits per byte. Local uses eight recipient segments. Replay refits on disclosed prefixes. Grid mixes 27 private trajectories. Error, Scramble and Constant apply interventions to the final fit, which uses all 64 donor segments.

| Objective | Local | Replay | Grid | Error | Scramble | Constant |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | -0.072378 | -0.026900 | -0.109093 | +0.120174 | -0.039361 | +0.000411 |
| 200 bytes | -0.063416 | -0.021942 | -0.067979 | +0.312784 | -0.002052 | +0.000860 |
| Last 100 | -0.060213 | -0.016020 | -0.025680 | +0.492958 | +0.022399 | +0.001345 |

### Last 100 bytes by omitted destination

For the directional uncertainty criterion, both the final and paired fits must save bits against every control overall and after omitting each destination in turn. The final fit is fixed across schedules. Each entry below is a saving in bits per byte. The row labelled None includes all nine destinations.

| Omitted | R4 vs local | R4 vs replay | R4 vs grid | R4 vs error | R4 vs scramble | R4 vs constant |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| None | -0.060213 | -0.016020 | -0.025680 | +0.492958 | +0.022399 | +0.001345 |
| Speech | -0.061940 | -0.012324 | -0.019971 | +0.444435 | +0.009159 | +0.001509 |
| ECG | -0.075729 | -0.028381 | -0.039313 | +0.531672 | +0.013782 | +0.001510 |
| EEG | -0.060883 | -0.009062 | -0.018355 | +0.531156 | +0.030790 | +0.001405 |
| Weather | -0.069619 | -0.020829 | -0.034098 | +0.515558 | +0.026114 | +0.001437 |
| Microscopy | -0.058834 | -0.010449 | -0.029819 | +0.533709 | +0.020007 | +0.001477 |
| Astronomy | -0.066415 | -0.018660 | -0.029054 | +0.477718 | +0.025470 | +0.001510 |
| Seismogram | -0.046480 | +0.003604 | -0.005364 | +0.419558 | +0.026002 | +0.001496 |
| Satellite | -0.038441 | -0.026443 | -0.017195 | +0.516002 | +0.020749 | +0.000226 |
| Multilingual | -0.063572 | -0.021635 | -0.037947 | +0.466815 | +0.029515 | +0.001533 |

Each paired fit uses a single historical segment from each donor. Its Error, Scramble and Constant interventions use exactly those parameters. The figures average over 16 seeds corresponding to eight panels used twice.

| Omitted | Paired vs local | Paired vs replay | Paired vs grid | Paired vs error | Paired vs scramble | Paired vs constant |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| None | -0.059701 | -0.015508 | -0.025168 | +0.494730 | +0.024070 | +0.001407 |
| Speech | -0.061377 | -0.011760 | -0.019407 | +0.446378 | +0.010682 | +0.001574 |
| ECG | -0.074925 | -0.027578 | -0.038509 | +0.533741 | +0.015517 | +0.001572 |
| EEG | -0.060198 | -0.008378 | -0.017671 | +0.532852 | +0.032474 | +0.001458 |
| Weather | -0.068989 | -0.020199 | -0.033468 | +0.517363 | +0.027830 | +0.001481 |
| Microscopy | -0.058090 | -0.009706 | -0.029076 | +0.535695 | +0.022006 | +0.001540 |
| Astronomy | -0.065826 | -0.018071 | -0.028465 | +0.479540 | +0.027338 | +0.001579 |
| Seismogram | -0.046973 | +0.003111 | -0.005857 | +0.420398 | +0.026981 | +0.001556 |
| Satellite | -0.037984 | -0.025987 | -0.016738 | +0.517930 | +0.022458 | +0.000299 |
| Multilingual | -0.062946 | -0.021009 | -0.037321 | +0.468673 | +0.031345 | +0.001605 |

### Without weather as a destination

Omit the recipient on the reserved period and retain original training histories. Gains average over all orders. The final fit is identical across orders.

| Objective | Sustained | R1 → R2 | R2 → R3 | R3 → R4 | R4 vs local | R4 vs replay | R4 vs grid | R4 vs error | R4 vs scramble | R4 vs constant |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | 33 | +0.000778 | +0.000251 | +0.000163 | -0.073133 | -0.021058 | -0.116670 | +0.132243 | -0.034517 | +0.000446 |
| 200 bytes | 13 | +0.000264 | +0.000077 | +0.000055 | -0.069377 | -0.022326 | -0.075282 | +0.333917 | +0.003687 | +0.000923 |
| Last 100 | 23 | -0.000166 | -0.000072 | -0.000018 | -0.069619 | -0.020829 | -0.034098 | +0.515558 | +0.026114 | +0.001437 |

## Repeated behavior

A joint rule is the ordered vector of nine filter parameter digests. A joint path is the corresponding vector of full forecast digests. Per-home counts sum distinct entries within each home.

| Round | Subsets | Policies | Joint rules | Joint paths | Per-home policies | Per-home paths |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 28 | 252 | 28 | 28 | 252 | 252 |
| 2 | 70 | 630 | 70 | 70 | 630 | 630 |
| 3 | 28 | 252 | 28 | 28 | 252 | 252 |
| 4 | 1 | 9 | 1 | 1 | 9 | 9 |

## Computation and interpretation

The [screen](../SCREEN.md) adopts the [original schedules](../../merging/ORDER.md). The robustness check requires more than half the schedules to have sustained gains, positive average gains at all three transitions and a positive mean round-four advantage over the newest pair, including every single-home omission. The original gate remains fixed.

The primary receipt includes 1,143 destination fits for 127 even subsets. Every subset contributes the same number of segments from each of the eight donors. The 2,520 schedules and controls use lookup without additional forecast generation. Every comparison uses a common exact grid for the archived binary64 prefix costs. The 25, 100 and 200-byte prices have weights 8, 2 and 1 before division by 600. This calculation used 29.00 CPU seconds and 29.42 elapsed seconds including the public primary audit. No new native steps or observations. Recomputing all schedules requires only the public archive.

[Receipt](order.json) · [Code](../order.py) · [Tests](../../tests/test_drift_order.py)
