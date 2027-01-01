# Would a different order of experience change the learning curve?

The prefix mean **missed the registered robustness criterion**. Each of 2,520 orders adds a pair of historical segments from every donor per round. The order within a pair is immaterial. All four-round fits receive exactly the same evidence. We retain the original chronology as the sole primary result.

## How many orders improve?

Positive requires three strict gains. Sustained also requires each gain to be at least as large as the preceding one. Endpoint counts a lower loss in round four than in round one. At least original compares that endpoint saving with the observed one, including ties. Brackets give the minimum and maximum count after dropping any one destination from scoring.

| Objective | Positive | Sustained | Endpoint | At least original |
| --- | ---: | ---: | ---: | ---: |
| Prefix mean | 121 [17, 247] | 12 [1, 20] | 900 [540, 1,350] | 270 [90, 270] |
| 200 bytes | 36 [8, 89] | 0 [0, 2] | 630 [360, 990] | 270 [90, 270] |
| Last 100 | 2 [0, 48] | 0 [0, 0] | 810 [540, 900] | 270 [90, 540] |

These are finite sensitivities. The observations overlap across schedules and real time segments may differ systematically. Counts describe the archived segments and fixed queries. They give no independent replication or significance level.

## Raw loss in bits per byte

Prefix mean gives the 25, 100 and 200-byte rates equal weight. The objective in each historical fit remains total wire loss. The other two rates isolate the complete query and its final half. Positive gains indicate lower cost. Each bracket here omits one destination.

| Objective | Order | R1 | R2 | R3 | R4 | R1 → R2 | R2 → R3 | R3 → R4 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | Original | 5.418189 | 5.415682 | 5.412852 | 5.412240 | +0.002507 [+0.000563, +0.004069] | +0.002829 [+0.001433, +0.003372] | +0.000613 [-0.000911, +0.001788] |
| Prefix mean | Average | 5.411480 | 5.411560 | 5.412235 | 5.412240 | -0.000079 [-0.001002, +0.000549] | -0.000675 [-0.000797, -0.000436] | -0.000005 [-0.000407, +0.000738] |
| 200 bytes | Original | 5.174165 | 5.170268 | 5.166886 | 5.167292 | +0.003898 [+0.001243, +0.005283] | +0.003382 [+0.002044, +0.004174] | -0.000406 [-0.001680, +0.000517] |
| 200 bytes | Average | 5.165868 | 5.165413 | 5.166219 | 5.167292 | +0.000456 [-0.000920, +0.001166] | -0.000807 [-0.001023, -0.000563] | -0.001073 [-0.001426, -0.000133] |
| Last 100 | Original | 5.095964 | 5.091793 | 5.090135 | 5.093192 | +0.004171 [+0.002040, +0.007378] | +0.001658 [-0.000821, +0.002863] | -0.003057 [-0.003813, -0.000753] |
| Last 100 | Average | 5.091200 | 5.089594 | 5.089988 | 5.093192 | +0.001606 [+0.000246, +0.002146] | -0.000394 [-0.000678, -0.000219] | -0.003204 [-0.003735, -0.002613] |

## Does retaining earlier evidence help?

The two controls retain only the newest two historical segments per donor or keep the first pair throughout. They encounter the same segments and discard data. This is a diagnostic about retained evidence. It cannot establish retention of old capabilities. The number after each mean saving counts strict wins by accumulation out of 2,520 schedules.

| Objective | Against | R1 | R2 | R3 | R4 |
| --- | --- | ---: | ---: | ---: | ---: |
| Prefix mean | Last pair | +0.000000 (0) | -0.000079 (1,056) | -0.000755 (876) | -0.000760 (900) |
| Prefix mean | First pair | +0.000000 (0) | -0.000079 (1,056) | -0.000755 (876) | -0.000760 (900) |
| 200 bytes | Last pair | +0.000000 (0) | +0.000456 (1,110) | -0.000351 (930) | -0.001424 (630) |
| 200 bytes | First pair | +0.000000 (0) | +0.000456 (1,110) | -0.000351 (930) | -0.001424 (630) |
| Last 100 | Last pair | +0.000000 (0) | +0.001606 (1,500) | +0.001212 (1,512) | -0.001992 (810) |
| Last 100 | First pair | +0.000000 (0) | +0.001606 (1,500) | +0.001212 (1,512) | -0.001992 (810) |

Each pair appears equally often at each position, explaining why the two control means agree even when their individual schedules differ. The final fit is order-invariant. Below are its mean savings against three previous causal controls.

| Objective | Private validation | Separate | Local |
| --- | ---: | ---: | ---: |
| Prefix mean | -0.005467 | +0.003232 | -0.005371 |
| 200 bytes | -0.007049 | +0.002463 | -0.009205 |
| Last 100 | -0.004746 | -0.002307 | -0.011503 |

## Repeated behavior

A joint rule is the ordered vector of nine fitted masks. A joint path is the corresponding vector of full forecast digests. Per-home counts sum distinct entries within each home.

| Round | Subsets | Masks | Joint rules | Joint paths | Per-home masks | Per-home paths |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 28 | 18 | 28 | 28 | 79 | 77 |
| 2 | 70 | 12 | 47 | 46 | 44 | 41 |
| 3 | 28 | 4 | 21 | 21 | 23 | 23 |
| 4 | 1 | 3 | 1 | 1 | 9 | 9 |

## Computation and interpretation

The [plan](../ORDER.md) followed inspection of the chronological curve. The robustness check requires more than half the schedules to have sustained gains, positive average gains at all three transitions and a positive mean round-four advantage over the newest pair, including every single-home omission. The original gate remains fixed.

All 127 nonempty even subsets use the exact training price grid with wide integer sums. Each of 1,143 destination fits compares 256 rules. The 2,520 schedules and controls use lookup without additional forecast generation. Every comparison uses a common exact grid for the archived binary64 prefix costs. The 25, 100 and 200-byte prices have weights 8, 2 and 1 before division by 600. This calculation used 0.88 CPU seconds and 0.88 elapsed seconds including the public primary audit. No new native steps or observations. Recomputing all schedules requires only the public archive.

[Receipt](order.json) · [Code](../order.py) · [Tests](../../tests/test_merging_order.py)
