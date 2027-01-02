# Does the order of experience change how Edit learns?

Edit **missed the joint requirement** against all eight controls. Each check requires strictly positive savings against every control both overall and after omitting each destination.

| Historical fit | First 25 bytes | Last 100 bytes |
| --- | --- | --- |
| Paired | missed | missed |
| Final | missed | missed |

The mean prefix loss **missed the registered robustness criterion**. The original order missed the requirement for three sustained gains. Each of 2,520 orders adds a pair of historical segments from every donor per round. The order within a pair is immaterial. All four-round fits receive exactly the same evidence. No order can change eligibility or replace the original chronology.

## How many orders improve?

Positive requires three strict gains. Sustained also requires each gain to be at least as large as the preceding one. Endpoint counts a lower loss in round four than in round one. At least original compares that endpoint saving with the observed one, including ties. Brackets give the minimum and maximum count after dropping any one destination from scoring.

| Objective | Positive | Sustained | Endpoint | At least original |
| --- | ---: | ---: | ---: | ---: |
| Prefix mean | 132 [51, 227] | 7 [0, 23] | 990 [630, 1,260] | 2,250 [1,980, 2,430] |
| 200 bytes | 69 [0, 146] | 4 [0, 11] | 1,080 [360, 1,440] | 2,160 [1,980, 2,430] |
| Last 100 | 101 [3, 195] | 1 [0, 14] | 1,260 [270, 1,710] | 2,160 [1,890, 2,430] |
| First 25 | 0 [0, 0] | 0 [0, 0] | 0 [0, 0] | 2,520 [2,520, 2,520] |

These are finite sensitivities. The observations overlap across schedules and real time segments may differ systematically. Counts describe the archived segments and fixed queries. They give no independent replication or significance level.

## Raw loss in bits per byte

Prefix mean gives the 25, 100 and 200-byte rates equal weight. Each historical fit pools the integer sums and counts of delayed gains from the selected segments. The fit then shrinks each gain by adding 16 zero observations before rounding once. The other rates isolate the complete query, its final half and its first 25 bytes. Positive gains indicate lower cost. Brackets span the nine single-destination omissions.

| Objective | Order | R1 | R2 | R3 | R4 | R1 → R2 | R2 → R3 | R3 → R4 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | Original | 5.979194 | 5.985830 | 5.984469 | 5.985061 | -0.006636 [-0.007466, -0.002767] | +0.001361 [+0.000000, +0.001531] | -0.000592 [-0.001783, +0.000865] |
| Prefix mean | Average | 5.984038 | 5.984756 | 5.985015 | 5.985061 | -0.000718 [-0.001314, +0.001125] | -0.000259 [-0.000848, +0.000261] | -0.000046 [-0.000530, +0.000276] |
| 200 bytes | Original | 5.626873 | 5.636069 | 5.634983 | 5.634195 | -0.009196 [-0.010346, -0.004435] | +0.001086 [+0.000000, +0.001222] | +0.000787 [-0.002327, +0.002108] |
| 200 bytes | Average | 5.627952 | 5.633746 | 5.634820 | 5.634195 | -0.005794 [-0.007659, +0.002511] | -0.001074 [-0.002510, +0.000201] | +0.000625 [-0.000674, +0.000965] |
| Last 100 | Original | 5.331875 | 5.339553 | 5.340378 | 5.336239 | -0.007678 [-0.009566, -0.002349] | -0.000824 [-0.000927, +0.000000] | +0.004139 [-0.001633, +0.007217] |
| Last 100 | Average | 5.320578 | 5.335805 | 5.338252 | 5.336239 | -0.015227 [-0.019036, +0.004159] | -0.002447 [-0.004987, +0.000563] | +0.002013 [-0.000431, +0.002601] |
| First 25 | Original | 6.388837 | 6.388837 | 6.388837 | 6.388837 | +0.000000 [+0.000000, +0.000000] | +0.000000 [+0.000000, +0.000000] | +0.000000 [+0.000000, +0.000000] |
| First 25 | Average | 6.388837 | 6.388837 | 6.388837 | 6.388837 | +0.000000 [+0.000000, +0.000000] | +0.000000 [+0.000000, +0.000000] | +0.000000 [+0.000000, +0.000000] |

## Does retaining earlier evidence help?

