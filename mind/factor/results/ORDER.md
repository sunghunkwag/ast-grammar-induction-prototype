# Does the order of experience change how Factor learns?

Factor **missed the joint requirement** against all eight controls. Each check requires strictly positive savings against every control both overall and after omitting each destination.

| Historical fit | First 25 bytes | Last 100 bytes |
| --- | --- | --- |
| Paired | missed | missed |
| Final | missed | missed |

The mean prefix loss **missed the registered robustness criterion**. The original order missed the requirement for three sustained gains. Each of 2,520 orders adds a pair of historical segments from every donor per round. The order within a pair is immaterial. All four-round fits receive exactly the same evidence. No order can change eligibility or replace the original chronology.

## How many orders improve?

Positive requires three strict gains. Sustained also requires each gain to be at least as large as the preceding one. Endpoint counts a lower loss in round four than in round one. At least original compares that endpoint saving with the observed one, including ties. Brackets give the minimum and maximum count after dropping any one destination from scoring.

| Objective | Positive | Sustained | Endpoint | At least original |
| --- | ---: | ---: | ---: | ---: |
| Prefix mean | 214 [112, 282] | 22 [8, 32] | 1,350 [1,170, 1,530] | 1,530 [1,170, 1,890] |
| 200 bytes | 199 [82, 681] | 3 [1, 30] | 810 [810, 1,800] | 990 [990, 1,800] |
| Last 100 | 29 [1, 126] | 4 [0, 5] | 810 [630, 990] | 1,080 [1,080, 1,800] |
| First 25 | 126 [44, 320] | 22 [14, 50] | 1,440 [1,080, 1,530] | 1,890 [1,350, 2,160] |

These are finite sensitivities. The observations overlap across schedules and real time segments may differ systematically. Counts describe the archived segments and fixed queries. They give no independent replication or significance level.

## Raw loss in bits per byte

Prefix mean gives the 25, 100 and 200-byte rates equal weight. Each historical fit pools conditional costs from closed training groups. Factor transfers the best acyclic graphs for widths 2 through 8 and leaves observation counts private. The other rates isolate the complete query, its final half and its first 25 bytes. Positive gains indicate lower cost. Brackets span the nine single-destination omissions.

| Objective | Order | R1 | R2 | R3 | R4 | R1 → R2 | R2 → R3 | R3 → R4 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | Original | 6.386795 | 6.377209 | 6.391820 | 6.389242 | +0.009586 [+0.005684, +0.012144] | -0.014610 [-0.017716, -0.008198] | +0.002577 [-0.001905, +0.004445] |
| Prefix mean | Average | 6.393354 | 6.392978 | 6.394650 | 6.389242 | +0.000376 [-0.005390, +0.003083] | -0.001672 [-0.002520, -0.000898] | +0.005408 [+0.001223, +0.006243] |
| 200 bytes | Original | 6.346006 | 6.348476 | 6.347477 | 6.347994 | -0.002471 [-0.005623, +0.001458] | +0.000999 [-0.002745, +0.008027] | -0.000517 [-0.000582, +0.000000] |
| 200 bytes | Average | 6.347747 | 6.347184 | 6.348394 | 6.347994 | +0.000563 [-0.003072, +0.003343] | -0.001210 [-0.002285, +0.001277] | +0.000400 [-0.002228, +0.002133] |
| Last 100 | Original | 6.152846 | 6.158014 | 6.164558 | 6.167875 | -0.005168 [-0.009621, -0.000247] | -0.006544 [-0.009591, +0.003042] | -0.003318 [-0.003733, -0.000029] |
| Last 100 | Average | 6.159020 | 6.160046 | 6.163886 | 6.167875 | -0.001026 [-0.003395, +0.003338] | -0.003841 [-0.004919, +0.000261] | -0.003989 [-0.006519, -0.001695] |
| First 25 | Original | 6.275215 | 6.244212 | 6.297584 | 6.291620 | +0.031003 [+0.019939, +0.036080] | -0.053372 [-0.060042, -0.038902] | +0.005964 [-0.007701, +0.011482] |
| First 25 | Average | 6.295839 | 6.297427 | 6.302653 | 6.291620 | -0.001587 [-0.010350, +0.001314] | -0.005226 [-0.008079, -0.001049] | +0.011033 [+0.003834, +0.015592] |

## Does retaining earlier evidence help?

