# Does the order of experience change how Set learns?

Set **missed the joint requirement** against all six controls. Each check requires strictly positive savings against every control both overall and after omitting each destination.

| Historical fit | First 25 bytes | Last 100 bytes |
| --- | --- | --- |
| Paired | missed | missed |
| Final | missed | missed |

The mean prefix loss **missed the registered robustness criterion**. The original order missed the requirement for three sustained gains. Each of 2,520 orders adds a pair of historical segments from every donor per round. The order within a pair is immaterial. All four-round fits receive exactly the same evidence. No order can change eligibility or replace the original chronology.

## How many orders improve?

Positive requires three strict gains. Sustained also requires each gain to be at least as large as the preceding one. Endpoint counts a lower loss in round four than in round one. At least original compares that endpoint saving with the observed one, including ties. Brackets give the minimum and maximum count after dropping any one destination from scoring.

| Objective | Positive | Sustained | Endpoint | At least original |
| --- | ---: | ---: | ---: | ---: |
| Prefix mean | 404 [283, 441] | 27 [5, 42] | 1,350 [1,170, 1,440] | 1,260 [1,170, 1,710] |
| 200 bytes | 385 [339, 448] | 11 [5, 33] | 1,440 [1,170, 1,530] | 1,350 [990, 1,710] |
| Last 100 | 422 [319, 480] | 6 [0, 21] | 1,440 [1,170, 1,530] | 1,530 [1,080, 1,890] |
| First 25 | 474 [308, 548] | 30 [14, 47] | 1,350 [1,170, 1,530] | 1,530 [1,170, 1,980] |

These are finite sensitivities. The observations overlap across schedules and real time segments may differ systematically. Counts describe the archived segments and fixed queries. They give no independent replication or significance level.

## Raw loss in bits per byte

Prefix mean gives the 25, 100 and 200-byte rates equal weight. Each historical fit averages independently fitted network parameters over the selected segments, rounding each coordinate once after summing all the quantized values. The other rates isolate the complete query, its final half and its first 25 bytes. Positive gains indicate lower cost. Brackets span the nine single-destination omissions.

| Objective | Order | R1 | R2 | R3 | R4 | R1 → R2 | R2 → R3 | R3 → R4 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | Original | 5.596981 | 5.585054 | 5.585013 | 5.595575 | +0.011927 [+0.002823, +0.024017] | +0.000041 [-0.004020, +0.002758] | -0.010562 [-0.015683, -0.005054] |
| Prefix mean | Average | 5.605881 | 5.598884 | 5.596657 | 5.595575 | +0.006997 [+0.005169, +0.008873] | +0.002227 [+0.001620, +0.002854] | +0.001082 [+0.000786, +0.001396] |
| 200 bytes | Original | 5.529757 | 5.510686 | 5.515037 | 5.529156 | +0.019071 [+0.009895, +0.030917] | -0.004350 [-0.007426, -0.001047] | -0.014119 [-0.019094, -0.008114] |
| 200 bytes | Average | 5.540287 | 5.532703 | 5.530328 | 5.529156 | +0.007584 [+0.005036, +0.010227] | +0.002375 [+0.001544, +0.003226] | +0.001172 [+0.000776, +0.001581] |
| Last 100 | Original | 5.398735 | 5.374583 | 5.381758 | 5.402268 | +0.024152 [+0.015042, +0.035942] | -0.007175 [-0.010155, -0.003543] | -0.020510 [-0.026436, -0.013180] |
| Last 100 | Average | 5.412936 | 5.405694 | 5.403411 | 5.402268 | +0.007242 [+0.003953, +0.010473] | +0.002283 [+0.001231, +0.003298] | +0.001143 [+0.000648, +0.001613] |
| First 25 | Original | 5.600407 | 5.597686 | 5.591687 | 5.601527 | +0.002721 [-0.006173, +0.015240] | +0.005999 [+0.002031, +0.008684] | -0.009840 [-0.015463, -0.004001] |
| First 25 | Average | 5.609718 | 5.604237 | 5.602398 | 5.601527 | +0.005481 [+0.004192, +0.006412] | +0.001839 [+0.001403, +0.002182] | +0.000871 [+0.000655, +0.001057] |

## Does retaining earlier evidence help?

The two controls retain only the newest two historical segments per donor or keep the first pair throughout. They encounter the same segments and discard data. This is a diagnostic about retained evidence. It cannot establish retention of old capabilities. The number after each mean saving counts strict wins by accumulation out of 2,520 schedules.