The two controls retain only the newest two historical segments per donor or keep the first pair throughout. They encounter the same segments and discard data. This is a diagnostic about retained evidence. It cannot establish retention of old capabilities. The number after each mean saving counts strict wins by accumulation out of 2,520 schedules.

| Objective | Against | R1 | R2 | R3 | R4 |
| --- | --- | ---: | ---: | ---: | ---: |
| Prefix mean | Last pair | +0.000000 (0) | -0.000718 (1,020) | -0.000977 (978) | -0.001023 (990) |
| Prefix mean | First pair | +0.000000 (0) | -0.000718 (1,020) | -0.000977 (978) | -0.001023 (990) |
| 200 bytes | Last pair | +0.000000 (0) | -0.005794 (900) | -0.006868 (870) | -0.006243 (1,080) |
| 200 bytes | First pair | +0.000000 (0) | -0.005794 (900) | -0.006868 (870) | -0.006243 (1,080) |
| Last 100 | Last pair | +0.000000 (0) | -0.015227 (1,098) | -0.017674 (954) | -0.015661 (1,260) |
| Last 100 | First pair | +0.000000 (0) | -0.015227 (1,098) | -0.017674 (954) | -0.015661 (1,260) |
| First 25 | Last pair | +0.000000 (0) | +0.000000 (0) | +0.000000 (0) | +0.000000 (0) |
| First 25 | First pair | +0.000000 (0) | +0.000000 (0) | +0.000000 (0) | +0.000000 (0) |

Every pair appears equally often at each position, explaining why the two control means agree even when their individual schedules differ. The final fit is order-invariant. The following table gives the savings of the final Edit fit against eight controls, in bits per byte. Local uses eight recipient segments. Replay refits on disclosed prefixes. Greedy proposes the most recent winner and Exhaustive tests every extension of the active program in each full block. Kernel is the earlier distance control from [Set](../../setread/SCREEN.md). Shuffle swaps the direct and error action rows, Shallow caps depth at one and Direct denies error nodes. The final Edit, Shuffle, Shallow and Direct fits each use 64 donor segments.

| Objective | Local | Replay | Greedy | Exhaustive | Kernel | Shuffle | Shallow | Direct |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | -0.032775 | -0.057407 | -0.040818 | -0.114772 | -0.419316 | +0.045166 | +0.160994 | +0.003160 |
| 200 bytes | -0.099151 | -0.145855 | -0.121455 | -0.133378 | -0.284735 | +0.017080 | +0.318465 | +0.007472 |
| Last 100 | -0.199128 | -0.265344 | -0.241912 | -0.146090 | -0.207411 | -0.084257 | +0.472414 | +0.012937 |
| First 25 | +0.000000 | +0.000000 | +0.000000 | -0.090273 | -0.611155 | +0.000000 | +0.000000 | +0.000000 |

### Controls by omitted destination

Both fits must save bits against every control overall and after omitting each destination in turn, in both windows. Each paired fit uses one segment per donor. Its savings average over 16 seeds corresponding to eight panels used twice. The final fit is fixed across schedules. The row labelled None includes all nine destinations. Each entry gives a saving in bits per byte.

#### First 25 bytes

| Omitted | R4 vs local | R4 vs replay | R4 vs greedy | R4 vs exhaustive | R4 vs kernel | R4 vs shuffle | R4 vs shallow | R4 vs direct |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| None | +0.000000 | +0.000000 | +0.000000 | -0.090273 | -0.611155 | +0.000000 | +0.000000 | +0.000000 |
| Speech | +0.000000 | +0.000000 | +0.000000 | -0.079384 | -0.614935 | +0.000000 | +0.000000 | +0.000000 |
| ECG | +0.000000 | +0.000000 | +0.000000 | -0.073236 | -0.620658 | +0.000000 | +0.000000 | +0.000000 |
| EEG | +0.000000 | +0.000000 | +0.000000 | -0.083086 | -0.442350 | +0.000000 | +0.000000 | +0.000000 |
| Weather | +0.000000 | +0.000000 | +0.000000 | -0.115126 | -0.710644 | +0.000000 | +0.000000 | +0.000000 |
| Microscopy | +0.000000 | +0.000000 | +0.000000 | -0.080206 | -0.433013 | +0.000000 | +0.000000 | +0.000000 |
| Astronomy | +0.000000 | +0.000000 | +0.000000 | -0.088098 | -0.649800 | +0.000000 | +0.000000 | +0.000000 |
| Seismogram | +0.000000 | +0.000000 | +0.000000 | -0.099489 | -0.673558 | +0.000000 | +0.000000 | +0.000000 |
| Satellite | +0.000000 | +0.000000 | +0.000000 | -0.092275 | -0.648285 | +0.000000 | +0.000000 | +0.000000 |
| Multilingual | +0.000000 | +0.000000 | +0.000000 | -0.101556 | -0.707156 | +0.000000 | +0.000000 | +0.000000 |

