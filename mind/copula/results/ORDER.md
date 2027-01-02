# Would a different order of experience change the learning curve?

The prefix mean **missed the registered robustness criterion**. The original order missed the requirement for three sustained gains. The final fit missed the late control requirement. Each of 2,520 orders adds a pair of historical segments from every donor per round. The order within a pair is immaterial. All four-round fits receive exactly the same evidence. No order can change eligibility or replace the original chronology.

## How many orders improve?

Positive requires three strict gains. Sustained also requires each gain to be at least as large as the preceding one. Endpoint counts a lower loss in round four than in round one. At least original compares that endpoint saving with the observed one, including ties. Brackets give the minimum and maximum count after dropping any one destination from scoring.

| Objective | Positive | Sustained | Endpoint | At least original |
| --- | ---: | ---: | ---: | ---: |
| Prefix mean | 312 [291, 361] | 25 [26, 41] | 1,260 [1,260, 1,440] | 1,980 [1,260, 2,430] |
| 200 bytes | 177 [142, 283] | 19 [11, 31] | 1,260 [1,080, 1,440] | 2,160 [1,530, 2,520] |
| Last 100 | 146 [88, 199] | 8 [0, 11] | 540 [450, 990] | 2,340 [1,620, 2,520] |

These are finite sensitivities. The observations overlap across schedules and real time segments may differ systematically. Counts describe the archived segments and fixed queries. They give no independent replication or significance level.

## Raw loss in bits per byte

Prefix mean gives the 25, 100 and 200-byte rates equal weight. Each historical fit sums rank transitions across the eligible segments and rescales to eight segments before balancing. The other two rates isolate the complete query and its final half. Positive gains indicate lower cost. Each bracket here omits one destination.

| Objective | Order | R1 | R2 | R3 | R4 | R1 → R2 | R2 → R3 | R3 → R4 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | Original | 6.088516 | 6.101386 | 6.098091 | 6.096408 | -0.012870 [-0.018592, -0.003473] | +0.003295 [+0.001436, +0.004630] | +0.001682 [+0.000925, +0.002038] |
| Prefix mean | Average | 6.096262 | 6.096026 | 6.096125 | 6.096408 | +0.000236 [-0.000173, +0.001007] | -0.000099 [-0.000270, +0.000324] | -0.000283 [-0.000407, +0.000106] |
| 200 bytes | Original | 6.114113 | 6.133868 | 6.134714 | 6.132169 | -0.019755 [-0.026432, -0.001565] | -0.000846 [-0.002528, +0.000609] | +0.002545 [+0.001339, +0.003595] |
| 200 bytes | Average | 6.128996 | 6.130248 | 6.131183 | 6.132169 | -0.001252 [-0.001891, +0.000368] | -0.000934 [-0.001224, +0.000030] | -0.000987 [-0.001252, +0.000039] |
| Last 100 | Original | 6.240928 | 6.269082 | 6.275567 | 6.273550 | -0.028153 [-0.035948, +0.000678] | -0.006485 [-0.009149, -0.001982] | +0.002017 [+0.000086, +0.003131] |
| Last 100 | Average | 6.265518 | 6.269084 | 6.271395 | 6.273550 | -0.003566 [-0.004981, -0.000911] | -0.002311 [-0.003149, -0.000660] | -0.002155 [-0.002632, -0.000254] |

## Does retaining earlier evidence help?

The two controls retain only the newest two historical segments per donor or keep the first pair throughout. They encounter the same segments and discard data. This is a diagnostic about retained evidence. It cannot establish retention of old capabilities. The number after each mean saving counts strict wins by accumulation out of 2,520 schedules.

| Objective | Against | R1 | R2 | R3 | R4 |
| --- | --- | ---: | ---: | ---: | ---: |
| Prefix mean | Last pair | +0.000000 (0) | +0.000236 (1,338) | +0.000137 (1,368) | -0.000146 (1,260) |
| Prefix mean | First pair | +0.000000 (0) | +0.000236 (1,338) | +0.000137 (1,368) | -0.000146 (1,260) |
| 200 bytes | Last pair | +0.000000 (0) | -0.001252 (1,194) | -0.002186 (1,224) | -0.003173 (1,260) |
| 200 bytes | First pair | +0.000000 (0) | -0.001252 (1,194) | -0.002186 (1,224) | -0.003173 (1,260) |
| Last 100 | Last pair | +0.000000 (0) | -0.003566 (1,008) | -0.005877 (870) | -0.008031 (540) |
| Last 100 | First pair | +0.000000 (0) | -0.003566 (1,008) | -0.005877 (870) | -0.008031 (540) |

Each pair appears equally often at each position, explaining why the two control means agree even when their individual schedules differ. The final fit is order-invariant. Below are its mean savings against independence, private online learning and equal-volume local history.

| Objective | Independence | Online | Local |
| --- | ---: | ---: | ---: |
| Prefix mean | -0.002913 | -0.276181 | -0.346752 |
| 200 bytes | -0.009190 | -0.362390 | -0.377565 |
| Last 100 | -0.022357 | -0.430500 | -0.421906 |

### Last 100 bytes by omitted destination

R4 must improve on independence, online learning and local history with all destinations present and on every row below.

| Omitted | R4 vs independence | R4 vs online | R4 vs local |
| --- | ---: | ---: | ---: |
| Speech | -0.019456 | -0.449087 | -0.463078 |
| ECG | -0.027782 | -0.413860 | -0.397702 |
| EEG | -0.013689 | -0.436652 | -0.430826 |
| Weather | -0.028951 | -0.429538 | -0.438137 |
| Microscopy | -0.016038 | -0.347606 | -0.321599 |
| Astronomy | -0.026893 | -0.489972 | -0.479234 |
| Seismogram | -0.026215 | -0.474607 | -0.471836 |
| Satellite | -0.023598 | -0.357983 | -0.325843 |
| Multilingual | -0.018587 | -0.475192 | -0.468900 |

### Without weather as a destination

Omit the recipient on the reserved period and retain original training histories. Gains average over all orders. The final fit is identical across orders.

| Objective | Sustained | R1 → R2 | R2 → R3 | R3 → R4 | R4 vs independence | R4 vs online | R4 vs local |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | 35 | -0.000114 | -0.000222 | -0.000367 | -0.006826 | -0.277391 | -0.346975 |
| 200 bytes | 27 | -0.001791 | -0.001168 | -0.001159 | -0.014502 | -0.359988 | -0.380776 |
| Last 100 | 7 | -0.004379 | -0.002715 | -0.002477 | -0.028951 | -0.429538 | -0.438137 |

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

The primary receipt includes 1,143 destination fits for 127 even subsets. Every fit uses the same effective volume of eight historical segments. The 2,520 schedules and controls use lookup without additional forecast generation. Every comparison uses a common exact grid for the archived binary64 prefix costs. The 25, 100 and 200-byte prices have weights 8, 2 and 1 before division by 600. This calculation used 5.59 CPU seconds and 5.64 elapsed seconds including the public primary audit. No new native steps or observations. Recomputing all schedules requires only the public archive.

[Receipt](order.json) · [Code](../order.py) · [Tests](../../tests/test_copula_order.py)
