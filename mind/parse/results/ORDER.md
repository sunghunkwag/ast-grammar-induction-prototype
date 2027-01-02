# Does the order of experience change how Parse learns?

Parse **missed the joint requirement** against all eight controls. Each check requires strictly positive savings against every control both overall and after omitting each destination.

| Historical fit | First 25 bytes | Last 100 bytes |
| --- | --- | --- |
| Paired | missed | missed |
| Final | missed | missed |

The mean prefix loss **missed the registered robustness criterion**. The original order missed the requirement for three sustained gains. Each of 2,520 orders adds a pair of historical segments from every donor per round. The order within a pair is immaterial. All four-round fits receive exactly the same evidence. No order can change eligibility or replace the original chronology.

## How many orders improve?

Positive requires three strict gains. Sustained also requires each gain to be at least as large as the preceding one. Endpoint counts a lower loss in round four than in round one. At least original compares that endpoint saving with the observed one, including ties. Brackets give the minimum and maximum count after dropping any one destination from scoring.

| Objective | Positive | Sustained | Endpoint | At least original |
| --- | ---: | ---: | ---: | ---: |
| Prefix mean | 576 [459, 600] | 3 [0, 26] | 1,530 [1,170, 1,530] | 1,710 [1,440, 2,250] |
| 200 bytes | 539 [409, 610] | 4 [0, 33] | 1,440 [1,350, 1,530] | 2,070 [1,710, 2,340] |
| Last 100 | 393 [349, 535] | 22 [2, 36] | 1,530 [1,440, 1,710] | 2,070 [1,890, 2,160] |
| First 25 | 499 [429, 505] | 10 [7, 25] | 1,890 [1,440, 1,890] | 1,800 [1,080, 1,890] |

These are finite sensitivities. The observations overlap across schedules and real time segments may differ systematically. Counts describe the archived segments and fixed queries. They give no independent replication or significance level.

## Raw loss in bits per byte

Prefix mean gives the 25, 100 and 200-byte rates equal weight. Each historical fit pools expected production counts from closed roots. Parse shares the fitted grammar and keeps terminal observations private. The other rates isolate the complete query, its final half and its first 25 bytes. Positive gains indicate lower cost. Brackets span the nine single-destination omissions.

| Objective | Order | R1 | R2 | R3 | R4 | R1 → R2 | R2 → R3 | R3 → R4 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | Original | 6.073800 | 6.075305 | 6.074575 | 6.074392 | -0.001505 [-0.002019, -0.001121] | +0.000730 [+0.000458, +0.001013] | +0.000183 [-0.000196, +0.000452] |
| Prefix mean | Average | 6.075345 | 6.074826 | 6.074712 | 6.074392 | +0.000519 [+0.000443, +0.000617] | +0.000113 [+0.000088, +0.000142] | +0.000320 [+0.000216, +0.000465] |
| 200 bytes | Original | 5.849590 | 5.852409 | 5.851805 | 5.851376 | -0.002820 [-0.003298, -0.002071] | +0.000604 [+0.000342, +0.000985] | +0.000429 [+0.000023, +0.000709] |
| 200 bytes | Average | 5.852431 | 5.851843 | 5.851668 | 5.851376 | +0.000588 [+0.000517, +0.000698] | +0.000175 [+0.000153, +0.000206] | +0.000292 [+0.000179, +0.000453] |
| Last 100 | Original | 5.580585 | 5.584938 | 5.584882 | 5.584078 | -0.004353 [-0.004832, -0.003503] | +0.000056 [-0.000276, +0.000489] | +0.000804 [+0.000187, +0.001169] |
| Last 100 | Average | 5.585182 | 5.584589 | 5.584404 | 5.584078 | +0.000593 [+0.000510, +0.000732] | +0.000185 [+0.000150, +0.000242] | +0.000327 [+0.000145, +0.000499] |
| First 25 | Original | 6.253216 | 6.253625 | 6.253192 | 6.253127 | -0.000409 [-0.001045, +0.000248] | +0.000433 [+0.000071, +0.001039] | +0.000066 [-0.000471, +0.000538] |
| First 25 | Average | 6.253925 | 6.253538 | 6.253538 | 6.253127 | +0.000387 [+0.000286, +0.000523] | -0.000000 [-0.000028, +0.000033] | +0.000411 [+0.000283, +0.000525] |

## Does retaining earlier evidence help?

