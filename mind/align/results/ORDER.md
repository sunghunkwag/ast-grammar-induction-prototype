# Does the order of experience change how Align learns?

Align **missed the joint requirement** against all eight controls. Each check requires strictly positive savings against every control both overall and after omitting each destination.

| Historical fit | First 25 bytes | Last 100 bytes |
| --- | --- | --- |
| Paired | missed | missed |
| Final | missed | missed |

The mean prefix loss **missed the registered robustness criterion**. The original order missed the requirement for three sustained gains. Each of 2,520 orders adds a pair of historical segments from every donor per round. The order within a pair is immaterial. All four-round fits receive exactly the same evidence. No order can change eligibility or replace the original chronology.

## How many orders improve?

Positive requires three strict gains. Sustained also requires each gain to be at least as large as the preceding one. Endpoint counts a lower loss in round four than in round one. At least original compares that endpoint saving with the observed one, including ties. Brackets give the minimum and maximum count after dropping any one destination from scoring.

| Objective | Positive | Sustained | Endpoint | At least original |
| --- | ---: | ---: | ---: | ---: |
| Prefix mean | 139 [65, 267] | 9 [4, 27] | 1,350 [990, 1,620] | 2,250 [1,980, 2,430] |
| 200 bytes | 94 [43, 275] | 4 [0, 29] | 1,350 [990, 1,620] | 2,160 [1,530, 2,340] |
| Last 100 | 52 [0, 164] | 1 [0, 10] | 1,080 [720, 1,350] | 2,070 [1,440, 2,340] |
| First 25 | 118 [91, 177] | 8 [4, 11] | 1,080 [900, 1,440] | 2,340 [1,980, 2,520] |

These are finite sensitivities. The observations overlap across schedules and real time segments may differ systematically. Counts describe the archived segments and fixed queries. They give no independent replication or significance level.

## Raw loss in bits per byte

Prefix mean gives the 25, 100 and 200-byte rates equal weight. Each historical fit pools the observed one-step losses within each context. Align selects the cheapest action for each context, then runs the resulting policy with its own private alignment history. The other rates isolate the complete query, its final half and its first 25 bytes. Positive gains indicate lower cost. Brackets span the nine single-destination omissions.

| Objective | Order | R1 | R2 | R3 | R4 | R1 → R2 | R2 → R3 | R3 → R4 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | Original | 6.664196 | 6.687332 | 6.663011 | 6.687174 | -0.023137 [-0.030028, -0.008338] | +0.024321 [+0.017138, +0.031042] | -0.024163 [-0.029390, -0.012138] |
| Prefix mean | Average | 6.689362 | 6.685432 | 6.682913 | 6.687174 | +0.003930 [+0.001755, +0.008149] | +0.002519 [+0.001491, +0.004273] | -0.004261 [-0.008230, +0.001988] |
| 200 bytes | Original | 6.581612 | 6.608157 | 6.574264 | 6.600304 | -0.026545 [-0.034884, -0.011922] | +0.033893 [+0.024985, +0.041181] | -0.026039 [-0.031523, -0.011074] |
| 200 bytes | Average | 6.602717 | 6.597750 | 6.593126 | 6.600304 | +0.004968 [+0.002153, +0.009700] | +0.004624 [+0.003357, +0.006411] | -0.007178 [-0.012972, +0.000583] |
| Last 100 | Original | 6.437123 | 6.462619 | 6.427997 | 6.465554 | -0.025495 [-0.036887, -0.010376] | +0.034622 [+0.023221, +0.040950] | -0.037557 [-0.042589, -0.020311] |
| Last 100 | Average | 6.460837 | 6.458396 | 6.453472 | 6.465554 | +0.002441 [-0.001241, +0.008483] | +0.004924 [+0.003121, +0.007783] | -0.012082 [-0.018879, -0.003986] |
| First 25 | Original | 6.684875 | 6.700145 | 6.694237 | 6.726166 | -0.015270 [-0.027628, +0.000375] | +0.005908 [-0.001420, +0.019900] | -0.031930 [-0.036149, -0.023502] |
| First 25 | Average | 6.720772 | 6.721444 | 6.722834 | 6.726166 | -0.000672 [-0.003022, +0.003830] | -0.001389 [-0.003484, +0.002838] | -0.003332 [-0.005850, +0.000229] |

## Does retaining earlier evidence help?