| Omitted | Paired vs local | Paired vs replay | Paired vs greedy | Paired vs exhaustive | Paired vs kernel | Paired vs shuffle | Paired vs shallow | Paired vs direct |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| None | +0.000000 | +0.000000 | +0.000000 | -0.090273 | -0.611155 | +0.000000 | +0.000000 | +0.000000 |
| Speech | +0.000000 | +0.000000 | +0.000000 | -0.079384 | -0.614935 | +0.000000 | +0.000000 | +0.000000 |
| ECG | +0.000000 | +0.000000 | +0.000000 | -0.073236 | -0.620658 | +0.000000 | +0.000000 | +0.000000 |
| EEG | +0.000000 | +0.000000 | +0.000000 | -0.083086 | -0.442350 | +0.000000 | +0.000000 | +0.000000 |
| Weather | +0.000000 | +0.000000 | +0.000000 | -0.115126 | -0.710644 | +0.000000 | +0.000000 | +0.000000 |
| Microscopy | +0.000000 | +0.000000 | +0.000000 | -0.080206 | -0.433013 | +0.000000 | +0.000000 | +0.000000 |
| Astronomy | +0.000000 | +0.000000 | +0.000000 | -0.088098 | -0.649800 | +0.000000 | +0.000000 | +0.000000 |
| Seismogram | +0.000000 | +0.000000 | +0.000000 | -0.099489 | -0.673558 | +0.000000 | +0.000000 | +0.000000 |
| Satellite | +0.000000 | +0.000000 | +0.000000 | -0.092275 | -0.648285 | +0.000000 | +0.000000 | +0.000000 |
| Multilingual | +0.000000 | +0.000000 | +0.000000 | -0.101556 | -0.707156 | +0.000000 | +0.000000 | +0.000000 |

#### Last 100 bytes

| Omitted | R4 vs local | R4 vs replay | R4 vs greedy | R4 vs exhaustive | R4 vs kernel | R4 vs shuffle | R4 vs shallow | R4 vs direct |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| None | -0.199128 | -0.265344 | -0.241912 | -0.146090 | -0.207411 | -0.084257 | +0.472414 | +0.012937 |
| Speech | -0.224019 | -0.288692 | -0.284136 | -0.176336 | -0.282701 | -0.106774 | +0.450132 | -0.008579 |
| ECG | -0.224019 | -0.288471 | -0.277596 | -0.170640 | -0.250024 | -0.108857 | +0.383875 | +0.014554 |
| EEG | -0.220385 | -0.309367 | -0.262546 | -0.217232 | -0.256580 | -0.117321 | +0.410091 | +0.014554 |
| Weather | -0.222487 | -0.295441 | -0.262325 | -0.162987 | -0.244417 | -0.099495 | +0.525638 | +0.016086 |
| Microscopy | +0.039868 | -0.021035 | -0.033453 | +0.074347 | +0.031704 | +0.113734 | +0.462977 | +0.014554 |
| Astronomy | -0.224019 | -0.300160 | -0.272151 | -0.164594 | -0.277671 | -0.094776 | +0.521795 | +0.010835 |
| Seismogram | -0.220898 | -0.315295 | -0.270788 | -0.182566 | -0.246622 | -0.091911 | +0.534813 | +0.014453 |
| Satellite | -0.242132 | -0.270346 | -0.248884 | -0.141736 | -0.098750 | -0.089898 | +0.500029 | +0.025422 |
| Multilingual | -0.254059 | -0.299285 | -0.265330 | -0.173064 | -0.241640 | -0.163013 | +0.462375 | +0.014554 |