The two controls retain only the newest two historical segments per donor or keep the first pair throughout. They encounter the same segments and discard data. This is a diagnostic about retained evidence. It cannot establish retention of old capabilities. The number after each mean saving counts strict wins by accumulation out of 2,520 schedules.

| Objective | Against | R1 | R2 | R3 | R4 |
| --- | --- | ---: | ---: | ---: | ---: |
| Prefix mean | Last pair | +0.000000 (0) | +0.000519 (1,488) | +0.000633 (1,254) | +0.000953 (1,530) |
| Prefix mean | First pair | +0.000000 (0) | +0.000519 (1,488) | +0.000633 (1,254) | +0.000953 (1,530) |
| 200 bytes | Last pair | +0.000000 (0) | +0.000588 (1,440) | +0.000763 (1,344) | +0.001055 (1,440) |
| 200 bytes | First pair | +0.000000 (0) | +0.000588 (1,440) | +0.000763 (1,344) | +0.001055 (1,440) |
| Last 100 | Last pair | +0.000000 (0) | +0.000593 (1,368) | +0.000778 (1,422) | +0.001105 (1,530) |
| Last 100 | First pair | +0.000000 (0) | +0.000593 (1,368) | +0.000778 (1,422) | +0.001105 (1,530) |
| First 25 | Last pair | +0.000000 (0) | +0.000387 (1,380) | +0.000387 (1,374) | +0.000798 (1,890) |
| First 25 | First pair | +0.000000 (0) | +0.000387 (1,380) | +0.000387 (1,374) | +0.000798 (1,890) |

Every pair appears equally often at each position, explaining why the two control means agree even when their individual schedules differ. The final fit is order-invariant. The following table gives the savings of the final Parse fit against eight controls, in bits per byte. Local uses eight recipient segments. Replay refits on disclosed prefixes. Context predicts each bit from private suffix counts. Blend mixes five private alternatives. Axis uses four recent changes as its memory address in [Horizon](../../horizon/SCREEN.md). Shuffle swaps child types. Flat allows splits only at the root. Leaf disables all splits. The final Parse, Shuffle, Flat and Leaf fits each use 64 donor segments.

| Objective | Local | Replay | Context | Blend | Axis | Shuffle | Flat | Leaf |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | -0.054311 | -0.016114 | +1.758741 | -0.009247 | -0.477333 | +0.001799 | +0.032303 | +0.138848 |
| 200 bytes | -0.061133 | -0.043145 | +1.415764 | -0.038839 | -0.537195 | +0.003276 | +0.019922 | +0.115981 |
| Last 100 | -0.065836 | -0.068358 | +1.241087 | -0.069927 | -0.617804 | +0.003715 | +0.012565 | +0.089965 |
| First 25 | -0.045372 | +0.012736 | +2.270019 | +0.018850 | -0.438219 | -0.000717 | +0.049709 | +0.158567 |

### Controls by omitted destination

Both fits must save bits against every control overall and after omitting each destination in turn, in both windows. Each paired fit uses one segment per donor. Its savings average over 16 seeds corresponding to eight panels used twice. The final fit is fixed across schedules. The row labelled None includes all nine destinations. Each entry gives a saving in bits per byte.

#### First 25 bytes

| Omitted | R4 vs local | R4 vs replay | R4 vs context | R4 vs blend | R4 vs axis | R4 vs shuffle | R4 vs flat | R4 vs leaf |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| None | -0.045372 | +0.012736 | +2.270019 | +0.018850 | -0.438219 | -0.000717 | +0.049709 | +0.158567 |
| Speech | -0.034405 | +0.016401 | +2.296240 | +0.030630 | -0.401125 | -0.000791 | +0.051657 | +0.163317 |
| ECG | -0.043976 | +0.022602 | +2.382436 | +0.017968 | -0.434378 | +0.001180 | +0.049761 | +0.155092 |
| EEG | -0.048270 | +0.012467 | +2.205598 | +0.007735 | -0.595844 | -0.000142 | +0.058805 | +0.148240 |
| Weather | -0.055620 | +0.013679 | +2.411528 | +0.008948 | -0.408700 | -0.000468 | +0.047666 | +0.161353 |
| Microscopy | -0.044935 | +0.006367 | +1.918724 | +0.012087 | -0.396909 | -0.001158 | +0.046578 | +0.161764 |
| Astronomy | -0.047577 | +0.007663 | +2.466072 | +0.002931 | -0.312330 | -0.001304 | +0.038182 | +0.135678 |
| Seismogram | -0.037449 | +0.009535 | +2.086711 | +0.012300 | -0.495945 | -0.001420 | +0.053214 | +0.155494 |
| Satellite | -0.048708 | +0.013402 | +2.062948 | +0.021297 | -0.532223 | -0.000459 | +0.043127 | +0.156327 |
| Multilingual | -0.047406 | +0.012508 | +2.599917 | +0.055751 | -0.366517 | -0.001893 | +0.058392 | +0.189840 |

