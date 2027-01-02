# Would a different order of experience change the learning curve?

The [chronological fit](RESULTS.md) **missed** the three-gain requirement. The prefix mean **missed** the order robustness criterion. R4 **missed** the final-window requirement against both private and local controls including every single-destination omission.

## Original chronology

The figures give the three adjacent savings in bits per byte, using exact differences before rounding. The prefix mean is primary.

| Objective | R1 → R2 | R2 → R3 | R3 → R4 |
| --- | ---: | ---: | ---: |
| Prefix mean | -0.001000 | +0.001096 | -0.001541 |
| 200 bytes | -0.001975 | +0.003227 | -0.001757 |
| Last 100 | -0.002922 | +0.003736 | -0.000879 |

Each of 2,520 orders adds a pair of historical segments from every donor per round. The order within a pair is immaterial. All four-round fits receive exactly the same evidence. We retain the original chronology as the sole primary result.

## How many orders improve?

Positive requires three strict gains. Sustained also requires each gain to be at least as large as the preceding one. Endpoint counts a lower loss in round four than in round one. At least original compares that endpoint saving with the observed one, including ties. Brackets give the minimum and maximum count after dropping any one destination from scoring.

| Objective | Positive | Sustained | Endpoint | At least original |
| --- | ---: | ---: | ---: | ---: |
| Prefix mean | 43 [0, 98] | 0 [0, 3] | 810 [630, 1,170] | 1,530 [1,350, 2,160] |
| 200 bytes | 10 [0, 30] | 2 [0, 10] | 360 [360, 810] | 1,170 [1,080, 1,800] |
| Last 100 | 0 [0, 24] | 0 [0, 0] | 90 [0, 720] | 810 [720, 1,710] |

These are finite sensitivities. The observations overlap across schedules and real time segments may differ systematically. Counts describe the archived segments and fixed queries. They give no independent replication or significance level.

## Raw loss in bits per byte

Prefix mean gives the 25, 100 and 200-byte rates equal weight. The objective in each historical fit remains total wire loss. The other two rates isolate the complete query and its final half. Positive gains indicate lower cost. Each bracket here omits one destination.

| Objective | Order | R1 | R2 | R3 | R4 | R1 → R2 | R2 → R3 | R3 → R4 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | Original | 5.851072 | 5.852073 | 5.850977 | 5.852518 | -0.001000 [-0.001126, +0.000001] | +0.001096 [-0.001541, +0.002859] | -0.001541 [-0.002861, +0.001039] |
| Prefix mean | Average | 5.855576 | 5.852350 | 5.852009 | 5.852518 | +0.003226 [+0.000758, +0.004235] | +0.000340 [-0.000639, +0.000786] | -0.000509 [-0.001096, +0.000220] |
| 200 bytes | Original | 5.455809 | 5.457784 | 5.454557 | 5.456314 | -0.001975 [-0.002222, +0.000000] | +0.003227 [-0.000569, +0.004198] | -0.001757 [-0.004199, +0.002222] |
| 200 bytes | Average | 5.455057 | 5.455025 | 5.456074 | 5.456314 | +0.000032 [-0.000448, +0.001126] | -0.001049 [-0.001250, -0.000453] | -0.000240 [-0.001301, +0.000930] |
| Last 100 | Original | 5.086382 | 5.089304 | 5.085568 | 5.086447 | -0.002922 [-0.003287, +0.000000] | +0.003736 [-0.000074, +0.004276] | -0.000879 [-0.004276, +0.003288] |
| Last 100 | Average | 5.083984 | 5.085207 | 5.086706 | 5.086447 | -0.001222 [-0.002010, -0.000514] | -0.001499 [-0.001810, -0.001032] | +0.000259 [-0.001235, +0.001513] |

## Does retaining earlier evidence help?

The two controls retain only the newest two historical segments per donor or keep the first pair throughout. They encounter the same segments and discard data. This is a diagnostic about retained evidence. It cannot establish retention of old capabilities. The number after each mean saving counts strict wins by accumulation out of 2,520 schedules.

