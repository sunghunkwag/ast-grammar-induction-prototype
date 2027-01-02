# Does the order of experience change how Horizon learns?

Horizon **missed the joint requirement** against all eight controls. Each check requires strictly positive savings against every control both overall and after omitting each destination.

| Historical fit | First 25 bytes | Last 100 bytes |
| --- | --- | --- |
| Paired | missed | missed |
| Final | missed | missed |

The mean prefix loss **missed the registered robustness criterion**. The original order missed the requirement for three sustained gains. Each of 2,520 orders adds a pair of historical segments from every donor per round. The order within a pair is immaterial. All four-round fits receive exactly the same evidence. No order can change eligibility or replace the original chronology.

## How many orders improve?

Positive requires three strict gains. Sustained also requires each gain to be at least as large as the preceding one. Endpoint counts a lower loss in round four than in round one. At least original compares that endpoint saving with the observed one, including ties. Brackets give the minimum and maximum count after dropping any one destination from scoring.

| Objective | Positive | Sustained | Endpoint | At least original |
| --- | ---: | ---: | ---: | ---: |
| Prefix mean | 143 [63, 165] | 19 [8, 24] | 990 [810, 1,080] | 1,260 [1,170, 1,350] |
| 200 bytes | 22 [8, 54] | 4 [0, 7] | 270 [270, 720] | 1,350 [1,260, 1,530] |
| Last 100 | 3 [0, 17] | 0 [0, 2] | 90 [0, 180] | 1,350 [1,080, 1,710] |
| First 25 | 197 [62, 248] | 30 [3, 49] | 1,260 [900, 1,530] | 1,170 [630, 1,440] |

These are finite sensitivities. The observations overlap across schedules and real time segments may differ systematically. Counts describe the archived segments and fixed queries. They give no independent replication or significance level.

## Raw loss in bits per byte

Prefix mean gives the 25, 100 and 200-byte rates equal weight. Each historical fit pools normalized matrices from closed training segments. Horizon transfers the projection onto their four leading directions and keeps observation counts private. The other rates isolate the complete query, its final half and its first 25 bytes. Positive gains indicate lower cost. Brackets span the nine single-destination omissions.

| Objective | Order | R1 | R2 | R3 | R4 | R1 → R2 | R2 → R3 | R3 → R4 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | Original | 5.813398 | 5.880527 | 5.883804 | 5.859073 | -0.067129 [-0.084634, +0.004332] | -0.003277 [-0.011562, +0.004456] | +0.024731 [-0.007144, +0.031345] |
| Prefix mean | Average | 5.818048 | 5.823025 | 5.830095 | 5.859073 | -0.004977 [-0.008411, +0.002031] | -0.007070 [-0.012243, +0.001078] | -0.028978 [-0.039057, -0.013232] |
| 200 bytes | Original | 5.500186 | 5.577119 | 5.607949 | 5.573335 | -0.076933 [-0.099319, -0.014122] | -0.030830 [-0.039578, -0.017576] | +0.034614 [+0.007465, +0.043716] |
| 200 bytes | Average | 5.508611 | 5.520721 | 5.532542 | 5.573335 | -0.012109 [-0.015228, -0.004128] | -0.011822 [-0.018606, -0.002858] | -0.040793 [-0.047001, -0.022803] |
| Last 100 | Original | 5.199091 | 5.268151 | 5.298657 | 5.276576 | -0.069060 [-0.093518, -0.022283] | -0.030506 [-0.046919, -0.014849] | +0.022081 [+0.007913, +0.031964] |
| Last 100 | Average | 5.186365 | 5.202111 | 5.220026 | 5.276576 | -0.015746 [-0.019991, -0.008053] | -0.017915 [-0.025129, -0.008584] | -0.056550 [-0.066889, -0.031918] |
| First 25 | Original | 6.138727 | 6.178374 | 6.126221 | 6.133791 | -0.039648 [-0.068884, +0.033079] | +0.052153 [+0.035391, +0.060674] | -0.007570 [-0.035916, +0.017142] |
| First 25 | Average | 6.114676 | 6.109025 | 6.112683 | 6.133791 | +0.005651 [+0.001321, +0.010423] | -0.003658 [-0.006727, +0.003222] | -0.021107 [-0.042994, -0.006980] |

## Does retaining earlier evidence help?