The two controls retain only the newest two historical segments per donor or keep the first pair throughout. They encounter the same segments and discard data. This is a diagnostic about retained evidence. It cannot establish retention of old capabilities. The number after each mean saving counts strict wins by accumulation out of 2,520 schedules.

| Objective | Against | R1 | R2 | R3 | R4 |
| --- | --- | ---: | ---: | ---: | ---: |
| Prefix mean | Last pair | +0.000000 (0) | +0.003930 (1,344) | +0.006449 (1,476) | +0.002188 (1,350) |
| Prefix mean | First pair | +0.000000 (0) | +0.003930 (1,344) | +0.006449 (1,476) | +0.002188 (1,350) |
| 200 bytes | Last pair | +0.000000 (0) | +0.004968 (1,344) | +0.009592 (1,542) | +0.002414 (1,350) |
| 200 bytes | First pair | +0.000000 (0) | +0.004968 (1,344) | +0.009592 (1,542) | +0.002414 (1,350) |
| Last 100 | Last pair | +0.000000 (0) | +0.002441 (1,230) | +0.007365 (1,398) | -0.004716 (1,080) |
| Last 100 | First pair | +0.000000 (0) | +0.002441 (1,230) | +0.007365 (1,398) | -0.004716 (1,080) |
| First 25 | Last pair | +0.000000 (0) | -0.000672 (1,236) | -0.002061 (1,212) | -0.005394 (1,080) |
| First 25 | First pair | +0.000000 (0) | -0.000672 (1,236) | -0.002061 (1,212) | -0.005394 (1,080) |

Every pair appears equally often at each position, explaining why the two control means agree even when their individual schedules differ. The final fit is order-invariant. The following table gives the savings of the final Align fit against eight controls, in bits per byte. Local uses eight recipient segments. Replay refits on disclosed prefixes. Rigid disables insertions and deletions. Grid averages 20 filters using their likelihoods on earlier observations. Kernel is the distance control from [Set](../../setread/SCREEN.md). Shuffle permutes the reference lags, Single keeps only the heaviest state and Flat uses one action across contexts. The final Align, Shuffle, Single and Flat fits each use 64 donor segments.

| Objective | Local | Replay | Rigid | Grid | Kernel | Shuffle | Single | Flat |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | -0.109901 | -0.074020 | +0.215953 | -0.193464 | -1.121429 | +0.013063 | +1.415141 | +0.219691 |
| 200 bytes | -0.148710 | -0.104159 | +0.243484 | -0.230823 | -1.250843 | +0.009895 | +1.669773 | +0.247131 |
| Last 100 | -0.164319 | -0.163018 | +0.225065 | -0.249268 | -1.336726 | +0.007991 | +1.741287 | +0.230501 |
| First 25 | -0.047890 | -0.072601 | +0.142471 | -0.137193 | -0.948485 | +0.017496 | +0.977390 | +0.148179 |

### Controls by omitted destination

Both fits must save bits against every control overall and after omitting each destination in turn, in both windows. Each paired fit uses one segment per donor. Its savings average over 16 seeds corresponding to eight panels used twice. The final fit is fixed across schedules. The row labelled None includes all nine destinations. Each entry gives a saving in bits per byte.

#### First 25 bytes

| Omitted | R4 vs local | R4 vs replay | R4 vs rigid | R4 vs grid | R4 vs kernel | R4 vs shuffle | R4 vs single | R4 vs flat |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| None | -0.047890 | -0.072601 | +0.142471 | -0.137193 | -0.948485 | +0.017496 | +0.977390 | +0.148179 |
| Speech | -0.041993 | -0.094110 | +0.097816 | -0.129697 | -0.943108 | +0.024087 | +0.945557 | +0.104238 |
| ECG | -0.059127 | -0.092796 | +0.154161 | -0.166015 | -0.972864 | +0.027583 | +1.099585 | +0.160582 |
| EEG | -0.067165 | -0.080342 | +0.151607 | -0.144574 | -1.008134 | -0.002948 | +0.964276 | +0.158029 |
| Weather | -0.041343 | -0.060554 | +0.139900 | -0.143365 | -0.918976 | +0.023655 | +0.965216 | +0.146322 |
| Microscopy | +0.010104 | -0.062655 | +0.222700 | -0.100838 | -0.853613 | +0.007765 | +1.105509 | +0.222700 |
| Astronomy | -0.013255 | -0.069997 | +0.168739 | -0.132970 | -0.872170 | +0.019497 | +0.916374 | +0.175161 |
| Seismogram | +0.007074 | -0.024901 | +0.091943 | -0.104888 | -1.024831 | +0.030846 | +0.837312 | +0.098365 |
| Satellite | -0.085050 | -0.080327 | +0.090296 | -0.151654 | -1.093755 | +0.007600 | +0.920133 | +0.096718 |
| Multilingual | -0.140255 | -0.087730 | +0.165075 | -0.160739 | -0.848911 | +0.019382 | +1.042548 | +0.171497 |

