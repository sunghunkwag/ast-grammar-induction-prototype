# Would a different order of experience change the learning curve?

The [chronological fit](RESULTS.md) **missed** the three-gain requirement. The prefix mean **missed** the order robustness criterion. R4 **missed** the final-window requirement against both private and local controls including every single-destination omission.

## Original chronology

The figures give the three adjacent savings in bits per byte, using exact differences before rounding. The prefix mean is primary.

| Objective | R1 → R2 | R2 → R3 | R3 → R4 |
| --- | ---: | ---: | ---: |
| Prefix mean | -0.000840 | +0.000000 | -0.000464 |
| 200 bytes | -0.000785 | +0.000000 | -0.000588 |
| Last 100 | -0.005065 | +0.000000 | -0.000369 |

Each of 2,520 orders adds a pair of historical segments from every donor per round. The order within a pair is immaterial. All four-round fits receive exactly the same evidence. We retain the original chronology as the sole primary result.

## How many orders improve?

Positive requires three strict gains. Sustained also requires each gain to be at least as large as the preceding one. Endpoint counts a lower loss in round four than in round one. At least original compares that endpoint saving with the observed one, including ties. Brackets give the minimum and maximum count after dropping any one destination from scoring.

| Objective | Positive | Sustained | Endpoint | At least original |
| --- | ---: | ---: | ---: | ---: |
| Prefix mean | 341 [162, 368] | 23 [8, 37] | 1,980 [1,530, 2,070] | 2,520 [1,890, 2,520] |
| 200 bytes | 314 [166, 333] | 40 [7, 49] | 2,160 [1,800, 2,250] | 2,520 [1,890, 2,520] |
| Last 100 | 20 [4, 55] | 6 [0, 21] | 1,260 [630, 1,710] | 2,070 [1,260, 2,520] |

These are finite sensitivities. The observations overlap across schedules and real time segments may differ systematically. Counts describe the archived segments and fixed queries. They give no independent replication or significance level.

## Raw loss in bits per byte

Prefix mean gives the 25, 100 and 200-byte rates equal weight. The objective in each historical fit remains total wire loss. The other two rates isolate the complete query and its final half. Positive gains indicate lower cost. Each bracket here omits one destination.

| Objective | Order | R1 | R2 | R3 | R4 | R1 → R2 | R2 → R3 | R3 → R4 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | Original | 5.507597 | 5.508437 | 5.508437 | 5.508902 | -0.000840 [-0.005323, +0.004025] | +0.000000 [+0.000000, +0.000000] | -0.000464 [-0.000522, +0.000000] |
| Prefix mean | Average | 5.529954 | 5.520857 | 5.513879 | 5.508902 | +0.009097 [+0.003998, +0.010820] | +0.006978 [+0.003525, +0.008377] | +0.004977 [+0.000522, +0.005600] |
| 200 bytes | Original | 5.491315 | 5.492101 | 5.492101 | 5.492688 | -0.000785 [-0.005415, +0.004086] | +0.000000 [+0.000000, +0.000000] | -0.000588 [-0.000661, +0.000000] |
| 200 bytes | Average | 5.509611 | 5.502472 | 5.498429 | 5.492688 | +0.007139 [+0.003773, +0.009629] | +0.004043 [+0.001687, +0.006232] | +0.005741 [+0.000212, +0.006579] |
| Last 100 | Original | 5.576362 | 5.581427 | 5.581427 | 5.581796 | -0.005065 [-0.012111, +0.001344] | +0.000000 [+0.000000, +0.000000] | -0.000369 [-0.000415, +0.000000] |
| Last 100 | Average | 5.584921 | 5.583099 | 5.584773 | 5.581796 | +0.001822 [-0.000776, +0.005083] | -0.001674 [-0.003273, +0.001584] | +0.002976 [-0.000157, +0.003844] |

## Does retaining earlier evidence help?

The two controls retain only the newest two historical segments per donor or keep the first pair throughout. They encounter the same segments and discard data. This is a diagnostic about retained evidence. It cannot establish retention of old capabilities. The number after each mean saving counts strict wins by accumulation out of 2,520 schedules.

