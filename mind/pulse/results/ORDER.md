# Does the order of experience change how Pulse learns?

Pulse **missed the joint requirement** against all eight controls. Each check requires strictly positive savings against every control both overall and after omitting each destination.

| Historical fit | First 25 bytes | Last 100 bytes |
| --- | --- | --- |
| Paired | missed | missed |
| Final | missed | missed |

The mean prefix loss **missed the registered robustness criterion**. The original order missed the requirement for three sustained gains. Each of 2,520 orders adds a pair of historical segments from every donor per round. The order within a pair is immaterial. All four-round fits receive exactly the same evidence. No order can change eligibility or replace the original chronology.

## How many orders improve?

Positive requires three strict gains. Sustained also requires each gain to be at least as large as the preceding one. Endpoint counts a lower loss in round four than in round one. At least original compares that endpoint saving with the observed one, including ties. Brackets give the minimum and maximum count after dropping any one destination from scoring.

| Objective | Positive | Sustained | Endpoint | At least original |
| --- | ---: | ---: | ---: | ---: |
| Prefix mean | 479 [303, 539] | 40 [30, 73] | 1,620 [1,440, 1,800] | 2,520 [2,430, 2,520] |
| 200 bytes | 401 [175, 543] | 44 [6, 74] | 1,530 [1,440, 1,890] | 2,520 [2,430, 2,520] |
| Last 100 | 286 [102, 387] | 30 [13, 35] | 1,620 [1,350, 1,800] | 2,520 [2,430, 2,520] |
| First 25 | 466 [288, 573] | 56 [23, 76] | 1,620 [1,530, 1,800] | 2,430 [2,250, 2,520] |

These are finite sensitivities. The observations overlap across schedules and real time segments may differ systematically. Counts describe the archived segments and fixed queries. They give no independent replication or significance level.

## Raw loss in bits per byte

Prefix mean gives the 25, 100 and 200-byte rates equal weight. Pulse pools counts of completed movements and state transitions before normalizing the rows. Recipients start with a fresh state and update it as they observe new bits. The other rates isolate the complete query, its final half and its first 25 bytes. Positive gains indicate lower cost. Brackets span the nine single-destination omissions.

| Objective | Order | R1 | R2 | R3 | R4 | R1 → R2 | R2 → R3 | R3 → R4 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | Original | 6.209456 | 6.244971 | 6.248751 | 6.238215 | -0.035515 [-0.042180, -0.025162] | -0.003780 [-0.012499, +0.001783] | +0.010537 [+0.005752, +0.014311] |
| Prefix mean | Average | 6.250857 | 6.245678 | 6.243765 | 6.238215 | +0.005179 [+0.003367, +0.007239] | +0.001913 [+0.000329, +0.002748] | +0.005551 [+0.001366, +0.010373] |
| 200 bytes | Original | 6.240266 | 6.275694 | 6.278682 | 6.272521 | -0.035428 [-0.043079, -0.028270] | -0.002988 [-0.008422, +0.003507] | +0.006161 [-0.000163, +0.010605] |
| 200 bytes | Average | 6.283417 | 6.277841 | 6.274626 | 6.272521 | +0.005576 [+0.003840, +0.007491] | +0.003215 [+0.001669, +0.004013] | +0.002105 [-0.003291, +0.008263] |
| Last 100 | Original | 6.169509 | 6.206442 | 6.209182 | 6.207943 | -0.036932 [-0.043883, -0.029604] | -0.002740 [-0.008133, +0.004792] | +0.001239 [-0.002168, +0.005457] |
| Last 100 | Average | 6.217370 | 6.211999 | 6.207980 | 6.207943 | +0.005370 [+0.003681, +0.007153] | +0.004020 [+0.002429, +0.005005] | +0.000037 [-0.005702, +0.005193] |
| First 25 | Original | 6.077079 | 6.114274 | 6.119390 | 6.105023 | -0.037195 [-0.045612, -0.021816] | -0.005116 [-0.019859, +0.004063] | +0.014367 [+0.009008, +0.016899] |
| First 25 | Average | 6.119688 | 6.115509 | 6.115397 | 6.105023 | +0.004179 [+0.001645, +0.006262] | +0.000112 [-0.001371, +0.000867] | +0.010374 [+0.007894, +0.013355] |

## Does retaining earlier evidence help?

