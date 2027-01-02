# Does the order of experience change how Lift learns?

Lift **missed the joint requirement** against all eight controls. Each check requires strictly positive savings against every control both overall and after omitting each destination.

| Historical fit | First 25 bytes | Last 100 bytes |
| --- | --- | --- |
| Paired | missed | missed |
| Final | missed | missed |

The mean prefix loss **missed the registered robustness criterion**. The original order missed the requirement for three sustained gains. Each of 2,520 orders adds a pair of historical segments from every donor per round. The order within a pair is immaterial. All four-round fits receive exactly the same evidence. No order can change eligibility or replace the original chronology.

## How many orders improve?

Positive requires three strict gains. Sustained also requires each gain to be at least as large as the preceding one. Endpoint counts a lower loss in round four than in round one. At least original compares that endpoint saving with the observed one, including ties. Brackets give the minimum and maximum count after dropping any one destination from scoring.

| Objective | Positive | Sustained | Endpoint | At least original |
| --- | ---: | ---: | ---: | ---: |
| Prefix mean | 0 [0, 0] | 0 [0, 0] | 270 [90, 360] | 2,430 [2,430, 2,520] |
| 200 bytes | 0 [0, 0] | 0 [0, 0] | 270 [0, 360] | 2,430 [2,340, 2,520] |
| Last 100 | 0 [0, 0] | 0 [0, 0] | 270 [0, 270] | 2,430 [2,340, 2,430] |
| First 25 | 0 [0, 0] | 0 [0, 0] | 270 [90, 360] | 2,430 [2,430, 2,520] |

These are finite sensitivities. The observations overlap across schedules and real time segments may differ systematically. Counts describe the archived segments and fixed queries. They give no independent replication or significance level.

## Raw loss in bits per byte

Prefix mean gives the 25, 100 and 200-byte rates equal weight. Each historical fit minimizes the cumulative cost of historical segments independently at each width. Lift shares only the selected programs. Every count remains private. The other rates isolate the complete query, its final half and its first 25 bytes. Positive gains indicate lower cost. Brackets span the nine single-destination omissions.

| Objective | Order | R1 | R2 | R3 | R4 | R1 → R2 | R2 → R3 | R3 → R4 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | Original | 5.392935 | 5.392935 | 5.392935 | 5.392935 | +0.000000 [+0.000000, +0.000000] | +0.000000 [+0.000000, +0.000000] | +0.000000 [+0.000000, +0.000000] |
| Prefix mean | Average | 5.397190 | 5.392935 | 5.392935 | 5.392935 | +0.004255 [+0.000105, +0.004787] | +0.000000 [+0.000000, +0.000000] | +0.000000 [+0.000000, +0.000000] |
| 200 bytes | Original | 5.219608 | 5.219608 | 5.219608 | 5.219608 | +0.000000 [+0.000000, +0.000000] | +0.000000 [+0.000000, +0.000000] | +0.000000 [+0.000000, +0.000000] |
| 200 bytes | Average | 5.222831 | 5.219608 | 5.219608 | 5.219608 | +0.003222 [-0.000036, +0.003661] | +0.000000 [+0.000000, +0.000000] | +0.000000 [+0.000000, +0.000000] |
| Last 100 | Original | 5.059966 | 5.059966 | 5.059966 | 5.059966 | +0.000000 [+0.000000, +0.000000] | +0.000000 [+0.000000, +0.000000] | +0.000000 [+0.000000, +0.000000] |
| Last 100 | Average | 5.061413 | 5.059966 | 5.059966 | 5.059966 | +0.001447 [-0.000095, +0.001724] | +0.000000 [+0.000000, +0.000000] | +0.000000 [+0.000000, +0.000000] |
| First 25 | Original | 5.579947 | 5.579947 | 5.579947 | 5.579947 | +0.000000 [+0.000000, +0.000000] | +0.000000 [+0.000000, +0.000000] | +0.000000 [+0.000000, +0.000000] |
| First 25 | Average | 5.584493 | 5.579947 | 5.579947 | 5.579947 | +0.004546 [+0.000327, +0.005114] | +0.000000 [+0.000000, +0.000000] | +0.000000 [+0.000000, +0.000000] |

## Does retaining earlier evidence help?

