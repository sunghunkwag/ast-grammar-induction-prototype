# Would a different order of experience change the learning curve?

The [chronological fit](RESULTS.md) **missed** the three-gain requirement. The prefix mean **missed** the order robustness criterion. R4 **missed** the final-window requirement against both private and local controls including every single-destination omission.

## Original chronology

The figures give the three adjacent savings in bits per byte, using exact differences before rounding. The prefix mean is primary.

| Objective | R1 → R2 | R2 → R3 | R3 → R4 |
| --- | ---: | ---: | ---: |
| Prefix mean | +0.075992 | +0.000000 | +0.000000 |
| 200 bytes | +0.054394 | +0.000000 | +0.000000 |
| Last 100 | +0.048409 | +0.000000 | +0.000000 |

Each of 2,520 orders adds a pair of historical segments from every donor per round. The order within a pair is immaterial. All four-round fits receive exactly the same evidence. We retain the original chronology as the sole primary result.

## How many orders improve?

Positive requires three strict gains. Sustained also requires each gain to be at least as large as the preceding one. Endpoint counts a lower loss in round four than in round one. At least original compares that endpoint saving with the observed one, including ties. Brackets give the minimum and maximum count after dropping any one destination from scoring.

| Objective | Positive | Sustained | Endpoint | At least original |
| --- | ---: | ---: | ---: | ---: |
| Prefix mean | 0 [0, 0] | 0 [0, 0] | 630 [630, 630] | 270 [180, 540] |
| 200 bytes | 0 [0, 0] | 0 [0, 0] | 630 [630, 630] | 90 [90, 180] |
| Last 100 | 0 [0, 0] | 0 [0, 0] | 720 [630, 720] | 90 [90, 180] |

These are finite sensitivities. The observations overlap across schedules and real time segments may differ systematically. Counts describe the archived segments and fixed queries. They give no independent replication or significance level.

## Raw loss in bits per byte

Prefix mean gives the 25, 100 and 200-byte rates equal weight. The objective in each historical fit remains total wire loss. The other two rates isolate the complete query and its final half. Positive gains indicate lower cost. Each bracket here omits one destination.

| Objective | Order | R1 | R2 | R3 | R4 | R1 → R2 | R2 → R3 | R3 → R4 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | Original | 5.947955 | 5.871963 | 5.871963 | 5.871963 | +0.075992 [+0.051842, +0.111759] | +0.000000 [+0.000000, +0.000000] | +0.000000 [+0.000000, +0.000000] |
| Prefix mean | Average | 5.889008 | 5.874434 | 5.871963 | 5.871963 | +0.014574 [+0.008056, +0.020641] | +0.002471 [+0.000953, +0.002780] | +0.000000 [+0.000000, +0.000000] |
| 200 bytes | Original | 5.650058 | 5.595664 | 5.595664 | 5.595664 | +0.054394 [+0.040721, +0.061193] | +0.000000 [+0.000000, +0.000000] | +0.000000 [+0.000000, +0.000000] |
| 200 bytes | Average | 5.605454 | 5.596790 | 5.595664 | 5.595664 | +0.008663 [+0.006515, +0.010050] | +0.001126 [+0.000585, +0.001267] | +0.000000 [+0.000000, +0.000000] |
| Last 100 | Original | 5.444837 | 5.396428 | 5.396428 | 5.396428 | +0.048409 [+0.034282, +0.061334] | +0.000000 [+0.000000, +0.000000] | +0.000000 [+0.000000, +0.000000] |
| Last 100 | Average | 5.403601 | 5.396899 | 5.396428 | 5.396428 | +0.006703 [+0.004409, +0.008277] | +0.000471 [+0.000136, +0.000529] | +0.000000 [+0.000000, +0.000000] |

## Does retaining earlier evidence help?

The two controls retain only the newest two historical segments per donor or keep the first pair throughout. They encounter the same segments and discard data. This is a diagnostic about retained evidence. It cannot establish retention of old capabilities. The number after each mean saving counts strict wins by accumulation out of 2,520 schedules.

