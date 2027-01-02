# Would a different order of experience change the learning curve?

The prefix mean **missed the registered robustness criterion**. The original order missed the requirement for three sustained gains. The final fit missed the late control requirement. Each of 2,520 orders adds a pair of historical segments from every donor per round. The order within a pair is immaterial. All four-round fits receive exactly the same evidence. No order can change eligibility or replace the original chronology.

## How many orders improve?

Positive requires three strict gains. Sustained also requires each gain to be at least as large as the preceding one. Endpoint counts a lower loss in round four than in round one. At least original compares that endpoint saving with the observed one, including ties. Brackets give the minimum and maximum count after dropping any one destination from scoring.

| Objective | Positive | Sustained | Endpoint | At least original |
| --- | ---: | ---: | ---: | ---: |
| Prefix mean | 613 [520, 691] | 36 [18, 41] | 1,890 [1,710, 1,980] | 1,260 [360, 2,250] |
| 200 bytes | 758 [528, 780] | 36 [24, 35] | 1,890 [1,710, 1,980] | 360 [180, 2,250] |
| Last 100 | 569 [385, 569] | 19 [11, 31] | 1,800 [1,530, 1,890] | 360 [90, 2,160] |

These are finite sensitivities. The observations overlap across schedules and real time segments may differ systematically. Counts describe the archived segments and fixed queries. They give no independent replication or significance level.

## Raw loss in bits per byte

Prefix mean gives the 25, 100 and 200-byte rates equal weight. Each historical fit sums proposal credits across the eligible segments and sets a symmetric pseudocount of 60 per eight segments. The other two rates isolate the complete query and its final half. Positive gains indicate lower cost. Each bracket here omits one destination.

| Objective | Order | R1 | R2 | R3 | R4 | R1 → R2 | R2 → R3 | R3 → R4 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | Original | 5.060392 | 5.059511 | 5.058919 | 5.057644 | +0.000881 [-0.002717, +0.003861] | +0.000592 [-0.000175, +0.002022] | +0.001275 [+0.000239, +0.002000] |
| Prefix mean | Average | 5.059872 | 5.058405 | 5.057915 | 5.057644 | +0.001467 [+0.001350, +0.001586] | +0.000490 [+0.000455, +0.000530] | +0.000271 [+0.000245, +0.000295] |
| 200 bytes | Original | 4.848474 | 4.844392 | 4.844116 | 4.842185 | +0.004082 [-0.001511, +0.007568] | +0.000275 [-0.000565, +0.001359] | +0.001932 [+0.000437, +0.002737] |
| 200 bytes | Average | 4.844351 | 4.842925 | 4.842447 | 4.842185 | +0.001426 [+0.001293, +0.001564] | +0.000478 [+0.000434, +0.000526] | +0.000262 [+0.000248, +0.000289] |
| Last 100 | Original | 4.896281 | 4.891494 | 4.890544 | 4.888987 | +0.004787 [-0.001585, +0.008348] | +0.000950 [-0.000102, +0.001903] | +0.001556 [-0.000153, +0.002545] |
| Last 100 | Average | 4.891044 | 4.889685 | 4.889237 | 4.888987 | +0.001358 [+0.001247, +0.001526] | +0.000449 [+0.000413, +0.000504] | +0.000249 [+0.000226, +0.000281] |

## Does retaining earlier evidence help?

The two controls retain only the newest two historical segments per donor or keep the first pair throughout. They encounter the same segments and discard data. This is a diagnostic about retained evidence. It cannot establish retention of old capabilities. The number after each mean saving counts strict wins by accumulation out of 2,520 schedules.

| Objective | Against | R1 | R2 | R3 | R4 |
| --- | --- | ---: | ---: | ---: | ---: |
| Prefix mean | Last pair | +0.000000 (0) | +0.001467 (1,746) | +0.001957 (1,818) | +0.002228 (1,890) |
| Prefix mean | First pair | +0.000000 (0) | +0.001467 (1,746) | +0.001957 (1,818) | +0.002228 (1,890) |
| 200 bytes | Last pair | +0.000000 (0) | +0.001426 (1,776) | +0.001904 (1,830) | +0.002167 (1,890) |
| 200 bytes | First pair | +0.000000 (0) | +0.001426 (1,776) | +0.001904 (1,830) | +0.002167 (1,890) |
| Last 100 | Last pair | +0.000000 (0) | +0.001358 (1,602) | +0.001807 (1,710) | +0.002056 (1,800) |
| Last 100 | First pair | +0.000000 (0) | +0.001358 (1,602) | +0.001807 (1,710) | +0.002056 (1,800) |

Each pair appears equally often at each position, explaining why the two control means agree even when their individual schedules differ. The final fit is order-invariant. Below are its mean savings against Direct, private online learning and local history. Local uses one eighth of the final fit’s historical volume.

| Objective | Direct | Online | Local |
| --- | ---: | ---: | ---: |
| Prefix mean | +0.354822 | -0.015191 | -0.144902 |
| 200 bytes | +0.328358 | -0.082763 | -0.175496 |
| Last 100 | +0.268548 | -0.143317 | -0.220082 |

### Last 100 bytes by omitted destination

R4 must improve on Direct, online learning and local history with all destinations present and on every row below.

| Omitted | R4 vs Direct | R4 vs online | R4 vs local |
| --- | ---: | ---: | ---: |
| Speech | +0.274346 | -0.166383 | -0.252978 |
| ECG | +0.286597 | -0.171564 | -0.252294 |
| EEG | +0.325256 | -0.073283 | -0.152864 |
| Weather | +0.219348 | -0.143472 | -0.221732 |
| Microscopy | +0.276115 | -0.147108 | -0.225447 |
| Astronomy | +0.275076 | -0.143470 | -0.225078 |
| Seismogram | +0.290026 | -0.148979 | -0.192876 |
| Satellite | +0.192222 | -0.153800 | -0.235091 |
| Multilingual | +0.277944 | -0.141795 | -0.222382 |

### Without weather as a destination

Omit the recipient on the reserved period and retain original training histories. Gains average over all orders. The final fit is identical across orders.

| Objective | Sustained | R1 → R2 | R2 → R3 | R3 → R4 | R4 vs Direct | R4 vs online | R4 vs local |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | 33 | +0.001555 | +0.000518 | +0.000291 | +0.367716 | -0.029907 | -0.140352 |
| 200 bytes | 29 | +0.001412 | +0.000473 | +0.000264 | +0.312464 | -0.091614 | -0.178259 |
| Last 100 | 31 | +0.001247 | +0.000413 | +0.000234 | +0.219348 | -0.143472 | -0.221732 |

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

The primary receipt includes 1,143 destination fits for 127 even subsets. Every fit uses the same effective volume of eight historical segments. The 2,520 schedules and controls use lookup without additional forecast generation. Every comparison uses a common exact grid for the archived binary64 prefix costs. The 25, 100 and 200-byte prices have weights 8, 2 and 1 before division by 600. This calculation used 6.35 CPU seconds and 6.36 elapsed seconds including the public primary audit. No new native steps or observations. Recomputing all schedules requires only the public archive.

[Receipt](order.json) · [Code](../order.py) · [Tests](../../tests/test_links_order.py)