The two controls retain only the newest two historical segments per donor or keep the first pair throughout. They encounter the same segments and discard data. This is a diagnostic about retained evidence. It cannot establish retention of old capabilities. The number after each mean saving counts strict wins by accumulation out of 2,520 schedules.

| Objective | Against | R1 | R2 | R3 | R4 |
| --- | --- | ---: | ---: | ---: | ---: |
| Prefix mean | Last pair | +0.000000 (0) | +0.004255 (270) | +0.004255 (270) | +0.004255 (270) |
| Prefix mean | First pair | +0.000000 (0) | +0.004255 (270) | +0.004255 (270) | +0.004255 (270) |
| 200 bytes | Last pair | +0.000000 (0) | +0.003222 (270) | +0.003222 (270) | +0.003222 (270) |
| 200 bytes | First pair | +0.000000 (0) | +0.003222 (270) | +0.003222 (270) | +0.003222 (270) |
| Last 100 | Last pair | +0.000000 (0) | +0.001447 (270) | +0.001447 (270) | +0.001447 (270) |
| Last 100 | First pair | +0.000000 (0) | +0.001447 (270) | +0.001447 (270) | +0.001447 (270) |
| First 25 | Last pair | +0.000000 (0) | +0.004546 (270) | +0.004546 (270) | +0.004546 (270) |
| First 25 | First pair | +0.000000 (0) | +0.004546 (270) | +0.004546 (270) | +0.004546 (270) |

Every pair appears equally often at each position, explaining why the two control means agree even when their individual schedules differ. The final fit is order-invariant. The following table gives the savings of the final Lift fit against eight controls, in bits per byte. Local uses eight recipient segments. Replay refits at completed block boundaries. Uniform mixes all 108 fixed trajectories. Blend mixes five private alternatives. Axis uses four recent changes as its memory address in [Horizon](../../horizon/SCREEN.md). Cross pairs the first coarse value with the second detail. Single disables the second stage. No update removes the coarse updates at both stages. The final Lift, Cross, Single and No update fits each use 64 donor segments.

| Objective | Local | Replay | Uniform | Blend | Axis | Cross | Single | No update |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | +0.017399 | +0.061521 | +0.022567 | +0.002517 | +0.204124 | +0.061914 | +0.050045 | +0.000000 |
| 200 bytes | +0.008102 | +0.021872 | -0.011488 | -0.017980 | +0.094573 | +0.047559 | +0.040151 | +0.000000 |
| Last 100 | +0.012023 | -0.002478 | -0.027973 | -0.028980 | -0.093692 | +0.013129 | +0.018250 | +0.000000 |
| First 25 | +0.039912 | +0.116470 | +0.074193 | +0.032508 | +0.234960 | +0.056192 | +0.047933 | +0.000000 |

### Controls by omitted destination

Both fits must save bits against every control overall and after omitting each destination in turn, in both windows. Each paired fit uses one segment per donor. Its savings average over 16 seeds corresponding to eight panels used twice. The final fit is fixed across schedules. The row labelled None includes all nine destinations. Each entry gives a saving in bits per byte.

#### First 25 bytes

| Omitted | R4 vs local | R4 vs replay | R4 vs uniform | R4 vs blend | R4 vs axis | R4 vs cross | R4 vs single | R4 vs no update |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| None | +0.039912 | +0.116470 | +0.074193 | +0.032508 | +0.234960 | +0.056192 | +0.047933 | +0.000000 |
| Speech | +0.044901 | +0.121027 | +0.084832 | +0.046881 | +0.202775 | +0.063216 | +0.053924 | +0.000000 |
| ECG | +0.044901 | +0.126028 | +0.067729 | +0.028903 | +0.307010 | +0.063215 | +0.053923 | +0.000000 |
| EEG | +0.044901 | +0.102256 | +0.066981 | +0.023408 | +0.092080 | +0.063219 | +0.053926 | +0.000000 |
| Weather | +0.044901 | +0.128106 | +0.070586 | +0.025753 | +0.264486 | +0.063217 | +0.053925 | +0.000000 |
| Microscopy | +0.044901 | +0.087090 | +0.062641 | +0.025370 | +0.189447 | +0.011398 | +0.009243 | +0.000000 |
| Astronomy | +0.037811 | +0.125323 | +0.068541 | +0.029792 | +0.297115 | +0.063217 | +0.053924 | +0.000000 |
| Seismogram | +0.070586 | +0.112677 | +0.098574 | +0.047712 | +0.223372 | +0.054996 | +0.047896 | +0.000000 |
| Satellite | +0.041688 | +0.126305 | +0.077125 | +0.037254 | +0.196384 | +0.060038 | +0.050709 | +0.000000 |
| Multilingual | -0.015382 | +0.119420 | +0.070723 | +0.027503 | +0.341974 | +0.063217 | +0.053924 | +0.000000 |