| Objective | Against | R1 | R2 | R3 | R4 |
| --- | --- | ---: | ---: | ---: | ---: |
| Prefix mean | Last pair | +0.000000 (0) | +0.006997 (1,446) | +0.009224 (1,416) | +0.010305 (1,350) |
| Prefix mean | First pair | +0.000000 (0) | +0.006997 (1,446) | +0.009224 (1,416) | +0.010305 (1,350) |
| 200 bytes | Last pair | +0.000000 (0) | +0.007584 (1,344) | +0.009959 (1,362) | +0.011131 (1,440) |
| 200 bytes | First pair | +0.000000 (0) | +0.007584 (1,344) | +0.009959 (1,362) | +0.011131 (1,440) |
| Last 100 | Last pair | +0.000000 (0) | +0.007242 (1,314) | +0.009525 (1,380) | +0.010668 (1,440) |
| Last 100 | First pair | +0.000000 (0) | +0.007242 (1,314) | +0.009525 (1,380) | +0.010668 (1,440) |
| First 25 | Last pair | +0.000000 (0) | +0.005481 (1,464) | +0.007320 (1,482) | +0.008191 (1,350) |
| First 25 | First pair | +0.000000 (0) | +0.005481 (1,464) | +0.007320 (1,482) | +0.008191 (1,350) |

Every pair appears equally often at each position, explaining why the two control means agree even when their individual schedules differ. The final fit is order-invariant. The following table gives the savings of the final Set fit against six controls, in bits per byte. Local uses eight recipient segments. Replay refits on disclosed prefixes. Kernel weights earlier examples by distance. Exact requires identical contexts. Shuffle rotates the stored labels within each private example set. Additive uses a separately trained network with the interaction term disabled. The final Set and Additive fits each use 64 donor segments.

| Objective | Local | Replay | Kernel | Exact | Shuffle | Additive |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | -0.200607 | +0.356423 | -0.029830 | +0.171251 | +0.738668 | -0.017988 |
| 200 bytes | -0.220937 | +0.067959 | -0.179695 | +0.029572 | +1.035506 | -0.038888 |
| Last 100 | -0.286576 | -0.233933 | -0.273440 | -0.104698 | +1.195791 | -0.056441 |
| First 25 | -0.225588 | +0.631457 | +0.176155 | +0.320341 | +0.305276 | +0.006260 |

### Controls by omitted destination

Both fits must save bits against every control overall and after omitting each destination in turn, in both windows. Each paired fit uses one segment per donor. Its savings average over 16 seeds corresponding to eight panels used twice. The final fit is fixed across schedules. The row labelled None includes all nine destinations. Each entry gives a saving in bits per byte.

#### First 25 bytes

| Omitted | R4 vs local | R4 vs replay | R4 vs kernel | R4 vs exact | R4 vs shuffle | R4 vs additive |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| None | -0.225588 | +0.631457 | +0.176155 | +0.320341 | +0.305276 | +0.006260 |
| Speech | -0.225609 | +0.662207 | +0.217866 | +0.373874 | +0.318683 | +0.004923 |
| ECG | -0.234353 | +0.593796 | +0.141236 | +0.303614 | +0.314511 | -0.003732 |
| EEG | -0.175498 | +0.571147 | +0.177956 | +0.324002 | +0.340189 | -0.009367 |
| Weather | -0.246392 | +0.666705 | +0.128455 | +0.264321 | +0.288793 | +0.009895 |
| Microscopy | -0.190641 | +0.475804 | +0.201470 | +0.350414 | +0.333641 | -0.005971 |
| Astronomy | -0.206889 | +0.666971 | +0.189152 | +0.308019 | +0.224565 | +0.015881 |
| Seismogram | -0.229755 | +0.703404 | +0.203581 | +0.345565 | +0.240597 | +0.027368 |
| Satellite | -0.259238 | +0.672357 | +0.188845 | +0.339007 | +0.357229 | +0.011879 |
| Multilingual | -0.261916 | +0.670717 | +0.136832 | +0.274251 | +0.329280 | +0.005467 |

| Omitted | Paired vs local | Paired vs replay | Paired vs kernel | Paired vs exact | Paired vs shuffle | Paired vs additive |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| None | -0.244725 | +0.612319 | +0.157017 | +0.301204 | +0.290790 | -0.002714 |
| Speech | -0.246919 | +0.640898 | +0.196556 | +0.352565 | +0.305312 | -0.005228 |
| ECG | -0.252671 | +0.575478 | +0.122918 | +0.285297 | +0.298094 | -0.012046 |
| EEG | -0.190097 | +0.556549 | +0.163357 | +0.309404 | +0.324262 | -0.014030 |
| Weather | -0.266730 | +0.646366 | +0.108116 | +0.243982 | +0.274577 | -0.000268 |
| Microscopy | -0.205896 | +0.460549 | +0.186215 | +0.335159 | +0.317676 | -0.011584 |
| Astronomy | -0.227417 | +0.646444 | +0.168625 | +0.287492 | +0.211222 | +0.005554 |
| Seismogram | -0.251797 | +0.681363 | +0.181539 | +0.323523 | +0.228570 | +0.015825 |
| Satellite | -0.280644 | +0.650951 | +0.167439 | +0.317601 | +0.343155 | +0.001594 |
| Multilingual | -0.280357 | +0.652276 | +0.118391 | +0.255810 | +0.314239 | -0.004240 |

#### Last 100 bytes