The two controls retain only the newest two historical segments per donor or keep the first pair throughout. They encounter the same segments and discard data. This is a diagnostic about retained evidence. It cannot establish retention of old capabilities. The number after each mean saving counts strict wins by accumulation out of 2,520 schedules.

| Objective | Against | R1 | R2 | R3 | R4 |
| --- | --- | ---: | ---: | ---: | ---: |
| Prefix mean | Last pair | +0.000000 (0) | +0.005179 (1,500) | +0.007091 (1,548) | +0.012642 (1,620) |
| Prefix mean | First pair | +0.000000 (0) | +0.005179 (1,500) | +0.007091 (1,548) | +0.012642 (1,620) |
| 200 bytes | Last pair | +0.000000 (0) | +0.005576 (1,548) | +0.008791 (1,626) | +0.010896 (1,530) |
| 200 bytes | First pair | +0.000000 (0) | +0.005576 (1,548) | +0.008791 (1,626) | +0.010896 (1,530) |
| Last 100 | Last pair | +0.000000 (0) | +0.005370 (1,524) | +0.009390 (1,656) | +0.009427 (1,620) |
| Last 100 | First pair | +0.000000 (0) | +0.005370 (1,524) | +0.009390 (1,656) | +0.009427 (1,620) |
| First 25 | Last pair | +0.000000 (0) | +0.004179 (1,458) | +0.004291 (1,398) | +0.014665 (1,620) |
| First 25 | First pair | +0.000000 (0) | +0.004179 (1,458) | +0.004291 (1,398) | +0.014665 (1,620) |

Every pair appears equally often at each position, explaining why the two control means agree even when their individual schedules differ. The final fit is order-invariant. The following table gives the savings of the final Pulse fit against eight controls, in bits per byte. Local uses eight recipient segments. Replay refits at completed block boundaries. Level learns the raw values of each private coordinate. Blend mixes five private alternatives. Axis uses four recent changes as its memory address in [Horizon](../../horizon/SCREEN.md). Shuffled reorders the historical movements before fitting transitions. Independent tracks each coordinate separately. Reset forgets the state between blocks. The final Pulse, Shuffled, Independent and Reset fits each use 64 donor segments.

| Objective | Local | Replay | Level | Blend | Axis | Shuffled | Independent | Reset |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | -0.192663 | -0.282561 | -0.034460 | -0.516741 | -0.641155 | +0.029735 | +0.073418 | +0.171720 |
| 200 bytes | -0.226294 | -0.690273 | -0.182527 | -0.862183 | -0.958340 | +0.030117 | +0.048046 | +0.168624 |
| Last 100 | -0.257267 | -0.971954 | -0.198527 | -1.080308 | -1.241669 | +0.030394 | +0.082830 | +0.180530 |
| First 25 | -0.156376 | +0.251183 | +0.245675 | -0.043981 | -0.290115 | +0.029249 | +0.158946 | +0.189819 |

### Controls by omitted destination

Both fits must save bits against every control overall and after omitting each destination in turn, in both windows. Each paired fit uses one segment per donor. Its savings average over 16 seeds corresponding to eight panels used twice. The final fit is fixed across schedules. The row labelled None includes all nine destinations. Each entry gives a saving in bits per byte.

#### First 25 bytes

| Omitted | R4 vs local | R4 vs replay | R4 vs level | R4 vs blend | R4 vs axis | R4 vs shuffled | R4 vs independent | R4 vs reset |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| None | -0.156376 | +0.251183 | +0.245675 | -0.043981 | -0.290115 | +0.029249 | +0.158946 | +0.189819 |
| Speech | -0.249196 | +0.303745 | +0.275947 | -0.025741 | -0.319591 | +0.031894 | +0.224896 | +0.211077 |
| ECG | -0.225166 | +0.202624 | +0.223533 | -0.063545 | -0.192411 | +0.031607 | +0.168035 | +0.199642 |
| EEG | -0.234401 | +0.257021 | +0.239038 | +0.009416 | -0.381174 | +0.031764 | +0.188192 | +0.201900 |
| Weather | -0.029239 | +0.158975 | +0.212014 | -0.119569 | -0.297428 | +0.033028 | +0.209930 | +0.201565 |
| Microscopy | +0.011454 | +0.255883 | +0.098110 | -0.070629 | -0.323357 | +0.006884 | +0.017684 | +0.119700 |
| Astronomy | -0.044668 | +0.264027 | +0.340225 | +0.002755 | -0.206759 | +0.035048 | +0.198059 | +0.209167 |
| Seismogram | -0.172187 | +0.285186 | +0.282064 | -0.046307 | -0.371475 | +0.033794 | +0.170629 | +0.214996 |
| Satellite | -0.168717 | +0.283898 | +0.237433 | -0.048245 | -0.399017 | +0.034835 | +0.226211 | +0.222167 |
| Multilingual | -0.295263 | +0.249286 | +0.302709 | -0.033965 | -0.119827 | +0.024390 | +0.026882 | +0.128151 |