The two controls retain only the newest two historical segments per donor or keep the first pair throughout. They encounter the same segments and discard data. This is a diagnostic about retained evidence. It cannot establish retention of old capabilities. The number after each mean saving counts strict wins by accumulation out of 2,520 schedules.

| Objective | Against | R1 | R2 | R3 | R4 |
| --- | --- | ---: | ---: | ---: | ---: |
| Prefix mean | Last pair | +0.000000 (0) | -0.004977 (1,224) | -0.012047 (1,176) | -0.041025 (990) |
| Prefix mean | First pair | +0.000000 (0) | -0.004977 (1,224) | -0.012047 (1,176) | -0.041025 (990) |
| 200 bytes | Last pair | +0.000000 (0) | -0.012109 (1,098) | -0.023931 (936) | -0.064724 (270) |
| 200 bytes | First pair | +0.000000 (0) | -0.012109 (1,098) | -0.023931 (936) | -0.064724 (270) |
| Last 100 | Last pair | +0.000000 (0) | -0.015746 (1,014) | -0.033661 (810) | -0.090211 (90) |
| Last 100 | First pair | +0.000000 (0) | -0.015746 (1,014) | -0.033661 (810) | -0.090211 (90) |
| First 25 | Last pair | +0.000000 (0) | +0.005651 (1,410) | +0.001993 (1,416) | -0.019114 (1,260) |
| First 25 | First pair | +0.000000 (0) | +0.005651 (1,410) | +0.001993 (1,416) | -0.019114 (1,260) |

Every pair appears equally often at each position, explaining why the two control means agree even when their individual schedules differ. The final fit is order-invariant. The following table gives the savings of the final Horizon fit against eight controls, in bits per byte. Local uses eight recipient segments. Replay refits on disclosed prefixes. Axis uses the four most recent changes directly. Blend mixes five local alternatives using likelihoods of disclosed observations. Kernel is the distance control from [Set](../../setread/SCREEN.md). Permute shifts target sequences relative to training histories. Immediate fits only the first target column. Read uses the learned projection only at retrieval. The final Horizon, Permute, Immediate and Read fits each use 64 donor segments.

| Objective | Local | Replay | Axis | Blend | Kernel | Permute | Immediate | Read |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | -0.088673 | -0.108734 | -0.262013 | -0.349490 | -0.293328 | +0.053905 | +0.013454 | +0.137067 |
| 200 bytes | -0.133897 | -0.078965 | -0.259153 | -0.407660 | -0.223874 | +0.020376 | -0.027167 | +0.183162 |
| Last 100 | -0.175820 | -0.145757 | -0.310303 | -0.491734 | -0.147749 | -0.001712 | -0.047336 | +0.158661 |
| First 25 | -0.040149 | -0.235063 | -0.318883 | -0.317224 | -0.356109 | +0.098875 | +0.074528 | +0.020376 |

### Controls by omitted destination

Both fits must save bits against every control overall and after omitting each destination in turn, in both windows. Each paired fit uses one segment per donor. Its savings average over 16 seeds corresponding to eight panels used twice. The final fit is fixed across schedules. The row labelled None includes all nine destinations. Each entry gives a saving in bits per byte.

#### First 25 bytes

| Omitted | R4 vs local | R4 vs replay | R4 vs axis | R4 vs blend | R4 vs kernel | R4 vs permute | R4 vs immediate | R4 vs read |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| None | -0.040149 | -0.235063 | -0.318883 | -0.317224 | -0.356109 | +0.098875 | +0.074528 | +0.020376 |
| Speech | -0.094321 | -0.251393 | -0.350253 | -0.334861 | -0.349537 | +0.098353 | +0.055820 | +0.014828 |
| ECG | -0.097029 | -0.260833 | -0.337054 | -0.346169 | -0.378482 | +0.055984 | +0.034628 | +0.026262 |
| EEG | -0.037646 | -0.245445 | -0.337971 | -0.343397 | -0.279546 | +0.067180 | +0.067540 | +0.028662 |
| Weather | -0.045035 | -0.242198 | -0.345196 | -0.340504 | -0.407007 | +0.110394 | +0.075860 | +0.027423 |
| Microscopy | +0.023998 | -0.203213 | -0.285320 | -0.293832 | -0.343896 | +0.101530 | +0.083770 | +0.051351 |
| Astronomy | -0.049203 | -0.210230 | -0.278699 | -0.288223 | -0.313570 | +0.134334 | +0.106760 | -0.000350 |
| Seismogram | +0.010394 | -0.223509 | -0.305434 | -0.297942 | -0.325468 | +0.101411 | +0.081834 | +0.055737 |
| Satellite | -0.004961 | -0.246864 | -0.320193 | -0.292944 | -0.356390 | +0.129518 | +0.103275 | +0.043151 |
| Multilingual | -0.067535 | -0.231886 | -0.309830 | -0.317142 | -0.451087 | +0.091170 | +0.061261 | -0.063678 |

