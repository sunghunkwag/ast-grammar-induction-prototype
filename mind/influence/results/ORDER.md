# Would a different order of experience change the learning curve?

The prefix mean **missed the registered robustness criterion**. The original order missed the requirement for three sustained gains. The final fit missed the late control requirement. Each of 2,520 orders adds a pair of historical segments from every donor per round. The order within a pair is immaterial. All four-round fits receive exactly the same evidence. No order can change eligibility or replace the original chronology.

## How many orders improve?

Positive requires three strict gains. Sustained also requires each gain to be at least as large as the preceding one. Endpoint counts a lower loss in round four than in round one. At least original compares that endpoint saving with the observed one, including ties. Brackets give the minimum and maximum count after dropping any one destination from scoring.

| Objective | Positive | Sustained | Endpoint | At least original |
| --- | ---: | ---: | ---: | ---: |
| Prefix mean | 1,158 [924, 1,481] | 55 [42, 60] | 2,340 [2,160, 2,520] | 1,170 [540, 1,350] |
| 200 bytes | 1,427 [919, 1,647] | 31 [18, 60] | 2,430 [2,160, 2,520] | 1,350 [1,170, 1,530] |
| Last 100 | 1,369 [746, 1,533] | 38 [26, 49] | 2,520 [1,980, 2,520] | 1,620 [1,170, 2,250] |

These are finite sensitivities. The observations overlap across schedules and real time segments may differ systematically. Counts describe the archived segments and fixed queries. They give no independent replication or significance level.

## Raw loss in bits per byte

Prefix mean gives the 25, 100 and 200-byte rates equal weight. Each historical fit takes one damped Newton step and projects before quantization. The other two rates isolate the complete query and its final half. Positive gains indicate lower cost. Each bracket here omits one destination.

| Objective | Order | R1 | R2 | R3 | R4 | R1 → R2 | R2 → R3 | R3 → R4 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | Original | 5.368522 | 5.359633 | 5.346908 | 5.348110 | +0.008889 [+0.006170, +0.011816] | +0.012725 [+0.010902, +0.014321] | -0.001202 [-0.001907, +0.000654] |
| Prefix mean | Average | 5.364295 | 5.353567 | 5.349873 | 5.348110 | +0.010729 [+0.008953, +0.011989] | +0.003693 [+0.003156, +0.004136] | +0.001763 [+0.001462, +0.001974] |
| 200 bytes | Original | 4.996411 | 4.991764 | 4.981308 | 4.982126 | +0.004647 [+0.002200, +0.007110] | +0.010457 [+0.008462, +0.011665] | -0.000818 [-0.002035, +0.001155] |
| 200 bytes | Average | 4.996471 | 4.986857 | 4.983633 | 4.982126 | +0.009614 [+0.007283, +0.010650] | +0.003223 [+0.002669, +0.003567] | +0.001507 [+0.001187, +0.001664] |
| Last 100 | Original | 4.901430 | 4.900205 | 4.891679 | 4.891916 | +0.001225 [-0.000940, +0.002621] | +0.008526 [+0.006579, +0.011298] | -0.000237 [-0.001576, +0.002145] |
| Last 100 | Average | 4.904170 | 4.896014 | 4.893222 | 4.891916 | +0.008157 [+0.006243, +0.009385] | +0.002792 [+0.002015, +0.003216] | +0.001306 [+0.000875, +0.001495] |

## Does retaining earlier evidence help?

The two controls retain only the newest two historical segments per donor or keep the first pair throughout. They encounter the same segments and discard data. This is a diagnostic about retained evidence. It cannot establish retention of old capabilities. The number after each mean saving counts strict wins by accumulation out of 2,520 schedules.