The two controls retain only the newest two historical segments per donor or keep the first pair throughout. They encounter the same segments and discard data. This is a diagnostic about retained evidence. It cannot establish retention of old capabilities. The number after each mean saving counts strict wins by accumulation out of 2,520 schedules.

| Objective | Against | R1 | R2 | R3 | R4 |
| --- | --- | ---: | ---: | ---: | ---: |
| Prefix mean | Last pair | +0.000000 (0) | +0.000376 (1,152) | -0.001296 (1,074) | +0.004111 (1,350) |
| Prefix mean | First pair | +0.000000 (0) | +0.000376 (1,152) | -0.001296 (1,074) | +0.004111 (1,350) |
| 200 bytes | Last pair | +0.000000 (0) | +0.000563 (1,044) | -0.000647 (864) | -0.000247 (810) |
| 200 bytes | First pair | +0.000000 (0) | +0.000563 (1,044) | -0.000647 (864) | -0.000247 (810) |
| Last 100 | Last pair | +0.000000 (0) | -0.001026 (978) | -0.004867 (822) | -0.008856 (810) |
| Last 100 | First pair | +0.000000 (0) | -0.001026 (978) | -0.004867 (822) | -0.008856 (810) |
| First 25 | Last pair | +0.000000 (0) | -0.001587 (1,170) | -0.006814 (1,044) | +0.004219 (1,440) |
| First 25 | First pair | +0.000000 (0) | -0.001587 (1,170) | -0.006814 (1,044) | +0.004219 (1,440) |

Every pair appears equally often at each position, explaining why the two control means agree even when their individual schedules differ. The final fit is order-invariant. The following table gives the savings of the final Factor fit against eight controls, in bits per byte. Local uses eight recipient segments. Replay refits on disclosed prefixes. Independent has no parents. Blend mixes five private alternatives. Axis uses four recent changes as its memory address in [Horizon](../../horizon/SCREEN.md). Shuffle relabels the nodes. Ordered restricts parents to earlier positions. Forest permits at most one parent per position. The final Factor, Shuffle, Ordered and Forest fits each use 64 donor segments.

| Objective | Local | Replay | Independent | Blend | Axis | Shuffle | Ordered | Forest |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | -0.068327 | +0.101044 | +0.251193 | -0.131969 | -0.792183 | +0.152049 | +0.001568 | -0.000634 |
| 200 bytes | -0.084918 | -0.048802 | +0.214765 | -0.132455 | -1.033812 | +0.095147 | -0.000871 | -0.002263 |
| Last 100 | -0.082756 | -0.174713 | +0.220701 | -0.148548 | -1.201602 | +0.072490 | -0.000135 | -0.000102 |
| First 25 | -0.032981 | +0.274826 | +0.329984 | -0.147089 | -0.476712 | +0.243195 | +0.007183 | +0.004784 |

### Controls by omitted destination

Both fits must save bits against every control overall and after omitting each destination in turn, in both windows. Each paired fit uses one segment per donor. Its savings average over 16 seeds corresponding to eight panels used twice. The final fit is fixed across schedules. The row labelled None includes all nine destinations. Each entry gives a saving in bits per byte.

#### First 25 bytes

| Omitted | R4 vs local | R4 vs replay | R4 vs independent | R4 vs blend | R4 vs axis | R4 vs shuffle | R4 vs ordered | R4 vs forest |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| None | -0.032981 | +0.274826 | +0.329984 | -0.147089 | -0.476712 | +0.243195 | +0.007183 | +0.004784 |
| Speech | -0.031063 | +0.315223 | +0.377273 | -0.155584 | -0.441917 | +0.273683 | +0.008086 | +0.005397 |
| ECG | -0.026984 | +0.118225 | +0.137858 | -0.153538 | -0.370570 | +0.197156 | +0.008082 | -0.002481 |
| EEG | -0.037093 | +0.302328 | +0.352940 | -0.166736 | -0.523989 | +0.275064 | +0.009553 | +0.005379 |
| Weather | -0.038828 | +0.317305 | +0.379358 | -0.129840 | -0.278872 | +0.271883 | +0.006347 | +0.005381 |
| Microscopy | +0.043432 | +0.214167 | +0.276219 | -0.090679 | -0.556893 | +0.198576 | +0.010207 | +0.008304 |
| Astronomy | -0.041382 | +0.261311 | +0.323363 | -0.160052 | -0.542288 | +0.169855 | +0.008082 | +0.005382 |
| Seismogram | -0.036780 | +0.305734 | +0.365544 | -0.144415 | -0.558502 | +0.272534 | +0.007076 | +0.005388 |
| Satellite | -0.044477 | +0.329479 | +0.391532 | -0.151375 | -0.551204 | +0.276955 | +0.008080 | +0.004921 |
| Multilingual | -0.083656 | +0.309664 | +0.365765 | -0.171584 | -0.466177 | +0.253051 | -0.000862 | +0.005381 |