| Omitted | Paired vs local | Paired vs replay | Paired vs axis | Paired vs blend | Paired vs kernel | Paired vs permute | Paired vs immediate | Paired vs read |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| None | -0.015781 | -0.210696 | -0.294516 | -0.292856 | -0.331741 | +0.061043 | -0.016252 | +0.020529 |
| Speech | -0.051602 | -0.208675 | -0.307535 | -0.292143 | -0.306819 | +0.069724 | -0.022240 | +0.015199 |
| ECG | -0.064906 | -0.228710 | -0.304931 | -0.314046 | -0.346359 | +0.041146 | -0.031007 | +0.016595 |
| EEG | -0.018483 | -0.226282 | -0.318808 | -0.324234 | -0.260383 | +0.016415 | -0.020925 | +0.019596 |
| Weather | -0.013044 | -0.210207 | -0.313205 | -0.308513 | -0.375016 | +0.078666 | -0.016470 | +0.033125 |
| Microscopy | +0.018987 | -0.208224 | -0.290332 | -0.298844 | -0.348908 | +0.052975 | -0.004438 | +0.023483 |
| Astronomy | -0.020353 | -0.181380 | -0.249849 | -0.259373 | -0.284720 | +0.080222 | -0.012804 | +0.029186 |
| Seismogram | +0.030079 | -0.203824 | -0.285749 | -0.278257 | -0.305782 | +0.074883 | -0.005806 | +0.044792 |
| Satellite | +0.019513 | -0.222390 | -0.295719 | -0.268470 | -0.331915 | +0.076952 | +0.003960 | +0.035768 |
| Multilingual | -0.042218 | -0.206569 | -0.284514 | -0.291826 | -0.425770 | +0.058400 | -0.036540 | -0.032984 |

#### Last 100 bytes

| Omitted | R4 vs local | R4 vs replay | R4 vs axis | R4 vs blend | R4 vs kernel | R4 vs permute | R4 vs immediate | R4 vs read |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| None | -0.175820 | -0.145757 | -0.310303 | -0.491734 | -0.147749 | -0.001712 | -0.047336 | +0.158661 |
| Speech | -0.215527 | -0.184289 | -0.378364 | -0.534357 | -0.212927 | -0.012252 | -0.062361 | +0.148664 |
| ECG | -0.201546 | -0.156565 | -0.322534 | -0.526647 | -0.210513 | -0.005763 | -0.052104 | +0.157947 |
| EEG | -0.177173 | -0.126708 | -0.314429 | -0.518539 | -0.156272 | -0.006640 | -0.069189 | +0.177602 |
| Weather | -0.194467 | -0.153887 | -0.365334 | -0.530683 | -0.114450 | +0.011435 | -0.040344 | +0.156975 |
| Microscopy | -0.097987 | -0.094909 | -0.245829 | -0.449939 | -0.262786 | -0.005219 | -0.040694 | +0.147972 |
| Astronomy | -0.193597 | -0.161313 | -0.352209 | -0.554910 | -0.148417 | +0.011115 | -0.042255 | +0.181198 |
| Seismogram | -0.202151 | -0.194012 | -0.352200 | -0.558519 | -0.157376 | -0.022285 | -0.061386 | +0.155806 |
| Satellite | -0.190082 | -0.146951 | -0.266225 | -0.500848 | -0.014374 | -0.033680 | -0.011432 | +0.144878 |
| Multilingual | -0.109850 | -0.093175 | -0.195600 | -0.251163 | -0.052624 | +0.047885 | -0.046263 | +0.156912 |