| Omitted | Paired vs local | Paired vs replay | Paired vs level | Paired vs blend | Paired vs axis | Paired vs shuffled | Paired vs independent | Paired vs reset |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| None | -0.185293 | +0.222266 | +0.216758 | -0.072898 | -0.319032 | +0.033215 | +0.167160 | +0.195124 |
| Speech | -0.279043 | +0.273898 | +0.246100 | -0.055587 | -0.349437 | +0.037320 | +0.237377 | +0.217998 |
| ECG | -0.245151 | +0.182639 | +0.203548 | -0.083529 | -0.212395 | +0.035741 | +0.176094 | +0.206458 |
| EEG | -0.263317 | +0.228105 | +0.210123 | -0.019499 | -0.410089 | +0.036098 | +0.192048 | +0.207853 |
| Weather | -0.062221 | +0.125993 | +0.179032 | -0.152551 | -0.330410 | +0.036441 | +0.210009 | +0.206076 |
| Microscopy | -0.016003 | +0.228426 | +0.070652 | -0.098086 | -0.350815 | +0.009114 | +0.031929 | +0.121146 |
| Astronomy | -0.078055 | +0.230640 | +0.306838 | -0.030632 | -0.240146 | +0.038240 | +0.206281 | +0.216831 |
| Seismogram | -0.201558 | +0.255814 | +0.252692 | -0.075679 | -0.400847 | +0.038083 | +0.182637 | +0.220437 |
| Satellite | -0.203408 | +0.249207 | +0.202742 | -0.082935 | -0.433708 | +0.039489 | +0.232307 | +0.227904 |
| Multilingual | -0.318878 | +0.225672 | +0.279094 | -0.057579 | -0.143442 | +0.028406 | +0.035756 | +0.131413 |

#### Last 100 bytes

| Omitted | R4 vs local | R4 vs replay | R4 vs level | R4 vs blend | R4 vs axis | R4 vs shuffled | R4 vs independent | R4 vs reset |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| None | -0.257267 | -0.971954 | -0.198527 | -1.080308 | -1.241669 | +0.030394 | +0.082830 | +0.180530 |
| Speech | -0.327376 | -0.966006 | -0.226224 | -1.080151 | -1.351083 | +0.033593 | +0.145075 | +0.197013 |
| ECG | -0.371003 | -0.881503 | -0.176612 | -1.000696 | -1.128405 | +0.032814 | +0.098826 | +0.188975 |
| EEG | -0.353878 | -0.894878 | -0.071925 | -1.014163 | -1.126684 | +0.032910 | +0.103759 | +0.190513 |
| Weather | -0.148459 | -0.994812 | -0.080483 | -1.072487 | -1.257628 | +0.034290 | +0.109462 | +0.188957 |
| Microscopy | -0.100438 | -0.921476 | -0.607786 | -1.043374 | -1.189831 | +0.006251 | -0.016817 | +0.105888 |
| Astronomy | -0.131171 | -0.943890 | -0.012825 | -1.004829 | -1.196743 | +0.033833 | +0.143761 | +0.191815 |
| Seismogram | -0.279762 | -1.076222 | -0.171105 | -1.163110 | -1.382326 | +0.033977 | +0.096971 | +0.202363 |
| Satellite | -0.220932 | -1.017468 | -0.227187 | -1.139367 | -1.269112 | +0.035005 | +0.051427 | +0.196114 |
| Multilingual | -0.382387 | -1.051335 | -0.212592 | -1.204597 | -1.273210 | +0.030876 | +0.013011 | +0.163128 |

