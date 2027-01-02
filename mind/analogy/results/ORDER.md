# Would a different order of experience change the learning curve?

The prefix mean **missed the registered robustness criterion**. The original order missed the requirement for three sustained gains. The final fit missed the late control requirement. The paired foreign fit missed the same requirement. Each of 2,520 orders adds a pair of historical segments from every donor per round. The order within a pair is immaterial. All four-round fits receive exactly the same evidence. No order can change eligibility or replace the original chronology.

## How many orders improve?

Positive requires three strict gains. Sustained also requires each gain to be at least as large as the preceding one. Endpoint counts a lower loss in round four than in round one. At least original compares that endpoint saving with the observed one, including ties. Brackets give the minimum and maximum count after dropping any one destination from scoring.

| Objective | Positive | Sustained | Endpoint | At least original |
| --- | ---: | ---: | ---: | ---: |
| Prefix mean | 678 [615, 754] | 56 [32, 88] | 2,160 [1,980, 2,250] | 2,520 [2,340, 2,520] |
| 200 bytes | 915 [735, 1,139] | 71 [50, 87] | 2,340 [2,070, 2,430] | 2,520 [2,520, 2,520] |
| Last 100 | 888 [675, 1,177] | 62 [43, 74] | 2,340 [2,160, 2,430] | 2,520 [2,340, 2,520] |

These are finite sensitivities. The observations overlap across schedules and real time segments may differ systematically. Counts describe the archived segments and fixed queries. They give no independent replication or significance level.

## Raw loss in bits per byte

Prefix mean gives the 25, 100 and 200-byte rates equal weight. Each historical fit pools hits and exposures across the eligible segments. Each eight segments add half an observation per cell to smooth the ratio. The other two rates isolate the complete query and its final half. Positive gains indicate lower cost. Each bracket here omits one destination.

| Objective | Order | R1 | R2 | R3 | R4 | R1 → R2 | R2 → R3 | R3 → R4 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | Original | 5.323930 | 5.333167 | 5.334116 | 5.333812 | -0.009237 [-0.012015, -0.006005] | -0.000949 [-0.003424, +0.000879] | +0.000304 [-0.000719, +0.001384] |
| Prefix mean | Average | 5.342447 | 5.336615 | 5.334750 | 5.333812 | +0.005832 [+0.005185, +0.006392] | +0.001865 [+0.001661, +0.002043] | +0.000938 [+0.000835, +0.001027] |
| 200 bytes | Original | 4.872326 | 4.876390 | 4.877043 | 4.878671 | -0.004064 [-0.006084, -0.000872] | -0.000653 [-0.003150, +0.000906] | -0.001628 [-0.003240, -0.000630] |
| 200 bytes | Average | 4.888614 | 4.881970 | 4.879787 | 4.878671 | +0.006643 [+0.006149, +0.007271] | +0.002183 [+0.002066, +0.002389] | +0.001116 [+0.001061, +0.001221] |
| Last 100 | Original | 4.771007 | 4.770106 | 4.771720 | 4.774675 | +0.000902 [-0.003482, +0.003860] | -0.001614 [-0.004684, -0.000294] | -0.002955 [-0.005208, -0.001426] |
| Last 100 | Average | 4.784825 | 4.778165 | 4.775887 | 4.774675 | +0.006660 [+0.005897, +0.007377] | +0.002278 [+0.002038, +0.002480] | +0.001212 [+0.001103, +0.001320] |

## Does retaining earlier evidence help?

The two controls retain only the newest two historical segments per donor or keep the first pair throughout. They encounter the same segments and discard data. This is a diagnostic about retained evidence. It cannot establish retention of old capabilities. The number after each mean saving counts strict wins by accumulation out of 2,520 schedules.

| Objective | Against | R1 | R2 | R3 | R4 |
| --- | --- | ---: | ---: | ---: | ---: |
| Prefix mean | Last pair | +0.000000 (0) | +0.005832 (1,992) | +0.007697 (2,082) | +0.008635 (2,160) |
| Prefix mean | First pair | +0.000000 (0) | +0.005832 (1,992) | +0.007697 (2,082) | +0.008635 (2,160) |
| 200 bytes | Last pair | +0.000000 (0) | +0.006643 (2,280) | +0.008826 (2,334) | +0.009943 (2,340) |
| 200 bytes | First pair | +0.000000 (0) | +0.006643 (2,280) | +0.008826 (2,334) | +0.009943 (2,340) |
| Last 100 | Last pair | +0.000000 (0) | +0.006660 (2,250) | +0.008938 (2,310) | +0.010150 (2,340) |
| Last 100 | First pair | +0.000000 (0) | +0.006660 (2,250) | +0.008938 (2,310) | +0.010150 (2,340) |