| Objective | Against | R1 | R2 | R3 | R4 |
| --- | --- | ---: | ---: | ---: | ---: |
| Prefix mean | Last pair | +0.000000 (0) | +0.003226 (1,044) | +0.003567 (1,020) | +0.003058 (810) |
| Prefix mean | First pair | +0.000000 (0) | +0.003226 (1,044) | +0.003567 (1,020) | +0.003058 (810) |
| 200 bytes | Last pair | +0.000000 (0) | +0.000032 (894) | -0.001018 (672) | -0.001257 (360) |
| 200 bytes | First pair | +0.000000 (0) | +0.000032 (894) | -0.001018 (672) | -0.001257 (360) |
| Last 100 | Last pair | +0.000000 (0) | -0.001222 (642) | -0.002721 (360) | -0.002463 (90) |
| Last 100 | First pair | +0.000000 (0) | -0.001222 (642) | -0.002721 (360) | -0.002463 (90) |

Each pair appears equally often at each position, explaining why the two control means agree even when their individual schedules differ. The final fit is order-invariant. Below are its mean savings against three causal controls.

Brackets give the range after dropping each destination in turn.

| Objective | Private commit | Allow (immediate writes) | Local commit |
| --- | ---: | ---: | ---: |
| Prefix mean | -0.005891 [-0.012761, +0.012953] | -0.005729 [-0.012440, +0.001650] | +0.029177 [+0.010970, +0.040881] |
| 200 bytes | -0.019150 [-0.025551, -0.005958] | -0.023941 [-0.028073, -0.015369] | -0.020689 [-0.025269, -0.005825] |
| Last 100 | -0.012518 [-0.027904, +0.005361] | -0.026734 [-0.030075, -0.018719] | +0.002895 [-0.015913, +0.024501] |

### Last 100 bytes by omitted destination

The advantage of R4 must remain positive against both fixed controls on every row.

| Omitted | R4 vs private commit | R4 vs local commit |
| --- | ---: | ---: |
| Speech | -0.015758 | +0.003257 |
| ECG | -0.016519 | +0.003257 |
| EEG | -0.015841 | +0.003257 |
| Weather | -0.015056 | +0.003257 |
| Microscopy | -0.011403 | +0.003257 |
| Astronomy | -0.007571 | +0.001634 |
| Seismogram | +0.005361 | +0.024501 |
| Satellite | -0.007974 | -0.000452 |
| Multilingual | -0.027904 | -0.015913 |

### Without weather as a destination

The omission removes the recipient on the reserved period, retaining original training histories. Gains are averages over all orders. R4 savings cover the identical fit across all orders.

| Objective | Sustained | R1 → R2 | R2 → R3 | R3 → R4 | R4 vs private | R4 vs local |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | 0 | +0.003629 | +0.000383 | -0.000572 | -0.010662 | +0.032824 |
| 200 bytes | 2 | +0.000036 | -0.001180 | -0.000269 | -0.023225 | -0.023275 |
| Last 100 | 0 | -0.001375 | -0.001686 | +0.000291 | -0.015056 | +0.003257 |

## Repeated behavior

A joint rule is the ordered vector of nine fitted masks. A joint path is the corresponding vector of full forecast digests. Per-home counts sum distinct entries within each home.

| Round | Subsets | Masks | Joint rules | Joint paths | Per-home masks | Per-home paths |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 28 | 9 | 20 | 20 | 53 | 53 |
| 2 | 70 | 8 | 30 | 30 | 36 | 36 |
| 3 | 28 | 3 | 8 | 8 | 18 | 18 |
| 4 | 1 | 2 | 1 | 1 | 9 | 9 |

## Computation and interpretation

The [order test](../../merging/ORDER.md) was specified in the [screen](../SCREEN.md). The robustness check requires more than half the schedules to have sustained gains, positive average gains at all three transitions and a positive mean round-four advantage over the newest pair, including every single-home omission. The original gate remains fixed.

All 127 nonempty even subsets use the exact training price grid with wide integer sums. Each of 1,143 destination fits compares 256 rules. The 2,520 schedules and controls use lookup without additional forecast generation. Every comparison uses a common exact grid for the archived binary64 prefix costs. The 25, 100 and 200-byte prices have weights 8, 2 and 1 before division by 600. This calculation used 4.29 CPU seconds and 4.30 elapsed seconds including the public primary audit. No new native steps or observations. Recomputing all schedules requires only the public archive.

[Receipt](order.json) · [Code](../order.py) · [Tests](../../tests/test_consolidation_order.py)