| Omitted | Paired vs local | Paired vs replay | Paired vs independent | Paired vs blend | Paired vs axis | Paired vs shuffle | Paired vs ordered | Paired vs forest |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| None | -0.017924 | +0.289884 | +0.345041 | -0.132032 | -0.461655 | +0.232754 | +0.010377 | +0.059364 |
| Speech | -0.014183 | +0.332103 | +0.394153 | -0.138704 | -0.425037 | +0.261848 | +0.011633 | +0.066791 |
| ECG | -0.037557 | +0.107652 | +0.127285 | -0.164111 | -0.381143 | +0.118021 | +0.002571 | +0.018912 |
| EEG | -0.020953 | +0.318468 | +0.369080 | -0.150596 | -0.507848 | +0.261781 | +0.012374 | +0.066740 |
| Weather | -0.023989 | +0.332144 | +0.394197 | -0.115001 | -0.264033 | +0.261156 | +0.008463 | +0.063819 |
| Microscopy | +0.048377 | +0.219112 | +0.281165 | -0.085733 | -0.551947 | +0.208941 | +0.012712 | +0.051467 |
| Astronomy | -0.005360 | +0.297333 | +0.359385 | -0.124031 | -0.506266 | +0.197440 | +0.010652 | +0.068501 |
| Seismogram | -0.019318 | +0.323196 | +0.383006 | -0.126953 | -0.541040 | +0.261837 | +0.011205 | +0.066797 |
| Satellite | -0.032098 | +0.341858 | +0.403911 | -0.138996 | -0.538826 | +0.250639 | +0.011932 | +0.059490 |
| Multilingual | -0.056234 | +0.337086 | +0.393188 | -0.144162 | -0.438754 | +0.273125 | +0.011851 | +0.071754 |

#### Last 100 bytes

| Omitted | R4 vs local | R4 vs replay | R4 vs independent | R4 vs blend | R4 vs axis | R4 vs shuffle | R4 vs ordered | R4 vs forest |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| None | -0.082756 | -0.174713 | +0.220701 | -0.148548 | -1.201602 | +0.072490 | -0.000135 | -0.000102 |
| Speech | -0.090080 | -0.193533 | +0.251308 | -0.164975 | -1.265450 | +0.080676 | -0.000153 | -0.000115 |
| ECG | -0.096566 | -0.183300 | +0.241505 | -0.139405 | -0.807891 | +0.094642 | -0.000582 | +0.002907 |
| EEG | -0.093100 | -0.197299 | +0.213138 | -0.167894 | -1.068832 | +0.080564 | -0.001139 | -0.000115 |
| Weather | -0.091371 | -0.194822 | +0.214563 | -0.165554 | -1.148943 | +0.083281 | +0.001578 | -0.000115 |
| Microscopy | -0.005268 | -0.117753 | +0.168425 | -0.077483 | -1.295167 | +0.022392 | -0.000919 | -0.000085 |
| Astronomy | -0.091490 | -0.193631 | +0.235887 | -0.166799 | -1.370170 | +0.067037 | -0.000152 | -0.000115 |
| Seismogram | -0.093103 | -0.200539 | +0.244354 | -0.169284 | -1.354449 | +0.082159 | +0.000455 | -0.000115 |
| Satellite | -0.088609 | -0.166260 | +0.177104 | -0.153073 | -1.318177 | +0.043965 | -0.000152 | -0.001334 |
| Multilingual | -0.095213 | -0.125277 | +0.240022 | -0.132465 | -1.185335 | +0.097694 | -0.000152 | -0.001834 |