| Omitted | Paired vs local | Paired vs replay | Paired vs rigid | Paired vs grid | Paired vs kernel | Paired vs shuffle | Paired vs single | Paired vs flat |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| None | -0.046174 | -0.070886 | +0.144186 | -0.135477 | -0.946769 | +0.012236 | +0.970831 | +0.148140 |
| Speech | -0.038946 | -0.091062 | +0.100864 | -0.126649 | -0.940060 | +0.016105 | +0.951145 | +0.105312 |
| ECG | -0.052690 | -0.086359 | +0.160597 | -0.159578 | -0.966427 | +0.019700 | +1.085421 | +0.165454 |
| EEG | -0.059272 | -0.072449 | +0.159500 | -0.136681 | -1.000240 | +0.001007 | +0.992552 | +0.166280 |
| Weather | -0.042804 | -0.062016 | +0.138439 | -0.144827 | -0.920438 | +0.018000 | +0.928664 | +0.142887 |
| Microscopy | +0.002262 | -0.070497 | +0.214859 | -0.108679 | -0.861454 | +0.005001 | +1.086797 | +0.212118 |
| Astronomy | -0.013905 | -0.070647 | +0.168089 | -0.133620 | -0.872820 | +0.013578 | +0.909669 | +0.172537 |
| Seismogram | +0.010053 | -0.021922 | +0.094922 | -0.101909 | -1.021852 | +0.023801 | +0.782730 | +0.099370 |
| Satellite | -0.088365 | -0.083642 | +0.086981 | -0.154969 | -1.097070 | -0.000396 | +0.954835 | +0.091429 |
| Multilingual | -0.131903 | -0.079378 | +0.173427 | -0.152386 | -0.840559 | +0.013331 | +1.045668 | +0.177875 |

#### Last 100 bytes

| Omitted | R4 vs local | R4 vs replay | R4 vs rigid | R4 vs grid | R4 vs kernel | R4 vs shuffle | R4 vs single | R4 vs flat |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| None | -0.164319 | -0.163018 | +0.225065 | -0.249268 | -1.336726 | +0.007991 | +1.741287 | +0.230501 |
| Speech | -0.152949 | -0.156884 | +0.136676 | -0.253385 | -1.416993 | +0.003409 | +1.599627 | +0.142791 |
| ECG | -0.179985 | -0.189740 | +0.225963 | -0.257382 | -1.310151 | +0.018075 | +1.839828 | +0.232079 |
| EEG | -0.191154 | -0.181821 | +0.237414 | -0.270165 | -1.332543 | +0.003451 | +1.831856 | +0.243529 |
| Weather | -0.180932 | -0.173561 | +0.233157 | -0.282319 | -1.280729 | +0.018682 | +1.763417 | +0.239273 |
| Microscopy | -0.117421 | -0.135894 | +0.333936 | -0.195739 | -1.294681 | -0.003907 | +1.822060 | +0.333936 |
| Astronomy | -0.129163 | -0.145199 | +0.263582 | -0.217848 | -1.293502 | +0.005611 | +1.682322 | +0.269698 |
| Seismogram | -0.123849 | -0.121557 | +0.113652 | -0.214624 | -1.413862 | -0.000800 | +1.581601 | +0.119767 |
| Satellite | -0.187881 | -0.186657 | +0.238296 | -0.281209 | -1.298404 | +0.018579 | +1.786182 | +0.244411 |
| Multilingual | -0.215539 | -0.175847 | +0.242912 | -0.270744 | -1.389672 | +0.008821 | +1.764693 | +0.249027 |