| Omitted | Paired vs local | Paired vs replay | Paired vs context | Paired vs blend | Paired vs axis | Paired vs shuffle | Paired vs flat | Paired vs leaf |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| None | -0.047043 | +0.011065 | +2.268348 | +0.017179 | -0.439890 | -0.000439 | +0.050212 | +0.159770 |
| Speech | -0.035846 | +0.014960 | +2.294799 | +0.029189 | -0.402566 | -0.000444 | +0.052013 | +0.164262 |
| ECG | -0.046119 | +0.020459 | +2.380292 | +0.015825 | -0.436521 | +0.001412 | +0.050552 | +0.156751 |
| EEG | -0.050096 | +0.010641 | +2.203772 | +0.005909 | -0.597670 | +0.000170 | +0.059163 | +0.149360 |
| Weather | -0.057581 | +0.011719 | +2.409568 | +0.006988 | -0.410660 | -0.000160 | +0.048257 | +0.162373 |
| Microscopy | -0.046297 | +0.005004 | +1.917361 | +0.010724 | -0.398272 | -0.000941 | +0.046981 | +0.163048 |
| Astronomy | -0.049311 | +0.005929 | +2.464338 | +0.001197 | -0.314065 | -0.001074 | +0.038712 | +0.136850 |
| Seismogram | -0.038942 | +0.008043 | +2.085219 | +0.010808 | -0.497438 | -0.001153 | +0.053718 | +0.156515 |
| Satellite | -0.050387 | +0.011722 | +2.061268 | +0.019617 | -0.533903 | -0.000181 | +0.043610 | +0.157943 |
| Multilingual | -0.048808 | +0.011106 | +2.598515 | +0.054350 | -0.367919 | -0.001580 | +0.058906 | +0.190831 |

#### Last 100 bytes

| Omitted | R4 vs local | R4 vs replay | R4 vs context | R4 vs blend | R4 vs axis | R4 vs shuffle | R4 vs flat | R4 vs leaf |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| None | -0.065836 | -0.068358 | +1.241087 | -0.069927 | -0.617804 | +0.003715 | +0.012565 | +0.089965 |
| Speech | -0.066173 | -0.068278 | +1.200492 | -0.069789 | -0.638499 | +0.003858 | +0.009587 | +0.090332 |
| ECG | -0.063803 | -0.063029 | +0.985687 | -0.064795 | -0.464269 | +0.005406 | +0.013804 | +0.097125 |
| EEG | -0.073004 | -0.073784 | +1.369923 | -0.075549 | -0.573835 | +0.004348 | +0.013786 | +0.085925 |
| Weather | -0.057875 | -0.062455 | +1.412390 | -0.064220 | -0.642010 | +0.003205 | +0.011873 | +0.093063 |
| Microscopy | -0.068720 | -0.076088 | +0.740076 | -0.077853 | -0.494407 | +0.003040 | +0.016122 | +0.076763 |
| Astronomy | -0.062933 | -0.064736 | +1.402535 | -0.066501 | -0.620591 | +0.003620 | +0.012879 | +0.093798 |
| Seismogram | -0.057506 | -0.063137 | +1.296318 | -0.063164 | -0.678226 | +0.002462 | +0.012351 | +0.091709 |
| Satellite | -0.075683 | -0.081880 | +1.330639 | -0.083872 | -0.698317 | +0.004204 | +0.006547 | +0.074404 |
| Multilingual | -0.066825 | -0.061835 | +1.431726 | -0.063601 | -0.750082 | +0.003295 | +0.016131 | +0.106570 |

