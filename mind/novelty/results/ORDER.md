# Would a different order of experience change the learning curve?

The prefix mean **missed the registered robustness criterion**. The original order missed the requirement for three sustained gains. The final fit missed the late control requirement. Each of 2,520 orders adds a pair of historical segments from every donor per round. The order within a pair is immaterial. All four-round fits receive exactly the same evidence. No order can change eligibility or replace the original chronology.

## How many orders improve?

Positive requires three strict gains. Sustained also requires each gain to be at least as large as the preceding one. Endpoint counts a lower loss in round four than in round one. At least original compares that endpoint saving with the observed one, including ties. Brackets give the minimum and maximum count after dropping any one destination from scoring.

| Objective | Positive | Sustained | Endpoint | At least original |
| --- | ---: | ---: | ---: | ---: |
| Prefix mean | 1,134 [830, 1,374] | 29 [24, 42] | 2,430 [2,250, 2,520] | 2,340 [1,890, 2,520] |
| 200 bytes | 795 [655, 971] | 29 [17, 43] | 2,340 [2,070, 2,430] | 2,340 [1,530, 2,430] |
| Last 100 | 673 [629, 717] | 34 [11, 35] | 1,890 [1,890, 1,980] | 1,890 [1,350, 2,070] |

These are finite sensitivities. The observations overlap across schedules and real time segments may differ systematically. Counts describe the archived segments and fixed queries. They give no independent replication or significance level.

## Raw loss in bits per byte

Prefix mean gives the 25, 100 and 200-byte rates equal weight. Each historical fit sums branch counts across the eligible segments and sets a symmetric pseudocount of one per eight segments. The other two rates isolate the complete query and its final half. Positive gains indicate lower cost. Each bracket here omits one destination.

| Objective | Order | R1 | R2 | R3 | R4 | R1 → R2 | R2 → R3 | R3 → R4 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | Original | 5.718477 | 5.714160 | 5.713496 | 5.715508 | +0.004317 [-0.001195, +0.010473] | +0.000664 [-0.000410, +0.001614] | -0.002012 [-0.003688, +0.001255] |
| Prefix mean | Average | 5.736462 | 5.722305 | 5.717964 | 5.715508 | +0.014157 [+0.009721, +0.015933] | +0.004341 [+0.003086, +0.004902] | +0.002456 [+0.001573, +0.002814] |
| 200 bytes | Original | 5.173873 | 5.168498 | 5.170239 | 5.172210 | +0.005375 [+0.000469, +0.012530] | -0.001741 [-0.003878, +0.000729] | -0.001971 [-0.003490, +0.001214] |
| 200 bytes | Average | 5.197815 | 5.180498 | 5.175160 | 5.172210 | +0.017317 [+0.011735, +0.019453] | +0.005338 [+0.003851, +0.006051] | +0.002950 [+0.002243, +0.003306] |
| Last 100 | Original | 4.708221 | 4.698749 | 4.703813 | 4.704409 | +0.009473 [+0.004651, +0.014814] | -0.005064 [-0.010287, -0.000399] | -0.000596 [-0.002215, +0.002926] |
| Last 100 | Average | 4.732210 | 4.713608 | 4.707698 | 4.704409 | +0.018602 [+0.012515, +0.020913] | +0.005910 [+0.004292, +0.006699] | +0.003289 [+0.002569, +0.003641] |

## Does retaining earlier evidence help?

The two controls retain only the newest two historical segments per donor or keep the first pair throughout. They encounter the same segments and discard data. This is a diagnostic about retained evidence. It cannot establish retention of old capabilities. The number after each mean saving counts strict wins by accumulation out of 2,520 schedules.

| Objective | Against | R1 | R2 | R3 | R4 |
| --- | --- | ---: | ---: | ---: | ---: |
| Prefix mean | Last pair | +0.000000 (0) | +0.014157 (2,322) | +0.018498 (2,334) | +0.020954 (2,430) |
| Prefix mean | First pair | +0.000000 (0) | +0.014157 (2,322) | +0.018498 (2,334) | +0.020954 (2,430) |
| 200 bytes | Last pair | +0.000000 (0) | +0.017317 (2,106) | +0.022655 (2,220) | +0.025605 (2,340) |
| 200 bytes | First pair | +0.000000 (0) | +0.017317 (2,106) | +0.022655 (2,220) | +0.025605 (2,340) |
| Last 100 | Last pair | +0.000000 (0) | +0.018602 (1,860) | +0.024512 (1,944) | +0.027801 (1,890) |
| Last 100 | First pair | +0.000000 (0) | +0.018602 (1,860) | +0.024512 (1,944) | +0.027801 (1,890) |

Each pair appears equally often at each position, explaining why the two control means agree even when their individual schedules differ. The final fit is order-invariant. Below are its mean savings against Prefix, private online learning and equal-volume local history.

| Objective | Prefix | Online | Local |
| --- | ---: | ---: | ---: |
| Prefix mean | +0.160339 | -0.112361 | -0.207335 |
| 200 bytes | +0.293468 | -0.177253 | -0.238502 |
| Last 100 | +0.353417 | -0.281423 | -0.277381 |

### Last 100 bytes by omitted destination

R4 must improve on Prefix, online learning and local history with all destinations present and on every row below.

| Omitted | R4 vs Prefix | R4 vs online | R4 vs local |
| --- | ---: | ---: | ---: |
| Speech | +0.402265 | -0.316290 | -0.337624 |
| ECG | +0.424805 | -0.306773 | -0.308572 |
| EEG | +0.370677 | -0.285026 | -0.262141 |
| Weather | +0.226934 | -0.273574 | -0.242012 |
| Microscopy | +0.441621 | -0.244211 | -0.226837 |
| Astronomy | +0.403958 | -0.271157 | -0.286390 |
| Seismogram | +0.398488 | -0.313622 | -0.306620 |
| Satellite | +0.235604 | -0.241819 | -0.218691 |
| Multilingual | +0.276398 | -0.280336 | -0.307540 |

### Without weather as a destination

Omit the recipient on the reserved period and retain original training histories. Gains average over all orders. The final fit is identical across orders.

| Objective | Sustained | R1 → R2 | R2 → R3 | R3 → R4 | R4 vs Prefix | R4 vs online | R4 vs local |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | 33 | +0.013632 | +0.004162 | +0.002628 | +0.082268 | -0.115304 | -0.187486 |
| 200 bytes | 38 | +0.016854 | +0.005120 | +0.003044 | +0.180900 | -0.178979 | -0.217076 |
| Last 100 | 23 | +0.017753 | +0.005539 | +0.003267 | +0.226934 | -0.273574 | -0.242012 |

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

The primary receipt includes 1,143 destination fits for 127 even subsets. Every fit uses the same effective volume of eight historical segments. The 2,520 schedules and controls use lookup without additional forecast generation. Every comparison uses a common exact grid for the archived binary64 prefix costs. The 25, 100 and 200-byte prices have weights 8, 2 and 1 before division by 600. This calculation used 4.66 CPU seconds and 4.68 elapsed seconds including the public primary audit. No new native steps or observations. Recomputing all schedules requires only the public archive.

[Receipt](order.json) · [Code](../order.py) · [Tests](../../tests/test_novelty_order.py)