| Omitted | Paired vs local | Paired vs replay | Paired vs independent | Paired vs blend | Paired vs axis | Paired vs shuffle | Paired vs ordered | Paired vs forest |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| None | -0.064927 | -0.156884 | +0.238530 | -0.130719 | -1.183773 | +0.055898 | +0.008970 | +0.029939 |
| Speech | -0.069586 | -0.173038 | +0.271803 | -0.144481 | -1.244956 | +0.062885 | +0.010528 | +0.033681 |
| ECG | -0.078683 | -0.165417 | +0.259389 | -0.121521 | -0.790008 | +0.073507 | +0.011508 | +0.039095 |
| EEG | -0.072550 | -0.176749 | +0.233688 | -0.147344 | -1.048282 | +0.062884 | +0.009596 | +0.033680 |
| Weather | -0.072178 | -0.175630 | +0.233756 | -0.146361 | -1.129750 | +0.062885 | +0.010956 | +0.033681 |
| Microscopy | +0.005834 | -0.106651 | +0.179527 | -0.066381 | -1.284065 | +0.020937 | +0.007833 | +0.013229 |
| Astronomy | -0.067532 | -0.169672 | +0.259846 | -0.142841 | -1.346211 | +0.052359 | +0.008021 | +0.034248 |
| Seismogram | -0.073346 | -0.180781 | +0.264111 | -0.149527 | -1.334692 | +0.062889 | +0.010394 | +0.033681 |
| Satellite | -0.065727 | -0.143379 | +0.199985 | -0.130192 | -1.295296 | +0.025177 | +0.003714 | +0.031051 |
| Multilingual | -0.090573 | -0.120637 | +0.244663 | -0.127824 | -1.180695 | +0.079559 | +0.008177 | +0.017102 |

### Without weather as a destination

Omit the recipient on the later weather period and retain original training histories. Gains average over all orders. The final fit is identical across orders.

| Objective | Sustained | R1 → R2 | R2 → R3 | R3 → R4 | R4 vs local | R4 vs replay | R4 vs independent | R4 vs blend | R4 vs axis | R4 vs shuffle | R4 vs ordered | R4 vs forest |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | 22 | +0.000723 | -0.001861 | +0.006145 | -0.076665 | +0.116386 | +0.277308 | -0.136171 | -0.637816 | +0.171262 | +0.001964 | -0.000714 |
| 200 bytes | 3 | +0.000662 | -0.001245 | +0.000837 | -0.094180 | -0.054324 | +0.222377 | -0.148075 | -0.927840 | +0.108394 | +0.000374 | -0.002546 |
| Last 100 | 3 | -0.001117 | -0.004173 | -0.003994 | -0.091371 | -0.194822 | +0.214563 | -0.165554 | -1.148943 | +0.083281 | +0.001578 | -0.000115 |
| First 25 | 22 | -0.000934 | -0.006020 | +0.011929 | -0.038828 | +0.317305 | +0.379358 | -0.129840 | -0.278872 | +0.271883 | +0.006347 | +0.005381 |

## Repeated behavior

A joint rule is the ordered vector of nine graph digests. Joint width banks compare the seven individual width forecasts across all homes. A joint path is the corresponding vector of full forecast digests. Per-home counts sum distinct entries within each home.

| Round | Subsets | Graphs | Joint rules | Joint width banks | Joint paths | Per-home graphs | Per-home width banks | Per-home paths |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 28 | 241 | 28 | 28 | 28 | 251 | 251 | 251 |
| 2 | 70 | 558 | 70 | 70 | 70 | 593 | 586 | 586 |
| 3 | 28 | 216 | 28 | 28 | 28 | 229 | 222 | 222 |
| 4 | 1 | 9 | 1 | 1 | 1 | 9 | 9 | 9 |

## Computation and interpretation

The [screen](../SCREEN.md) adopts the [original schedules](../../merging/ORDER.md). The robustness check requires more than half the schedules to have sustained gains, positive average gains at all three transitions and a positive mean round-four advantage over the newest pair, including every single-home omission. The spent queries remain exploratory. This analysis cannot authorize a learner.

The primary receipt includes 1,143 destination fits for 127 even subsets. Every subset contributes the same number of segments from each of the eight donors. The 2,520 schedules and controls use lookup without additional forecast generation. Every comparison uses a common exact grid for the archived binary64 prefix costs. The 25, 100 and 200-byte prices have weights 8, 2 and 1 before division by 600. This calculation used 1.61 CPU seconds and 1.62 elapsed seconds including the public primary audit. No new native steps or observations. Recomputing all schedules requires only the public archive.

[Receipt](order.json) · [Code](../order.py) · [Tests](../../tests/test_factor_order.py)
