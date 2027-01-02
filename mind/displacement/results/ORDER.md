# Would a different order of experience change the learning curve?

The prefix mean **missed the registered robustness criterion**. The original order missed the requirement for three sustained gains. The final fit missed the late control requirement. Each of 2,520 orders adds a pair of historical segments from every donor per round. The order within a pair is immaterial. All four-round fits receive exactly the same evidence. No order can change eligibility or replace the original chronology.

## How many orders improve?

Positive requires three strict gains. Sustained also requires each gain to be at least as large as the preceding one. Endpoint counts a lower loss in round four than in round one. At least original compares that endpoint saving with the observed one, including ties. Brackets give the minimum and maximum count after dropping any one destination from scoring.

| Objective | Positive | Sustained | Endpoint | At least original |
| --- | ---: | ---: | ---: | ---: |
| Prefix mean | 0 [0, 0] | 0 [0, 0] | 0 [0, 0] | 2,430 [1,890, 2,430] |
| 200 bytes | 0 [0, 0] | 0 [0, 0] | 0 [0, 0] | 2,520 [2,160, 2,520] |
| Last 100 | 0 [0, 0] | 0 [0, 0] | 0 [0, 0] | 2,520 [2,340, 2,520] |

These are finite sensitivities. The observations overlap across schedules and real time segments may differ systematically. Counts describe the archived segments and fixed queries. They give no independent replication or significance level.

## Raw loss in bits per byte

Prefix mean gives the 25, 100 and 200-byte rates equal weight. Each historical fit sums band counts across the eligible segments. The other two rates isolate the complete query and its final half. Positive gains indicate lower cost. Each bracket here omits one destination.

| Objective | Order | R1 | R2 | R3 | R4 | R1 → R2 | R2 → R3 | R3 → R4 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | Original | 5.764491 | 5.846606 | 5.886497 | 5.923732 | -0.082115 [-0.099459, -0.058905] | -0.039891 [-0.047780, -0.027136] | -0.037235 [-0.045634, -0.028101] |
| Prefix mean | Average | 5.811878 | 5.863720 | 5.897859 | 5.923732 | -0.051842 [-0.065525, -0.028449] | -0.034138 [-0.040834, -0.019523] | -0.025873 [-0.030300, -0.015347] |
| 200 bytes | Original | 5.450084 | 5.544521 | 5.599584 | 5.638171 | -0.094436 [-0.112018, -0.071450] | -0.055063 [-0.066021, -0.039707] | -0.038587 [-0.047692, -0.026318] |
| 200 bytes | Average | 5.511125 | 5.568651 | 5.607734 | 5.638171 | -0.057526 [-0.071731, -0.032650] | -0.039084 [-0.046352, -0.023372] | -0.030437 [-0.035417, -0.018845] |
| Last 100 | Original | 5.216265 | 5.317639 | 5.379414 | 5.416974 | -0.101375 [-0.118229, -0.075721] | -0.061775 [-0.074713, -0.043903] | -0.037560 [-0.048009, -0.025336] |
| Last 100 | Average | 5.285114 | 5.343657 | 5.384517 | 5.416974 | -0.058543 [-0.072916, -0.031017] | -0.040861 [-0.048370, -0.023283] | -0.032457 [-0.037700, -0.019348] |

## Does retaining earlier evidence help?

The two controls retain only the newest two historical segments per donor or keep the first pair throughout. They encounter the same segments and discard data. This is a diagnostic about retained evidence. It cannot establish retention of old capabilities. The number after each mean saving counts strict wins by accumulation out of 2,520 schedules.

| Objective | Against | R1 | R2 | R3 | R4 |
| --- | --- | ---: | ---: | ---: | ---: |
| Prefix mean | Last pair | +0.000000 (0) | -0.051842 (30) | -0.085981 (0) | -0.111853 (0) |
| Prefix mean | First pair | +0.000000 (0) | -0.051842 (30) | -0.085981 (0) | -0.111853 (0) |
| 200 bytes | Last pair | +0.000000 (0) | -0.057526 (24) | -0.096609 (0) | -0.127046 (0) |
| 200 bytes | First pair | +0.000000 (0) | -0.057526 (24) | -0.096609 (0) | -0.127046 (0) |
| Last 100 | Last pair | +0.000000 (0) | -0.058543 (36) | -0.099403 (0) | -0.131860 (0) |
| Last 100 | First pair | +0.000000 (0) | -0.058543 (36) | -0.099403 (0) | -0.131860 (0) |

Each pair appears equally often at each position, explaining why the two control means agree even when their individual schedules differ. The final fit is order-invariant. Below are its mean savings against online counts, local history and the marginal law trained on the same 64 donor segments as R4.

| Objective | Online | Local | Full marginal |
| --- | ---: | ---: | ---: |
| Prefix mean | -0.565835 | -0.523165 | +0.621155 |
| 200 bytes | -0.715236 | -0.531086 | +0.675982 |
| Last 100 | -0.822786 | -0.525387 | +0.713937 |

### Last 100 bytes by omitted destination

R4 must improve on online counts, local history and the full marginal law with all destinations present and on every row below.

| Omitted | R4 vs online | R4 vs local | R4 vs full marginal |
| --- | ---: | ---: | ---: |
| Speech | -0.700892 | -0.459193 | +0.666543 |
| ECG | -0.763419 | -0.526880 | +0.704268 |
| EEG | -0.713805 | -0.450079 | +0.686973 |
| Weather | -0.925763 | -0.580153 | +0.743082 |
| Microscopy | -0.797504 | -0.461595 | +0.555917 |
| Astronomy | -0.808753 | -0.465782 | +0.773236 |
| Seismogram | -0.928291 | -0.586597 | +0.802158 |
| Satellite | -0.953595 | -0.564982 | +0.664472 |
| Multilingual | -0.813052 | -0.633221 | +0.828781 |

### Without weather as a destination

Omit the recipient on the reserved period and retain original training histories. Gains average over all orders. The final fit is identical across orders.

| Objective | Sustained | R1 → R2 | R2 → R3 | R3 → R4 | R4 vs online | R4 vs local | R4 vs full marginal |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | 0 | -0.060155 | -0.039503 | -0.030163 | -0.664932 | -0.570627 | +0.636656 |
| 200 bytes | 0 | -0.066770 | -0.045036 | -0.035134 | -0.815963 | -0.584576 | +0.697267 |
| Last 100 | 0 | -0.068351 | -0.046718 | -0.036868 | -0.925763 | -0.580153 | +0.743082 |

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

The primary receipt includes 1,143 destination fits for 127 even subsets. Every fit aggregates fragments in fixed donor and segment order. The 2,520 schedules and controls use lookup without additional forecast generation. Every comparison uses a common exact grid for the archived binary64 prefix costs. The 25, 100 and 200-byte prices have weights 8, 2 and 1 before division by 600. This calculation used 4.38 CPU seconds and 4.40 elapsed seconds including the public primary audit. No new native steps or observations. Recomputing all schedules requires only the public archive.

[Receipt](order.json) · [Code](../order.py) · [Tests](../../tests/test_displacement_order.py)