| Objective | Against | R1 | R2 | R3 | R4 |
| --- | --- | ---: | ---: | ---: | ---: |
| Prefix mean | Last pair | +0.000000 (0) | +0.010729 (2,262) | +0.014422 (2,292) | +0.016185 (2,340) |
| Prefix mean | First pair | +0.000000 (0) | +0.010729 (2,262) | +0.014422 (2,292) | +0.016185 (2,340) |
| 200 bytes | Last pair | +0.000000 (0) | +0.009614 (2,424) | +0.012838 (2,442) | +0.014345 (2,430) |
| 200 bytes | First pair | +0.000000 (0) | +0.009614 (2,424) | +0.012838 (2,442) | +0.014345 (2,430) |
| Last 100 | Last pair | +0.000000 (0) | +0.008157 (2,430) | +0.010948 (2,490) | +0.012254 (2,520) |
| Last 100 | First pair | +0.000000 (0) | +0.008157 (2,430) | +0.010948 (2,490) | +0.012254 (2,520) |

Each pair appears equally often at each position, explaining why the two control means agree even when their individual schedules differ. The final fit is order-invariant. Below are its mean savings against three causal controls.

| Objective | Private baseline | Online matrix | Local matrix |
| --- | ---: | ---: | ---: |
| Prefix mean | +0.115408 | +0.051074 | -0.034799 |
| 200 bytes | +0.105240 | +0.029348 | -0.025442 |
| Last 100 | +0.088812 | +0.007775 | -0.029236 |

### Last 100 bytes by omitted destination

R4 must improve on the private baseline, online updates and local fitting with all destinations present and on every row below.

| Omitted | R4 vs private baseline | R4 vs online matrix | R4 vs local matrix |
| --- | ---: | ---: | ---: |
| Speech | +0.087763 | +0.007151 | -0.031147 |
| ECG | +0.092640 | +0.006666 | -0.030420 |
| EEG | +0.059366 | +0.002582 | -0.031770 |
| Weather | +0.103434 | +0.013982 | -0.029847 |
| Microscopy | +0.091806 | +0.003637 | -0.029336 |
| Astronomy | +0.092861 | +0.005203 | -0.030601 |
| Seismogram | +0.105195 | +0.012485 | -0.029616 |
| Satellite | +0.067836 | +0.003853 | -0.017394 |
| Multilingual | +0.098407 | +0.014419 | -0.032991 |

### Without weather as a destination

Omit the recipient on the reserved period and retain original training histories. Gains average over all orders. The final fit is identical across orders.

| Objective | Sustained | R1 → R2 | R2 → R3 | R3 → R4 | R4 vs private | R4 vs online | R4 vs local |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | 52 | +0.011279 | +0.003853 | +0.001833 | +0.124410 | +0.058647 | -0.026694 |
| 200 bytes | 27 | +0.010528 | +0.003515 | +0.001634 | +0.117514 | +0.036311 | -0.022964 |
| Last 100 | 37 | +0.009385 | +0.003216 | +0.001495 | +0.103434 | +0.013982 | -0.029847 |

## Repeated behavior

A joint rule is the ordered vector of nine fitted matrices. A joint path is the corresponding vector of full forecast digests. Per-home counts sum distinct entries within each home.

| Round | Subsets | Matrices | Joint rules | Joint paths | Per-home matrices | Per-home paths |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 28 | 252 | 28 | 28 | 252 | 252 |
| 2 | 70 | 630 | 70 | 70 | 630 | 630 |
| 3 | 28 | 252 | 28 | 28 | 252 | 252 |
| 4 | 1 | 9 | 1 | 1 | 9 | 9 |

## Computation and interpretation

The [screen](../SCREEN.md) adopts the [original schedules](../../merging/ORDER.md). The robustness check requires more than half the schedules to have sustained gains, positive average gains at all three transitions and a positive mean round-four advantage over the newest pair, including every single-home omission. The original gate remains fixed.

The primary receipt includes 1,143 destination fits for 127 even subsets. Every fit aggregates fragments in fixed donor and segment order. The 2,520 schedules and controls use lookup without additional forecast generation. Every comparison uses a common exact grid for the archived binary64 prefix costs. The 25, 100 and 200-byte prices have weights 8, 2 and 1 before division by 600. This calculation used 4.99 CPU seconds and 5.01 elapsed seconds including the public primary audit. No new native steps or observations. Recomputing all schedules requires only the public archive.

[Receipt](order.json) · [Code](../order.py) · [Tests](../../tests/test_influence_order.py)
