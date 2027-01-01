# A lone learner with the full training budget

**Sharing remains unproven.** The independent learner in the [original study](RESULTS.md) remains a necessary control. Repeating past observations can make a learner worse. Only the [registered replay schedule](../REALLOCATION.md) was tested here. No exam data were used.

Lower is better. Entries show raw then charged bits per fresh byte. All arms pay for the same number of steps per target and one target program. Donor program costs are shown separately.

| Generation | Shared | Independent | Lottery | Solo replay | Steps per birth |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 7.1133 / 12.2577 | 7.1515 / 12.2960 | 7.1228 / 12.2673 | 7.1565 / 12.3010 | 320,512 |
| 2 | 7.0771 / 12.2441 | 7.1515 / 12.3185 | 7.1228 / 12.2898 | 7.0850 / 12.2520 | 615,424 |

## Paired differences

Positive savings favor the comparator over replay. Intervals are paired 95% Student intervals across the 16 seed means conditional on these six public target streams.

| Replay minus comparator | Generation 1 | Generation 2 |
| --- | ---: | ---: |
| shared | +0.04324 [-0.05521, +0.14169] (9/16 positive) | +0.00792 [-0.08149, +0.09734] (9/16 positive) |
| independent | +0.00498 [-0.07044, +0.08041] (8/16 positive) | -0.06651 [-0.14668, +0.01367] (5/16 positive) |
| shared, source_code | +0.22761 [+0.12857, +0.32664] | +0.21757 [+0.12087, +0.31428] |
| shared, machine_code | -0.25549 [-0.32487, -0.18611] | -0.23332 [-0.35024, -0.11641] |
| shared, migration | +0.20822 [+0.04990, +0.36655] | +0.15349 [+0.00014, +0.30684] |
| shared, employment | +0.19321 [+0.10105, +0.28537] | +0.14167 [+0.04998, +0.23336] |
| shared, aviation | -0.56977 [-0.91290, -0.22664] | -0.64047 [-0.96856, -0.31239] |
| shared, sonar | +0.45568 [+0.39260, +0.51877] | +0.40858 [+0.33283, +0.48434] |

## Program costs and work

Each solo session gets one 1,024-bit target program charge. The historical comparison also paid for nine donor program bundles per generation. Attributing those charges to a single newcomer or distributing them over six changes the cost substantially. The same historical surcharge would apply to independent and lottery donor visits.

- Generation 1 cost 58.3377 shared bits per byte if one newcomer pays all donor program charges, or 19.9377 if six split them. Solo work used 30,769,152 steps, 19,200 fresh bytes and 221,184 replay bytes in 45.06 CPU seconds and 59.07 elapsed seconds.
- Generation 2 cost 104.4041 shared bits per byte if one newcomer pays all donor program charges, or 27.6041 if six split them. Solo work used 59,080,704 steps, 19,200 fresh bytes and 442,368 replay bytes in 90.31 CPU seconds and 125.94 elapsed seconds.

The same donor history served six frozen births in the original run. Each solo birth received all those steps. The replay losses are logged separately and do not count as fresh outcomes. The learner received no scoring mask. See the [traces](reallocation.csv) and [recomputed results](reallocation.json).