| Omitted | Paired vs local | Paired vs replay | Paired vs greedy | Paired vs exhaustive | Paired vs kernel | Paired vs shuffle | Paired vs shallow | Paired vs direct |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| None | -0.155665 | -0.221881 | -0.198450 | -0.102627 | -0.163949 | +0.031703 | +0.489649 | +0.016006 |
| Speech | -0.175123 | -0.239797 | -0.235241 | -0.127441 | -0.233806 | +0.023681 | +0.469522 | +0.003549 |
| ECG | -0.159526 | -0.223979 | -0.213103 | -0.106148 | -0.185531 | +0.031060 | +0.418862 | +0.017902 |
| EEG | -0.166561 | -0.255543 | -0.208722 | -0.163408 | -0.202756 | -0.003437 | +0.420123 | +0.018007 |
| Weather | -0.175070 | -0.248025 | -0.214908 | -0.115571 | -0.197001 | +0.030740 | +0.546886 | +0.019226 |
| Microscopy | +0.023167 | -0.037736 | -0.050154 | +0.057646 | +0.015003 | +0.110564 | +0.457395 | +0.006093 |
| Astronomy | -0.174479 | -0.250620 | -0.222611 | -0.115054 | -0.228131 | +0.035136 | +0.541831 | +0.015788 |
| Seismogram | -0.175096 | -0.269492 | -0.224986 | -0.136763 | -0.200820 | +0.034098 | +0.551162 | +0.015735 |
| Satellite | -0.196035 | -0.224249 | -0.202787 | -0.095640 | -0.052653 | +0.037061 | +0.516942 | +0.026076 |
| Multilingual | -0.202264 | -0.247490 | -0.213534 | -0.121269 | -0.189844 | -0.013572 | +0.484123 | +0.021681 |

### Without weather as a destination

Omit the recipient on the later weather period and retain original training histories. Gains average over all orders. The final fit is identical across orders.

| Objective | Sustained | R1 → R2 | R2 → R3 | R3 → R4 | R4 vs local | R4 vs replay | R4 vs greedy | R4 vs exhaustive | R4 vs kernel | R4 vs shuffle | R4 vs shallow | R4 vs direct |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | 7 | -0.000768 | +0.000261 | +0.000016 | -0.035567 | -0.063517 | -0.044042 | -0.137621 | -0.486360 | +0.050138 | +0.180257 | +0.004860 |
| 200 bytes | 11 | -0.006458 | -0.000209 | +0.000825 | -0.109729 | -0.161998 | -0.131483 | -0.153575 | -0.330951 | +0.016973 | +0.355470 | +0.010222 |
| Last 100 | 7 | -0.017069 | -0.001409 | +0.002428 | -0.222487 | -0.295441 | -0.262325 | -0.162987 | -0.244417 | -0.099495 | +0.525638 | +0.016086 |
| First 25 | 0 | +0.000000 | +0.000000 | +0.000000 | +0.000000 | +0.000000 | +0.000000 | -0.115126 | -0.710644 | +0.000000 | +0.000000 | +0.000000 |

## Repeated behavior

A joint rule is the ordered vector of nine proposal table digests. Joint programs compare the actual active trees across widths and blocks. A joint path is the corresponding vector of full forecast digests. Per-home counts sum distinct entries within each home.

| Round | Subsets | Policies | Joint rules | Joint programs | Joint paths | Per-home policies | Per-home programs | Per-home paths |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 28 | 252 | 28 | 28 | 28 | 252 | 199 | 68 |
| 2 | 70 | 630 | 70 | 70 | 65 | 630 | 266 | 69 |
| 3 | 28 | 252 | 28 | 28 | 17 | 252 | 95 | 28 |
| 4 | 1 | 9 | 1 | 1 | 1 | 9 | 9 | 9 |

## Computation and interpretation

The [screen](../SCREEN.md) adopts the [original schedules](../../merging/ORDER.md). The robustness check requires more than half the schedules to have sustained gains, positive average gains at all three transitions and a positive mean round-four advantage over the newest pair, including every single-home omission. The spent queries remain exploratory. This analysis cannot authorize a learner.

The primary receipt includes 1,143 destination fits for 127 even subsets. Every subset contributes the same number of segments from each of the eight donors. The 2,520 schedules and controls use lookup without additional forecast generation. Every comparison uses a common exact grid for the archived binary64 prefix costs. The 25, 100 and 200-byte prices have weights 8, 2 and 1 before division by 600. This calculation used 1.97 CPU seconds and 1.99 elapsed seconds including the public primary audit. No new native steps or observations. Recomputing all schedules requires only the public archive.

[Receipt](order.json) · [Code](../order.py) · [Tests](../../tests/test_edits_order.py)