| Omitted | Paired vs local | Paired vs replay | Paired vs uniform | Paired vs blend | Paired vs axis | Paired vs cross | Paired vs single | Paired vs no update |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| None | +0.028298 | +0.104856 | +0.062579 | +0.020894 | +0.223346 | +0.043411 | +0.036977 | +0.000000 |
| Speech | +0.031835 | +0.107962 | +0.071766 | +0.033815 | +0.189709 | +0.048837 | +0.041599 | +0.000000 |
| ECG | +0.031836 | +0.112962 | +0.054663 | +0.015837 | +0.293945 | +0.048837 | +0.041598 | +0.000000 |
| EEG | +0.031835 | +0.089189 | +0.053915 | +0.010342 | +0.079014 | +0.048840 | +0.041600 | +0.000000 |
| Weather | +0.034122 | +0.117327 | +0.059808 | +0.014975 | +0.253708 | +0.048838 | +0.041599 | +0.000000 |
| Microscopy | +0.043006 | +0.085195 | +0.060745 | +0.023474 | +0.187551 | +0.009973 | +0.008088 | +0.000000 |
| Astronomy | +0.024746 | +0.112257 | +0.055475 | +0.016727 | +0.284049 | +0.048838 | +0.041599 | +0.000000 |
| Seismogram | +0.058274 | +0.100365 | +0.086262 | +0.035400 | +0.211059 | +0.041645 | +0.036324 | +0.000000 |
| Satellite | +0.027477 | +0.112095 | +0.062915 | +0.023043 | +0.182174 | +0.046056 | +0.038785 | +0.000000 |
| Multilingual | -0.028448 | +0.106354 | +0.057657 | +0.014437 | +0.328908 | +0.048838 | +0.041599 | +0.000000 |

#### Last 100 bytes

| Omitted | R4 vs local | R4 vs replay | R4 vs uniform | R4 vs blend | R4 vs axis | R4 vs cross | R4 vs single | R4 vs no update |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| None | +0.012023 | -0.002478 | -0.027973 | -0.028980 | -0.093692 | +0.013129 | +0.018250 | +0.000000 |
| Speech | +0.013526 | -0.007334 | -0.032118 | -0.034084 | -0.191249 | +0.014770 | +0.020531 | +0.000000 |
| ECG | +0.013526 | -0.002788 | -0.031491 | -0.032617 | -0.080559 | +0.014770 | +0.020531 | +0.000000 |
| EEG | +0.013526 | +0.004342 | -0.024504 | -0.025477 | -0.147787 | +0.014770 | +0.020531 | +0.000000 |
| Weather | +0.013526 | -0.016312 | -0.029390 | -0.029967 | -0.171368 | +0.014770 | +0.020531 | +0.000000 |
| Microscopy | +0.013526 | -0.004692 | -0.032716 | -0.032653 | +0.025180 | -0.006723 | +0.004443 | +0.000000 |
| Astronomy | +0.013809 | -0.003917 | -0.030957 | -0.032700 | -0.110509 | +0.014770 | +0.020531 | +0.000000 |
| Seismogram | +0.016854 | -0.004659 | -0.033306 | -0.033516 | -0.138351 | +0.017140 | +0.022722 | +0.000000 |
| Satellite | +0.009605 | +0.023827 | -0.002088 | -0.006885 | -0.013530 | +0.009428 | +0.016648 | +0.000000 |
| Multilingual | +0.000311 | -0.010771 | -0.035185 | -0.032922 | -0.015058 | +0.024464 | +0.017780 | +0.000000 |