| Omitted | R4 vs local | R4 vs replay | R4 vs kernel | R4 vs exact | R4 vs shuffle | R4 vs additive |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| None | -0.286576 | -0.233933 | -0.273440 | -0.104698 | +1.195791 | -0.056441 |
| Speech | -0.284216 | -0.211393 | -0.287096 | -0.137132 | +1.189091 | -0.047089 |
| ECG | -0.285306 | -0.253400 | -0.285269 | -0.111335 | +1.240390 | -0.073994 |
| EEG | -0.310198 | -0.265660 | -0.294537 | -0.132540 | +1.234519 | -0.088404 |
| Weather | -0.254970 | -0.218596 | -0.247461 | -0.103154 | +1.212259 | -0.030640 |
| Microscopy | -0.254769 | -0.219340 | -0.264631 | -0.035146 | +1.362633 | -0.090221 |
| Astronomy | -0.257461 | -0.205506 | -0.276900 | -0.124715 | +1.150904 | -0.038265 |
| Seismogram | -0.203699 | -0.185283 | -0.212154 | -0.109665 | +0.954224 | -0.005995 |
| Satellite | -0.322952 | -0.291007 | -0.303723 | -0.095074 | +1.151200 | -0.067475 |
| Multilingual | -0.405610 | -0.255215 | -0.289193 | -0.093520 | +1.266901 | -0.065883 |

| Omitted | Paired vs local | Paired vs replay | Paired vs kernel | Paired vs exact | Paired vs shuffle | Paired vs additive |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| None | -0.312650 | -0.260008 | -0.299515 | -0.130772 | +1.086841 | -0.062869 |
| Speech | -0.314756 | -0.241934 | -0.317636 | -0.167672 | +1.088025 | -0.058034 |
| ECG | -0.308184 | -0.276278 | -0.308146 | -0.134212 | +1.128281 | -0.078028 |
| EEG | -0.331055 | -0.286517 | -0.315394 | -0.153397 | +1.120808 | -0.088964 |
| Weather | -0.285767 | -0.249394 | -0.278258 | -0.133951 | +1.101017 | -0.040789 |
| Microscopy | -0.269651 | -0.234222 | -0.279513 | -0.050029 | +1.239065 | -0.086605 |
| Astronomy | -0.287737 | -0.235782 | -0.307175 | -0.154991 | +1.040844 | -0.047210 |
| Seismogram | -0.240547 | -0.222131 | -0.249003 | -0.146513 | +0.869577 | -0.023267 |
| Satellite | -0.348223 | -0.316278 | -0.328993 | -0.120344 | +1.039477 | -0.072859 |
| Multilingual | -0.427932 | -0.277538 | -0.311515 | -0.115843 | +1.154471 | -0.070065 |

### Without weather as a destination

Omit the recipient on the reserved period and retain original training histories. Gains average over all orders. The final fit is identical across orders.

| Objective | Sustained | R1 → R2 | R2 → R3 | R3 → R4 | R4 vs local | R4 vs replay | R4 vs kernel | R4 vs exact | R4 vs shuffle | R4 vs additive |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | 36 | +0.007887 | +0.002523 | +0.001221 | -0.200281 | +0.395054 | -0.048862 | +0.140715 | +0.740735 | -0.006418 |
| 200 bytes | 19 | +0.008829 | +0.002793 | +0.001371 | -0.203141 | +0.099954 | -0.174167 | +0.018223 | +1.048556 | -0.019930 |
| Last 100 | 13 | +0.008636 | +0.002759 | +0.001370 | -0.254970 | -0.218596 | -0.247461 | -0.103154 | +1.212259 | -0.030640 |
| First 25 | 45 | +0.005812 | +0.001948 | +0.000918 | -0.246392 | +0.666705 | +0.128455 | +0.264321 | +0.288793 | +0.009895 |

## Repeated behavior

A joint rule is the ordered vector of nine network parameter digests. A joint path is the corresponding vector of full forecast digests. Per-home counts sum distinct entries within each home.

| Round | Subsets | Policies | Joint rules | Joint paths | Per-home policies | Per-home paths |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 28 | 252 | 28 | 28 | 252 | 252 |
| 2 | 70 | 630 | 70 | 70 | 630 | 630 |
| 3 | 28 | 252 | 28 | 28 | 252 | 252 |
| 4 | 1 | 9 | 1 | 1 | 9 | 9 |

## Computation and interpretation

The [screen](../SCREEN.md) adopts the [original schedules](../../merging/ORDER.md). The robustness check requires more than half the schedules to have sustained gains, positive average gains at all three transitions and a positive mean round-four advantage over the newest pair, including every single-home omission. The original gate remains fixed.

The primary receipt includes 1,143 destination fits for 127 even subsets. Every subset contributes the same number of segments from each of the eight donors. The 2,520 schedules and controls use lookup without additional forecast generation. Every comparison uses a common exact grid for the archived binary64 prefix costs. The 25, 100 and 200-byte prices have weights 8, 2 and 1 before division by 600. This calculation used 34.69 CPU seconds and 35.10 elapsed seconds including the public primary audit. No new native steps or observations. Recomputing all schedules requires only the public archive.

[Receipt](order.json) · [Code](../order.py) · [Tests](../../tests/test_setread_order.py)
