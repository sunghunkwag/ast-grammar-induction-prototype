# Would a different order of experience change the learning curve?

The mean prefix loss **missed the registered robustness criterion**. The original order missed the requirement for three sustained gains. The final fit missed the late control requirement. The paired foreign fit missed the same requirement. Each of 2,520 orders adds a pair of historical segments from every donor per round. The order within a pair is immaterial. All four-round fits receive exactly the same evidence. No order can change eligibility or replace the original chronology.

## How many orders improve?

Positive requires three strict gains. Sustained also requires each gain to be at least as large as the preceding one. Endpoint counts a lower loss in round four than in round one. At least original compares that endpoint saving with the observed one, including ties. Brackets give the minimum and maximum count after dropping any one destination from scoring.

| Objective | Positive | Sustained | Endpoint | At least original |
| --- | ---: | ---: | ---: | ---: |
| Prefix mean | 440 [297, 515] | 79 [33, 101] | 2,250 [1,800, 2,430] | 2,520 [2,340, 2,520] |
| 200 bytes | 524 [449, 543] | 18 [15, 54] | 2,070 [1,800, 2,160] | 2,430 [2,430, 2,520] |
| Last 100 | 686 [423, 773] | 78 [42, 114] | 2,520 [1,980, 2,520] | 2,160 [1,710, 2,340] |

These are finite sensitivities. The observations overlap across schedules and real time segments may differ systematically. Counts describe the archived segments and fixed queries. They give no independent replication or significance level.

## Raw loss in bits per byte

Prefix mean gives the 25, 100 and 200-byte rates equal weight. Each historical fit pools the prices of the 17 prior precision settings over all eligible segments. The penalty on nonzero actions grows in proportion to the number of segments. The other two rates isolate the complete query and its final half. Positive gains indicate lower cost. Each bracket here omits one destination.

| Objective | Order | R1 | R2 | R3 | R4 | R1 → R2 | R2 → R3 | R3 → R4 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | Original | 5.552335 | 5.568497 | 5.581385 | 5.568126 | -0.016162 [-0.025978, -0.012368] | -0.012888 [-0.017113, -0.004585] | +0.013259 [+0.002235, +0.019122] |
| Prefix mean | Average | 5.582154 | 5.578623 | 5.580528 | 5.568126 | +0.003531 [+0.001393, +0.006490] | -0.001905 [-0.004216, +0.000396] | +0.012402 [+0.006701, +0.015913] |
| 200 bytes | Original | 5.183052 | 5.199080 | 5.198619 | 5.193225 | -0.016027 [-0.020672, -0.013073] | +0.000460 [-0.001083, +0.001627] | +0.005394 [+0.004442, +0.007058] |
| 200 bytes | Average | 5.203071 | 5.199056 | 5.197974 | 5.193225 | +0.004015 [+0.002297, +0.005276] | +0.001082 [-0.000536, +0.001993] | +0.004749 [+0.002513, +0.006275] |
| Last 100 | Original | 4.897576 | 4.906472 | 4.904419 | 4.894380 | -0.008896 [-0.013790, -0.001766] | +0.002053 [-0.001390, +0.004014] | +0.010039 [+0.005429, +0.012451] |
| Last 100 | Average | 4.907318 | 4.904073 | 4.901738 | 4.894380 | +0.003245 [+0.002150, +0.004343] | +0.002335 [+0.001140, +0.003259] | +0.007358 [+0.003168, +0.008835] |

## Does retaining earlier evidence help?

The two controls retain only the newest two historical segments per donor or keep the first pair throughout. They encounter the same segments and discard data. This is a diagnostic about retained evidence. It cannot establish retention of old capabilities. The number after each mean saving counts strict wins by accumulation out of 2,520 schedules.

| Objective | Against | R1 | R2 | R3 | R4 |
| --- | --- | ---: | ---: | ---: | ---: |
| Prefix mean | Last pair | +0.000000 (0) | +0.003531 (1,578) | +0.001626 (1,380) | +0.014028 (2,250) |
| Prefix mean | First pair | +0.000000 (0) | +0.003531 (1,578) | +0.001626 (1,380) | +0.014028 (2,250) |
| 200 bytes | Last pair | +0.000000 (0) | +0.004015 (1,620) | +0.005097 (1,650) | +0.009846 (2,070) |
| 200 bytes | First pair | +0.000000 (0) | +0.004015 (1,620) | +0.005097 (1,650) | +0.009846 (2,070) |
| Last 100 | Last pair | +0.000000 (0) | +0.003245 (1,560) | +0.005580 (1,638) | +0.012938 (2,520) |
| Last 100 | First pair | +0.000000 (0) | +0.003245 (1,560) | +0.005580 (1,638) | +0.012938 (2,520) |