| Omitted | Paired vs local | Paired vs replay | Paired vs rigid | Paired vs grid | Paired vs kernel | Paired vs shuffle | Paired vs single | Paired vs flat |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| None | -0.178337 | -0.177036 | +0.211047 | -0.263286 | -1.350744 | -0.000136 | +1.709994 | +0.203433 |
| Speech | -0.166405 | -0.170340 | +0.123220 | -0.266840 | -1.430449 | -0.005423 | +1.590141 | +0.114654 |
| ECG | -0.190984 | -0.200740 | +0.214964 | -0.268381 | -1.321150 | +0.007267 | +1.800217 | +0.222041 |
| EEG | -0.205962 | -0.196629 | +0.222606 | -0.284973 | -1.347351 | +0.000370 | +1.795350 | +0.216261 |
| Weather | -0.198218 | -0.190847 | +0.215871 | -0.299605 | -1.298015 | +0.008610 | +1.700436 | +0.207305 |
| Microscopy | -0.144518 | -0.162991 | +0.306840 | -0.222835 | -1.321777 | -0.008952 | +1.791147 | +0.288976 |
| Astronomy | -0.153182 | -0.169218 | +0.239563 | -0.241866 | -1.317521 | -0.001978 | +1.684525 | +0.230997 |
| Seismogram | -0.123240 | -0.120949 | +0.114260 | -0.214016 | -1.413253 | -0.008948 | +1.559702 | +0.105694 |
| Satellite | -0.196801 | -0.195577 | +0.229376 | -0.290129 | -1.307324 | +0.008154 | +1.754815 | +0.220810 |
| Multilingual | -0.225725 | -0.186033 | +0.232726 | -0.280930 | -1.399858 | -0.000322 | +1.713615 | +0.224160 |

### Without weather as a destination

Omit the recipient on the later weather period and retain original training histories. Gains average over all orders. The final fit is identical across orders.

| Objective | Sustained | R1 → R2 | R2 → R3 | R3 → R4 | R4 vs local | R4 vs replay | R4 vs rigid | R4 vs grid | R4 vs kernel | R4 vs shuffle | R4 vs single | R4 vs flat |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | 11 | +0.004905 | +0.002203 | -0.004613 | -0.119320 | -0.075925 | +0.225315 | -0.213004 | -1.090393 | +0.019304 | +1.431563 | +0.229520 |
| 200 bytes | 7 | +0.006149 | +0.004880 | -0.008278 | -0.165850 | -0.113594 | +0.256400 | -0.259322 | -1.210977 | +0.017646 | +1.697630 | +0.260503 |
| Last 100 | 2 | +0.004732 | +0.005563 | -0.014002 | -0.180932 | -0.173561 | +0.233157 | -0.282319 | -1.280729 | +0.018682 | +1.763417 | +0.239273 |
| First 25 | 11 | +0.001000 | -0.002468 | -0.003007 | -0.041343 | -0.060554 | +0.139900 | -0.143365 | -0.918976 | +0.023655 | +0.965216 | +0.146322 |

## Repeated behavior

A joint rule is the ordered vector of nine action table digests. Joint actions compare the chosen gap rates over time. A joint path is the corresponding vector of full forecast digests. Per-home counts sum distinct entries within each home.

| Round | Subsets | Policies | Joint rules | Joint actions | Joint paths | Per-home policies | Per-home actions | Per-home paths |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 28 | 251 | 28 | 28 | 28 | 252 | 252 | 252 |
| 2 | 70 | 612 | 70 | 70 | 70 | 621 | 615 | 615 |
| 3 | 28 | 224 | 28 | 28 | 28 | 230 | 223 | 223 |
| 4 | 1 | 9 | 1 | 1 | 1 | 9 | 9 | 9 |

## Computation and interpretation

The [screen](../SCREEN.md) adopts the [original schedules](../../merging/ORDER.md). The robustness check requires more than half the schedules to have sustained gains, positive average gains at all three transitions and a positive mean round-four advantage over the newest pair, including every single-home omission. The spent queries remain exploratory. This analysis cannot authorize a learner.

The primary receipt includes 1,143 destination fits for 127 even subsets. Every subset contributes the same number of segments from each of the eight donors. The 2,520 schedules and controls use lookup without additional forecast generation. Every comparison uses a common exact grid for the archived binary64 prefix costs. The 25, 100 and 200-byte prices have weights 8, 2 and 1 before division by 600. This calculation used 1.15 CPU seconds and 1.15 elapsed seconds including the public primary audit. No new native steps or observations. Recomputing all schedules requires only the public archive.

[Receipt](order.json) · [Code](../order.py) · [Tests](../../tests/test_align_order.py)
