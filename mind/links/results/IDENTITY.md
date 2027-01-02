# Which value gets the peer votes?

The [assignment test](../IDENTITY.md) **failed**. Among 4,208 first links to known values, 1,920 had peer votes available and 1,016 had different votes within the matched set. The observed value beat the set mean on 424 trials.

Keep each recipient history and the support-selected width fixed. Among previously observed values with no edge from the current vertex and the observed frequency, permute only the peer votes. Average the negative log probability exactly over assignments, using their multiplicities. Smoothing instead puts the mean vote on each value. This is a stricter comparison because averaging probabilities cannot raise expected log loss. Prices here precede wire rounding. The identity calculation reconstructed every complete group independently.

A positive contrast favors the actual assignment. Include zero effects. The first three numeric columns use bits per complete byte as in the [event study](EVENTS.md). The last column divides pooled savings by the number of groups with varying ballots.

| Comparator | Savings | Panel 95% | Drop one home | Per varying group |
| --- | ---: | ---: | ---: | ---: |
| Permuted | +0.000159 | [-0.000174, +0.000492] | [-0.002479, +0.001453] | +0.002257 |
| Smoothed | -0.004505 | [-0.004820, -0.004190] | [-0.007357, -0.001942] | -0.063845 |

| Home | Permuted | Smoothed |
| --- | ---: | ---: |
| Speech | -0.002060 | -0.004603 |
| ECG | -0.006869 | -0.013874 |
| EEG | +0.000000 | +0.000000 |
| Weather | +0.000000 | +0.000000 |
| Microscopy | +0.021263 | +0.018317 |
| Astronomy | -0.007013 | -0.010251 |
| Seismogram | +0.000000 | +0.000000 |
| Satellite | -0.010188 | -0.025006 |
| Multilingual | +0.006300 | -0.005124 |

| Panel | Permuted | Smoothed |
| --- | ---: | ---: |
| 1 | +0.000103 | -0.004745 |
| 2 | +0.000194 | -0.004946 |
| 3 | +0.000160 | -0.004251 |
| 4 | +0.000009 | -0.004584 |
| 5 | +0.000976 | -0.004083 |
| 6 | +0.000025 | -0.004558 |
| 7 | -0.000462 | -0.004925 |
| 8 | +0.000269 | -0.003945 |

## Eligible observations

| Home | Links | Available | Varying | Above mean | Total candidates |
| --- | ---: | ---: | ---: | ---: | ---: |
| Speech | 264 | 56 | 24 | 0 | 6,640 |
| ECG | 304 | 96 | 64 | 0 | 3,968 |
| EEG | 608 | 0 | 0 | 0 | 752 |
| Weather | 432 | 0 | 0 | 0 | 448 |
| Microscopy | 296 | 224 | 96 | 96 | 1,384 |
| Astronomy | 1,024 | 816 | 472 | 200 | 3,128 |
| Seismogram | 104 | 80 | 0 | 0 | 136 |
| Satellite | 568 | 224 | 112 | 24 | 5,536 |
| Multilingual | 608 | 424 | 248 | 104 | 2,080 |

These interventions isolate the ranking of candidates within frequency classes. They do not test the total probability of a return. Groups are shared across panels and cannot be treated as independent observations.

[Implementation](../identity.py) · [Coverage and compute](EVENTS.md)
