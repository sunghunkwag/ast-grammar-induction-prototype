# Can the judge make the same decision twice?

This [post hoc study](../ROUTING.md) asks how much of the [per-bit opportunity](DIAGNOSTIC.md) survives repeated observations. A key is the vector of four terminal probabilities available just before a bit is revealed. The terminal counts already adapt to the private prefix. A hard table selects an expert. A soft table issues any wire probability between the minimum and maximum forecast. The judge sees the answers to fit every table. No table enters a learner. The original [decision](RESULTS.md) stands.

Free per-bit choice allowed **6.783516%** charged savings. An exact key with one shared decision across homes allowed **2.113070%** for a hard table and **2.384098%** for a soft table. These are sample-specific upper bounds. A rule with additional state, a different observation or a different output range can fall outside the corresponding class.

## Optimistic savings with free fallback

Hard k retains the k highest of six bits of each forecast numerator. Hard 0 picks one terminal per home. Backoff uses the longest simultaneous prefix encountered in donor history. Free tick ignores all consistency. Soft 6 retains all six bits. The first ten prices fit each home separately. For shared tables the judge selects any subset to serve and falls back elsewhere, so the mean price column is left blank. All rows can fall back to the best of 351 earlier paths per visit. The paid denominator remains fixed. Omissions remove one destination from scoring and permit fresh optimization.

| Rule | Bits/byte | Charged | Omit one range | Below 2% |
| --- | ---: | ---: | ---: | --- |
| Hard 0 | 6.2165121 | 0.0000000% | 0.0000000% to 0.0000000% | yes |
| Hard 1 | 5.9806755 | 0.0000000% | 0.0000000% to 0.0000000% | yes |
| Hard 2 | 5.7514721 | 0.0000000% | 0.0000000% to 0.0000000% | yes |
| Hard 3 | 5.5399277 | 0.0000000% | 0.0000000% to 0.0000000% | yes |
| Hard 4 | 5.1667812 | 0.0000000% | 0.0000000% to 0.0000000% | yes |
| Hard 5 | 4.4346035 | 0.8660790% | 0.5713870% to 0.9805592% | yes |
| Hard 6 | 3.6425330 | 2.7575077% | 2.1713201% to 3.0849041% | no |
| Backoff | 3.9388665 | 1.8776585% | 1.4047789% to 2.1005912% | yes |
| Free tick | 2.1806886 | 6.7835160% | 6.0021524% to 7.5889167% | no |
| Soft 6 | 3.5303153 | 3.0379696% | 2.4592168% to 3.3986650% | no |
| Shared hard | — | 2.1130703% | 1.4778217% to 2.3738400% | no |
| Shared soft | — | 2.3840983% | 1.7525122% to 2.6783150% | no |

## How much experience crosses domains?

Of 14,400 query ticks, **11,638** had an exact key in donor history. Within individual queries **3,589** ticks had a key seen only once. An oracle can memorize the outcome of a singleton when choosing the expert. Nothing here measures the predictability of that outcome before disclosure.

| Home | Donor keys | Query keys | Shared keys | Shared ticks | Singleton ticks | Backoff keys |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | 10934 | 811 | 779 | 1559 | 434 | 809 |
| ECG | 10744 | 751 | 672 | 1506 | 487 | 749 |
| EEG | 10929 | 523 | 430 | 1431 | 315 | 510 |
| Weather | 10974 | 362 | 327 | 1518 | 184 | 361 |
| Microscopy | 10709 | 488 | 373 | 1398 | 222 | 474 |
| Astronomy | 10433 | 486 | 268 | 1135 | 231 | 429 |
| Seismogram | 9524 | 1038 | 149 | 204 | 666 | 341 |
| Satellite | 10703 | 900 | 789 | 1441 | 617 | 887 |
| Multilingual | 10975 | 674 | 593 | 1446 | 433 | 670 |

The following counts sum across homes. The last column assigns each tick to its longest previously encountered prefix. An exact match contributes only at depth six.

| Bits | Keys | Single ticks | Longest match |
| --- | ---: | ---: | ---: |
| 0 | 9 | 0 | 0 |
| 1 | 144 | 0 | 0 |
| 2 | 441 | 33 | 0 |
| 3 | 879 | 155 | 1129 |
| 4 | 1881 | 488 | 395 |
| 5 | 3727 | 1562 | 1238 |
| 6 | 6033 | 3589 | 11638 |

## Computation

Each calculation used 73,728 historical and 14,400 query ticks. The four query forecasts matched all 36 archived digests. Two implementations agreed on 90 local prices and 1,024 joint prices. One uses per-key sufficient statistics and brackets the clipped empirical frequency. The other independently sorts, groups and minimizes the discrete convex cost. Summed wire prices are exact multiples of 2⁻⁴⁹ bits. The judge deducts one millionth of a bit per served visit for numerical slack. The earlier free-tick bound additionally rounded whole-query costs down and allowed wire inflation. Here all four terminal codes are already exact on the wire.

The judge considers 512 subsets per seed including full fallback and repeats the comparison on each omission. These choices are made independently per seed. The [receipt](routing.json) permits public reconstruction of the charged bounds. Private measurement took 6.380 CPU seconds over 6.416 elapsed seconds. Observations, lookup keys and decisions stay private.