Each pair appears equally often at each position, explaining why the two control means agree even when their individual schedules differ. The final fit is order-invariant. Below are its mean savings against private online fitting, local history, no correction and removing context matching. The last intervention pools the final fit’s counts over the nearest origin distance before smoothing. Local uses one eighth of the final fit’s historical volume.

| Objective | Online | Local | Neutral | No match |
| --- | ---: | ---: | ---: | ---: |
| Prefix mean | -0.052011 | -0.175767 | +0.088959 | -0.008768 |
| 200 bytes | -0.078165 | -0.148824 | +0.107516 | -0.004489 |
| Last 100 | -0.113531 | -0.145491 | +0.093591 | +0.000868 |

### Last 100 bytes by omitted destination

R4 must improve on all four controls with all destinations present and on every row below. The paired test uses the [16 single-panel fits](RESULTS.md#standalone-adaptation-over-disjoint-windows) and their own match removals, requiring positive mean savings overall and after each omission.

| Omitted | R4 vs online | R4 vs local | R4 vs neutral | R4 vs no match |
| --- | ---: | ---: | ---: | ---: |
| Speech | -0.128748 | -0.160483 | +0.101650 | +0.001725 |
| ECG | -0.133649 | -0.172483 | +0.074212 | +0.000318 |
| EEG | -0.135240 | -0.161577 | +0.078603 | +0.003036 |
| Weather | -0.127059 | -0.156702 | +0.102959 | +0.001341 |
| Microscopy | -0.037092 | -0.067743 | +0.082651 | -0.000068 |
| Astronomy | -0.131885 | -0.167210 | +0.086786 | +0.001969 |
| Seismogram | -0.077653 | -0.111205 | +0.144683 | +0.007069 |
| Satellite | -0.138203 | -0.170280 | +0.084332 | -0.003273 |
| Multilingual | -0.112247 | -0.141733 | +0.086447 | -0.004305 |

The paired figures below average over 16 seeds. The row labelled None includes all nine destinations.

| Omitted | Paired vs online | Paired vs local | Paired vs neutral | Paired vs no match |
| --- | ---: | ---: | ---: | ---: |
| None | -0.136391 | -0.168351 | +0.070731 | -0.006424 |
| Speech | -0.153645 | -0.185380 | +0.076753 | -0.006332 |
| ECG | -0.154409 | -0.193243 | +0.053451 | -0.007589 |
| EEG | -0.157085 | -0.183422 | +0.056758 | -0.003401 |
| Weather | -0.150421 | -0.180064 | +0.079597 | -0.006391 |
| Microscopy | -0.061293 | -0.091944 | +0.058450 | -0.008264 |
| Astronomy | -0.155509 | -0.190834 | +0.063162 | -0.004830 |
| Seismogram | -0.103099 | -0.136652 | +0.119236 | -0.001133 |
| Satellite | -0.158327 | -0.190403 | +0.064208 | -0.009156 |
| Multilingual | -0.133733 | -0.163219 | +0.064961 | -0.010724 |

### Without weather as a destination

Omit the recipient on the reserved period and retain original training histories. Gains average over all orders. The final fit is identical across orders.

| Objective | Sustained | R1 → R2 | R2 → R3 | R3 → R4 | R4 vs online | R4 vs local | R4 vs neutral | R4 vs no match |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | 49 | +0.006127 | +0.001959 | +0.000988 | -0.067451 | -0.195696 | +0.094490 | -0.011195 |
| 200 bytes | 74 | +0.006882 | +0.002266 | +0.001162 | -0.090249 | -0.163377 | +0.116092 | -0.004431 |
| Last 100 | 67 | +0.006798 | +0.002335 | +0.001250 | -0.127059 | -0.156702 | +0.102959 | +0.001341 |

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

The primary receipt includes 1,143 destination fits for 127 even subsets. Every fit uses the same effective volume of eight historical segments. The 2,520 schedules and controls use lookup without additional forecast generation. Every comparison uses a common exact grid for the archived binary64 prefix costs. The 25, 100 and 200-byte prices have weights 8, 2 and 1 before division by 600. This calculation used 7.68 CPU seconds and 7.68 elapsed seconds including the public primary audit. No new native steps or observations. Recomputing all schedules requires only the public archive.

[Receipt](order.json) · [Code](../order.py) · [Tests](../../tests/test_analogy_order.py)