| Objective | Against | R1 | R2 | R3 | R4 |
| --- | --- | ---: | ---: | ---: | ---: |
| Prefix mean | Last pair | +0.000000 (0) | +0.014574 (624) | +0.017045 (630) | +0.017045 (630) |
| Prefix mean | First pair | +0.000000 (0) | +0.014574 (624) | +0.017045 (630) | +0.017045 (630) |
| 200 bytes | Last pair | +0.000000 (0) | +0.008663 (630) | +0.009789 (630) | +0.009789 (630) |
| 200 bytes | First pair | +0.000000 (0) | +0.008663 (630) | +0.009789 (630) | +0.009789 (630) |
| Last 100 | Last pair | +0.000000 (0) | +0.006703 (702) | +0.007173 (720) | +0.007173 (720) |
| Last 100 | First pair | +0.000000 (0) | +0.006703 (702) | +0.007173 (720) | +0.007173 (720) |

Each pair appears equally often at each position, explaining why the two control means agree even when their individual schedules differ. The final fit is order-invariant. Below are its mean savings against three previous causal controls.

Brackets give the range after dropping each destination in turn.

| Objective | Private hazard | Memoryless age | Local duration |
| --- | ---: | ---: | ---: |
| Prefix mean | -0.006353 [-0.020063, +0.041746] | +0.000000 [+0.000000, +0.000000] | -0.015744 [-0.041983, +0.014105] |
| 200 bytes | -0.027880 [-0.036365, -0.006238] | +0.000000 [+0.000000, +0.000000] | -0.029180 [-0.047097, -0.003316] |
| Last 100 | -0.044299 [-0.066119, +0.005739] | +0.000000 [+0.000000, +0.000000] | -0.046383 [-0.057475, +0.009947] |

### Last 100 bytes by omitted destination

The advantage of R4 must remain positive against both fixed controls on every row.

| Omitted | R4 vs private hazard | R4 vs local duration |
| --- | ---: | ---: |
| Speech | -0.049838 | -0.052181 |
| ECG | -0.051087 | -0.052181 |
| EEG | -0.066119 | -0.052181 |
| Weather | -0.052184 | -0.057475 |
| Microscopy | -0.051102 | -0.052181 |
| Astronomy | -0.038155 | -0.052181 |
| Seismogram | -0.051906 | -0.052778 |
| Satellite | +0.005739 | +0.009947 |
| Multilingual | -0.044042 | -0.056237 |

### Without weather as a destination

The omission removes the recipient on the reserved period, retaining original training histories. Gains are averages over all orders. R4 savings cover the identical fit across all orders.

| Objective | Sustained | R1 → R2 | R2 → R3 | R3 → R4 | R4 vs private | R4 vs local |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | 0 | +0.013265 | +0.002780 | +0.000000 | -0.019675 | -0.041983 |
| 200 bytes | 0 | +0.008579 | +0.001267 | +0.000000 | -0.036363 | -0.047097 |
| Last 100 | 0 | +0.007587 | +0.000529 | +0.000000 | -0.052184 | -0.057475 |

## Repeated behavior

A joint rule is the ordered vector of nine fitted masks. A joint path is the corresponding vector of full forecast digests. Per-home counts sum distinct entries within each home.

| Round | Subsets | Masks | Joint rules | Joint paths | Per-home masks | Per-home paths |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 28 | 5 | 9 | 9 | 28 | 28 |
| 2 | 70 | 3 | 4 | 4 | 12 | 12 |
| 3 | 28 | 1 | 1 | 1 | 9 | 9 |
| 4 | 1 | 1 | 1 | 1 | 9 | 9 |

## Computation and interpretation

The [order test](../ORDER.md) was specified in the [screen](../SCREEN.md). The robustness check requires more than half the schedules to have sustained gains, positive average gains at all three transitions and a positive mean round-four advantage over the newest pair, including every single-home omission. The original gate remains fixed.

All 127 nonempty even subsets use the exact training price grid with wide integer sums. Each of 1,143 destination fits compares 256 rules. The 2,520 schedules and controls use lookup without additional forecast generation. Every comparison uses a common exact grid for the archived binary64 prefix costs. The 25, 100 and 200-byte prices have weights 8, 2 and 1 before division by 600. This calculation used 2.75 CPU seconds and 2.76 elapsed seconds including the public primary audit. No new native steps or observations. Recomputing all schedules requires only the public archive.

[Receipt](order.json) · [Code](../order.py) · [Tests](../../tests/test_duration_order.py)