| Omitted | Paired vs local | Paired vs replay | Paired vs context | Paired vs blend | Paired vs axis | Paired vs shuffle | Paired vs flat | Paired vs leaf |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| None | -0.068139 | -0.070661 | +1.238784 | -0.072230 | -0.620107 | +0.003797 | +0.012896 | +0.091767 |
| Speech | -0.068308 | -0.070413 | +1.198357 | -0.071924 | -0.640634 | +0.003959 | +0.009820 | +0.092086 |
| ECG | -0.066814 | -0.066040 | +0.982676 | -0.067805 | -0.467279 | +0.005427 | +0.014196 | +0.099218 |
| EEG | -0.075316 | -0.076096 | +1.367611 | -0.077861 | -0.576147 | +0.004406 | +0.014117 | +0.087914 |
| Weather | -0.060269 | -0.064848 | +1.409997 | -0.066613 | -0.644404 | +0.003277 | +0.012177 | +0.094830 |
| Microscopy | -0.070798 | -0.078165 | +0.737999 | -0.079930 | -0.496484 | +0.003153 | +0.016457 | +0.078699 |
| Astronomy | -0.065231 | -0.067034 | +1.400237 | -0.068800 | -0.622890 | +0.003681 | +0.013204 | +0.095510 |
| Seismogram | -0.059462 | -0.065093 | +1.294362 | -0.065120 | -0.680182 | +0.002595 | +0.012671 | +0.093123 |
| Satellite | -0.078169 | -0.084366 | +1.328152 | -0.086358 | -0.700804 | +0.004290 | +0.006931 | +0.076225 |
| Multilingual | -0.068887 | -0.063897 | +1.429664 | -0.065662 | -0.752143 | +0.003381 | +0.016490 | +0.108296 |

### Without weather as a destination

Omit the recipient on the later weather period and retain original training histories. Gains average over all orders. The final fit is identical across orders.

| Objective | Sustained | R1 → R2 | R2 → R3 | R3 → R4 | R4 vs local | R4 vs replay | R4 vs context | R4 vs blend | R4 vs axis | R4 vs shuffle | R4 vs flat | R4 vs leaf |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | 26 | +0.000523 | +0.000114 | +0.000465 | -0.054072 | -0.014165 | +1.921895 | -0.011761 | -0.469970 | +0.001677 | +0.031149 | +0.139264 |
| 200 bytes | 0 | +0.000556 | +0.000166 | +0.000453 | -0.054824 | -0.039543 | +1.588850 | -0.036150 | -0.547740 | +0.002901 | +0.019218 | +0.116501 |
| Last 100 | 16 | +0.000531 | +0.000167 | +0.000489 | -0.057875 | -0.062455 | +1.412390 | -0.064220 | -0.642010 | +0.003205 | +0.011873 | +0.093063 |
| First 25 | 7 | +0.000434 | +0.000012 | +0.000525 | -0.055620 | +0.013679 | +2.411528 | +0.008948 | -0.408700 | -0.000468 | +0.047666 | +0.161353 |

## Repeated behavior

A joint grammar is the ordered vector of nine grammar digests. Likelihoods compare the exact observed likelihood numerators for each completed root across the query. They omit the intermediate forecasts. A joint path is the corresponding vector of full forecast digests. Per-home counts sum distinct entries within each home.

| Round | Subsets | Grammars | Joint grammars | Joint likelihoods | Joint paths | Per-home grammars | Per-home likelihoods | Per-home paths |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 28 | 252 | 28 | 28 | 28 | 252 | 252 | 252 |
| 2 | 70 | 630 | 70 | 70 | 70 | 630 | 630 | 630 |
| 3 | 28 | 252 | 28 | 28 | 28 | 252 | 252 | 252 |
| 4 | 1 | 9 | 1 | 1 | 1 | 9 | 9 | 9 |

## Computation and interpretation

The [screen](../SCREEN.md) adopts the [original schedules](../../merging/ORDER.md). The robustness check requires more than half the schedules to have sustained gains, positive average gains at all three transitions and a positive mean round-four advantage over the newest pair, including every single-home omission. The spent queries remain exploratory. This analysis cannot authorize a learner.

The primary receipt includes 1,143 destination fits for 127 even subsets. Every subset contributes the same number of segments from each of the eight donors. The 2,520 schedules and controls use lookup without additional forecast generation. Every comparison uses a common exact grid for the archived binary64 prefix costs. The 25, 100 and 200-byte prices have weights 8, 2 and 1 before division by 600. This calculation used 1.36 CPU seconds and 1.38 elapsed seconds including the public primary audit. No new native steps or observations. Recomputing all schedules requires only the public archive.

[Receipt](order.json) · [Code](../order.py) · [Tests](../../tests/test_parse_order.py)