| Omitted | Paired vs local | Paired vs replay | Paired vs level | Paired vs blend | Paired vs axis | Paired vs shuffled | Paired vs independent | Paired vs reset |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| None | -0.283131 | -0.997818 | -0.224390 | -1.106172 | -1.267533 | +0.032786 | +0.098935 | +0.177835 |
| Speech | -0.355994 | -0.994624 | -0.254842 | -1.108769 | -1.379701 | +0.036584 | +0.164227 | +0.196916 |
| ECG | -0.387064 | -0.897563 | -0.192672 | -1.016756 | -1.144466 | +0.035154 | +0.116287 | +0.186700 |
| EEG | -0.379259 | -0.920260 | -0.097306 | -1.039544 | -1.152065 | +0.035603 | +0.118595 | +0.188329 |
| Weather | -0.175526 | -1.021879 | -0.107550 | -1.099554 | -1.284694 | +0.035823 | +0.123972 | +0.184115 |
| Microscopy | -0.124913 | -0.945951 | -0.632261 | -1.067849 | -1.214306 | +0.007295 | -0.004168 | +0.102262 |
| Astronomy | -0.163788 | -0.976507 | -0.045442 | -1.037446 | -1.229361 | +0.035566 | +0.155815 | +0.189969 |
| Seismogram | -0.309293 | -1.105753 | -0.200636 | -1.192641 | -1.411857 | +0.036272 | +0.115222 | +0.198795 |
| Satellite | -0.245636 | -1.042172 | -0.251891 | -1.164071 | -1.293816 | +0.039388 | +0.069314 | +0.194679 |
| Multilingual | -0.406708 | -1.075656 | -0.236913 | -1.228918 | -1.297531 | +0.033390 | +0.031149 | +0.158748 |

### Without weather as a destination

Omit the recipient on the later weather period and retain original training histories. Gains average over all orders. The final fit is identical across orders.

| Objective | Sustained | R1 → R2 | R2 → R3 | R3 → R4 | R4 vs local | R4 vs replay | R4 vs level | R4 vs blend | R4 vs axis | R4 vs shuffled | R4 vs independent | R4 vs reset |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | 31 | +0.004364 | +0.002748 | +0.003697 | -0.086449 | -0.356224 | -0.019236 | -0.565160 | -0.644186 | +0.033565 | +0.100919 | +0.179958 |
| 200 bytes | 34 | +0.004685 | +0.004013 | +0.000536 | -0.126189 | -0.740820 | -0.116735 | -0.882800 | -0.964253 | +0.033985 | +0.067430 | +0.175756 |
| Last 100 | 35 | +0.004798 | +0.004663 | +0.000263 | -0.148459 | -0.994812 | -0.080483 | -1.072487 | -1.257628 | +0.034290 | +0.109462 | +0.188957 |
| First 25 | 67 | +0.003835 | +0.000867 | +0.009746 | -0.029239 | +0.158975 | +0.212014 | -0.119569 | -0.297428 | +0.033028 | +0.209930 | +0.201565 |

## Repeated behavior

Each fit specifies a pair of emission and transition tables per width. Width paths record the three forecast sequences before mixing. Mixed paths record the final issued codes. Joint counts compare the ordered vector of nine home digests. Per-home counts sum the distinct entries within each home.

| Round | Subsets | Fits | Joint fits | Joint width paths | Joint mixed paths | Per-home fits | Per-home width paths | Per-home mixed paths |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 28 | 252 | 28 | 28 | 28 | 252 | 252 | 252 |
| 2 | 70 | 630 | 70 | 70 | 70 | 630 | 630 | 630 |
| 3 | 28 | 252 | 28 | 28 | 28 | 252 | 252 | 252 |
| 4 | 1 | 9 | 1 | 1 | 1 | 9 | 9 | 9 |

## Computation and interpretation

The [screen](../SCREEN.md) adopts the [original schedules](../../merging/ORDER.md). The robustness check requires more than half the schedules to have sustained gains, positive average gains at all three transitions and a positive mean round-four advantage over the newest pair, including every single-home omission. The spent queries remain exploratory. This analysis cannot authorize a learner.

The primary receipt includes 1,143 destination fits for 127 even subsets. Every subset contributes the same number of segments from each of the eight donors. The 2,520 schedules and controls use lookup without additional forecast generation. Every comparison uses a common exact grid for the archived binary64 prefix costs. The 25, 100 and 200-byte prices have weights 8, 2 and 1 before division by 600. This calculation used 1.39 CPU seconds and 1.40 elapsed seconds including the public primary audit. No new native steps or observations. Recomputing all schedules requires only the public archive.

[Receipt](order.json) · [Code](../order.py) · [Tests](../../tests/test_pulse_order.py)