| Omitted | Paired vs local | Paired vs replay | Paired vs axis | Paired vs blend | Paired vs kernel | Paired vs permute | Paired vs immediate | Paired vs read |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| None | -0.068175 | -0.038111 | -0.202657 | -0.384088 | -0.040103 | +0.088865 | +0.045780 | +0.306194 |
| Speech | -0.080225 | -0.048987 | -0.243062 | -0.399055 | -0.077625 | +0.072984 | +0.048860 | +0.336938 |
| ECG | -0.083592 | -0.038611 | -0.204580 | -0.408693 | -0.092559 | +0.087486 | +0.048820 | +0.308395 |
| EEG | -0.060930 | -0.010464 | -0.198185 | -0.402295 | -0.040028 | +0.069169 | +0.007265 | +0.293225 |
| Weather | -0.082451 | -0.041870 | -0.253317 | -0.418666 | -0.002433 | +0.089778 | +0.052201 | +0.324369 |
| Microscopy | -0.034599 | -0.031521 | -0.182441 | -0.386551 | -0.199398 | +0.069521 | +0.057762 | +0.257654 |
| Astronomy | -0.078234 | -0.045949 | -0.236846 | -0.439547 | -0.033053 | +0.099138 | +0.053351 | +0.338196 |
| Seismogram | -0.075276 | -0.067137 | -0.225325 | -0.431643 | -0.030501 | +0.082748 | +0.042819 | +0.327264 |
| Satellite | -0.076211 | -0.033079 | -0.152354 | -0.386977 | +0.099498 | +0.088278 | +0.055636 | +0.298609 |
| Multilingual | -0.042056 | -0.025381 | -0.127806 | -0.183369 | +0.015170 | +0.140682 | +0.045308 | +0.271091 |

### Without weather as a destination

Omit the recipient on the later weather period and retain original training histories. Gains average over all orders. The final fit is identical across orders.

| Objective | Sustained | R1 → R2 | R2 → R3 | R3 → R4 | R4 vs local | R4 vs replay | R4 vs axis | R4 vs blend | R4 vs kernel | R4 vs permute | R4 vs immediate | R4 vs read |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | 12 | -0.004415 | -0.008732 | -0.035090 | -0.105192 | -0.114519 | -0.300573 | -0.382032 | -0.317116 | +0.061392 | +0.017684 | +0.153756 |
| 200 bytes | 3 | -0.012398 | -0.012643 | -0.046262 | -0.155003 | -0.085082 | -0.307286 | -0.445425 | -0.219597 | +0.028405 | -0.021050 | +0.196940 |
| Last 100 | 1 | -0.014881 | -0.017458 | -0.062462 | -0.194467 | -0.153887 | -0.365334 | -0.530683 | -0.114450 | +0.011435 | -0.040344 | +0.156975 |
| First 25 | 7 | +0.009068 | -0.005724 | -0.028947 | -0.045035 | -0.242198 | -0.345196 | -0.340504 | -0.407007 | +0.110394 | +0.075860 | +0.027423 |

## Repeated behavior

A joint rule is the ordered vector of nine projection digests. Joint addresses compare the private address sequences at all widths. A joint path is the corresponding vector of full forecast digests. Per-home counts sum distinct entries within each home.

| Round | Subsets | Projections | Joint rules | Joint addresses | Joint paths | Per-home projections | Per-home addresses | Per-home paths |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 28 | 252 | 28 | 28 | 28 | 252 | 252 | 252 |
| 2 | 70 | 630 | 70 | 70 | 70 | 630 | 630 | 630 |
| 3 | 28 | 252 | 28 | 28 | 28 | 252 | 252 | 252 |
| 4 | 1 | 9 | 1 | 1 | 1 | 9 | 9 | 9 |

## Computation and interpretation

The [screen](../SCREEN.md) adopts the [original schedules](../../merging/ORDER.md). The robustness check requires more than half the schedules to have sustained gains, positive average gains at all three transitions and a positive mean round-four advantage over the newest pair, including every single-home omission. The spent queries remain exploratory. This analysis cannot authorize a learner.

The primary receipt includes 1,143 destination fits for 127 even subsets. Every subset contributes the same number of segments from each of the eight donors. The 2,520 schedules and controls use lookup without additional forecast generation. Every comparison uses a common exact grid for the archived binary64 prefix costs. The 25, 100 and 200-byte prices have weights 8, 2 and 1 before division by 600. This calculation used 2.13 CPU seconds and 2.14 elapsed seconds including the public primary audit. No new native steps or observations. Recomputing all schedules requires only the public archive.

[Receipt](order.json) · [Code](../order.py) · [Tests](../../tests/test_horizon_order.py)