Every pair appears equally often at each position, explaining why the two control means agree even when their individual schedules differ. The final fit is order-invariant. The rows compare the final fit with private online selection, local history, the initially uniform Bayesian mixture of settings and Shared. Shared chooses one setting for all positions within each width. Local uses one eighth of the final fit’s historical volume.

| Objective | Online | Local | Uniform | Shared |
| --- | ---: | ---: | ---: | ---: |
| Prefix mean | +0.024555 | +0.001224 | +0.000495 | -0.073600 |
| 200 bytes | -0.034036 | +0.028583 | -0.049592 | -0.049385 |
| Last 100 | -0.047179 | +0.063005 | -0.065825 | -0.024263 |

### Last 100 bytes by omitted destination

R4 must improve on all four controls with all destinations present and on every row below. The paired test uses the [16 paired visits per home](RESULTS.md#standalone-adaptation-over-disjoint-windows) and their own Shared fits. It requires positive mean savings overall and after each omission.

| Omitted | R4 vs online | R4 vs local | R4 vs uniform | R4 vs shared |
| --- | ---: | ---: | ---: | ---: |
| Speech | -0.032033 | +0.018529 | -0.060801 | -0.014796 |
| ECG | -0.018973 | +0.070770 | -0.040102 | -0.005387 |
| EEG | -0.027878 | +0.018468 | -0.051570 | -0.012099 |
| Weather | -0.053335 | +0.080274 | -0.074678 | -0.033113 |
| Microscopy | -0.051774 | +0.081280 | -0.069148 | -0.025839 |
| Astronomy | -0.059213 | +0.066250 | -0.078475 | -0.035196 |
| Seismogram | -0.080531 | +0.080510 | -0.078282 | -0.042540 |
| Satellite | -0.054514 | +0.076639 | -0.071165 | -0.023292 |
| Multilingual | -0.046357 | +0.074325 | -0.068207 | -0.026104 |

The paired figures below average over 16 seeds. The row labelled None includes all nine destinations.

| Omitted | Paired vs online | Paired vs local | Paired vs uniform | Paired vs shared |
| --- | ---: | ---: | ---: | ---: |
| None | -0.070688 | +0.039496 | -0.089334 | -0.031539 |
| Speech | -0.052284 | -0.001723 | -0.081052 | -0.017384 |
| ECG | -0.046229 | +0.043514 | -0.067357 | -0.015281 |
| EEG | -0.047282 | -0.000936 | -0.070974 | -0.013240 |
| Weather | -0.078908 | +0.054701 | -0.100251 | -0.040424 |
| Microscopy | -0.069763 | +0.063291 | -0.087137 | -0.035327 |
| Astronomy | -0.081505 | +0.043959 | -0.100766 | -0.040165 |
| Seismogram | -0.107473 | +0.053568 | -0.105224 | -0.053797 |
| Satellite | -0.079443 | +0.051710 | -0.096094 | -0.032987 |
| Multilingual | -0.073304 | +0.047377 | -0.095154 | -0.035246 |

### Without weather as a destination

Omit the recipient on the reserved period and retain original training histories. Gains average over all orders. The final fit is identical across orders.

| Objective | Sustained | R1 → R2 | R2 → R3 | R3 → R4 | R4 vs online | R4 vs local | R4 vs uniform | R4 vs shared |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | 54 | +0.006490 | +0.000396 | +0.006701 | +0.005638 | +0.011652 | -0.020414 | -0.111231 |
| 200 bytes | 15 | +0.005276 | +0.001993 | +0.002513 | -0.047866 | +0.039328 | -0.065804 | -0.072884 |
| Last 100 | 58 | +0.004343 | +0.003258 | +0.006004 | -0.053335 | +0.080274 | -0.074678 | -0.033113 |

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

The primary receipt includes 1,143 destination fits for 127 even subsets. Every subset contributes the same number of segments from each of the eight donors. The 2,520 schedules and controls use lookup without additional forecast generation. Every comparison uses a common exact grid for the archived binary64 prefix costs. The 25, 100 and 200-byte prices have weights 8, 2 and 1 before division by 600. This calculation used 11.11 CPU seconds and 11.16 elapsed seconds including the public primary audit. No new native steps or observations. Recomputing all schedules requires only the public archive.

[Receipt](order.json) · [Code](../order.py) · [Tests](../../tests/test_ridge_order.py)