| Objective | Against | R1 | R2 | R3 | R4 |
| --- | --- | ---: | ---: | ---: | ---: |
| Prefix mean | Last pair | +0.000000 (0) | +0.009097 (1,578) | +0.016075 (1,848) | +0.021052 (1,980) |
| Prefix mean | First pair | +0.000000 (0) | +0.009097 (1,578) | +0.016075 (1,848) | +0.021052 (1,980) |
| 200 bytes | Last pair | +0.000000 (0) | +0.007139 (1,686) | +0.011183 (1,920) | +0.016923 (2,160) |
| 200 bytes | First pair | +0.000000 (0) | +0.007139 (1,686) | +0.011183 (1,920) | +0.016923 (2,160) |
| Last 100 | Last pair | +0.000000 (0) | +0.001822 (1,260) | +0.000148 (1,158) | +0.003124 (1,260) |
| Last 100 | First pair | +0.000000 (0) | +0.001822 (1,260) | +0.000148 (1,158) | +0.003124 (1,260) |

Each pair appears equally often at each position, explaining why the two control means agree even when their individual schedules differ. The final fit is order-invariant. Below are its mean savings against three causal controls.

Brackets give the range after dropping each destination in turn.

| Objective | Private regime | Deny | Local regime |
| --- | ---: | ---: | ---: |
| Prefix mean | -0.013246 [-0.020700, -0.005018] | +0.286778 [+0.193659, +0.324796] | +0.012619 [+0.007538, +0.015940] |
| 200 bytes | -0.020717 [-0.026142, -0.005033] | +0.337633 [+0.214120, +0.386903] | +0.018519 [+0.003679, +0.025268] |
| Last 100 | -0.022498 [-0.031871, +0.004056] | +0.329338 [+0.190571, +0.400844] | +0.049640 [+0.026828, +0.055845] |

### Last 100 bytes by omitted destination

The advantage of R4 must remain positive against both fixed controls on every row.

| Omitted | R4 vs private regime | R4 vs local regime |
| --- | ---: | ---: |
| Speech | +0.004056 | +0.055845 |
| ECG | -0.025311 | +0.055845 |
| EEG | -0.025311 | +0.055845 |
| Weather | -0.025311 | +0.055845 |
| Microscopy | -0.023341 | +0.026828 |
| Astronomy | -0.027418 | +0.042702 |
| Seismogram | -0.022308 | +0.055282 |
| Satellite | -0.025672 | +0.055845 |
| Multilingual | -0.031871 | +0.042723 |

### Without weather as a destination

The omission removes the recipient on the reserved period, retaining original training histories. Gains are averages over all orders. R4 savings cover the identical fit across all orders.

| Objective | Sustained | R1 → R2 | R2 → R3 | R3 → R4 | R4 vs private | R4 vs local |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | 32 | +0.009839 | +0.007731 | +0.005600 | -0.011266 | +0.010988 |
| 200 bytes | 40 | +0.008032 | +0.004548 | +0.006458 | -0.023306 | +0.020834 |
| Last 100 | 6 | +0.002049 | -0.001883 | +0.003348 | -0.025311 | +0.055845 |

## Repeated behavior

A joint rule is the ordered vector of nine fitted masks. A joint path is the corresponding vector of full forecast digests. Per-home counts sum distinct entries within each home.

| Round | Subsets | Masks | Joint rules | Joint paths | Per-home masks | Per-home paths |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 28 | 20 | 28 | 28 | 87 | 80 |
| 2 | 70 | 11 | 45 | 43 | 51 | 46 |
| 3 | 28 | 6 | 12 | 12 | 18 | 18 |
| 4 | 1 | 1 | 1 | 1 | 9 | 9 |

## Computation and interpretation

The [order test](../../merging/ORDER.md) was specified in the [screen](../SCREEN.md). The robustness check requires more than half the schedules to have sustained gains, positive average gains at all three transitions and a positive mean round-four advantage over the newest pair, including every single-home omission. The original gate remains fixed.

All 127 nonempty even subsets use the exact training price grid with wide integer sums. Each of 1,143 destination fits compares 256 rules. The 2,520 schedules and controls use lookup without additional forecast generation. Every comparison uses a common exact grid for the archived binary64 prefix costs. The 25, 100 and 200-byte prices have weights 8, 2 and 1 before division by 600. This calculation used 3.01 CPU seconds and 3.02 elapsed seconds including the public primary audit. No new native steps or observations. Recomputing all schedules requires only the public archive.

[Receipt](order.json) · [Code](../order.py) · [Tests](../../tests/test_regimes_order.py)