| Omitted | Paired vs local | Paired vs replay | Paired vs uniform | Paired vs blend | Paired vs axis | Paired vs cross | Paired vs single | Paired vs no update |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| None | +0.008881 | -0.005620 | -0.031115 | -0.032122 | -0.096834 | +0.009099 | +0.014181 | +0.000000 |
| Speech | +0.009992 | -0.010869 | -0.035653 | -0.037619 | -0.194783 | +0.010237 | +0.015953 | +0.000000 |
| ECG | +0.009992 | -0.006323 | -0.035026 | -0.036152 | -0.084094 | +0.010237 | +0.015953 | +0.000000 |
| EEG | +0.009992 | +0.000807 | -0.028039 | -0.029012 | -0.151321 | +0.010237 | +0.015953 | +0.000000 |
| Weather | +0.009324 | -0.020514 | -0.033593 | -0.034170 | -0.175570 | +0.010237 | +0.015953 | +0.000000 |
| Microscopy | +0.014014 | -0.004205 | -0.032228 | -0.032165 | +0.025667 | -0.005883 | +0.003888 | +0.000000 |
| Astronomy | +0.010274 | -0.007451 | -0.034492 | -0.036235 | -0.114044 | +0.010237 | +0.015953 | +0.000000 |
| Seismogram | +0.013045 | -0.008468 | -0.037115 | -0.037324 | -0.142159 | +0.012311 | +0.017870 | +0.000000 |
| Satellite | +0.006181 | +0.020403 | -0.005512 | -0.010309 | -0.016954 | +0.005563 | +0.012556 | +0.000000 |
| Multilingual | -0.002880 | -0.013962 | -0.038376 | -0.036112 | -0.018249 | +0.018719 | +0.013547 | +0.000000 |

### Without weather as a destination

Omit the recipient on the later weather period and retain original training histories. Gains average over all orders. The final fit is identical across orders.

| Objective | Sustained | R1 → R2 | R2 → R3 | R3 → R4 | R4 vs local | R4 vs replay | R4 vs uniform | R4 vs blend | R4 vs axis | R4 vs cross | R4 vs single | R4 vs no update |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | 0 | +0.004682 | +0.000000 | +0.000000 | +0.019574 | +0.059755 | +0.018714 | -0.002063 | +0.206709 | +0.069653 | +0.056301 | +0.000000 |
| 200 bytes | 0 | +0.003661 | +0.000000 | +0.000000 | +0.009115 | +0.011616 | -0.014612 | -0.020636 | +0.061424 | +0.053504 | +0.045170 | +0.000000 |
| Last 100 | 0 | +0.001724 | +0.000000 | +0.000000 | +0.013526 | -0.016312 | -0.029390 | -0.029967 | -0.171368 | +0.014770 | +0.020531 | +0.000000 |
| First 25 | 0 | +0.004787 | +0.000000 | +0.000000 | +0.044901 | +0.128106 | +0.070586 | +0.025753 | +0.264486 | +0.063217 | +0.053925 | +0.000000 |

## Repeated behavior

Each fit specifies three programs, one per width. Width paths record the three forecast sequences before mixing. Mixed paths record the final issued codes. Joint counts compare the ordered vector of nine home digests. Per-home counts sum the distinct entries within each home.

| Round | Subsets | Fits | Joint fits | Joint width paths | Joint mixed paths | Per-home fits | Per-home width paths | Per-home mixed paths |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 28 | 3 | 4 | 4 | 4 | 13 | 13 | 13 |
| 2 | 70 | 1 | 1 | 1 | 1 | 9 | 9 | 9 |
| 3 | 28 | 1 | 1 | 1 | 1 | 9 | 9 | 9 |
| 4 | 1 | 1 | 1 | 1 | 1 | 9 | 9 | 9 |

## Computation and interpretation

The [screen](../SCREEN.md) adopts the [original schedules](../../merging/ORDER.md). The robustness check requires more than half the schedules to have sustained gains, positive average gains at all three transitions and a positive mean round-four advantage over the newest pair, including every single-home omission. The spent queries remain exploratory. This analysis cannot authorize a learner.

The primary receipt includes 1,143 destination fits for 127 even subsets. Every subset contributes the same number of segments from each of the eight donors. The 2,520 schedules and controls use lookup without additional forecast generation. Every comparison uses a common exact grid for the archived binary64 prefix costs. The 25, 100 and 200-byte prices have weights 8, 2 and 1 before division by 600. This calculation used 2.31 CPU seconds and 2.32 elapsed seconds including the public primary audit. No new native steps or observations. Recomputing all schedules requires only the public archive.

[Receipt](order.json) · [Code](../order.py) · [Tests](../../tests/test_lift_order.py)
