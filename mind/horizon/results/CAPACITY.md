# How much could perfect selection recover?

**The full-policy ceiling is below 2%. Omit this family.**
On previously examined queries the judge sees all outcomes and can pick any one of 135 projections fitted without the destination. It takes the cheapest complete trajectory, including the history of private writes induced by that projection. Only this column and the [Horizon comparison](RESULTS.md) can rule out this family under the [protocol](../SCREEN.md).

The second column lets the judge switch between independently maintained experts every 16 bits. The third does so every bit. Each expert retains its own shadow history. These choices can use the answers. The final column rounds the two outcome maxima back to one probability distribution. These diagnostics give no learner access to answers.

## Charged savings with free fallback

Each visit retains the cheaper of the indicated price and the best complete original path among 325 options. Each omission removes one destination from scoring. The 16 seeds repeat the same nine envelopes.

| Omitted | Whole | 16 bits | Per bit | Normalized |
|---|---:|---:|---:|---:|
| None | 0.00000000% | 0.38943422% | 4.58440026% | 0.00000000% |
| Speech | 0.00000000% | 0.31049370% | 4.14591174% | 0.00000000% |
| ECG | 0.00000000% | 0.39983176% | 4.80888028% | 0.00000000% |
| EEG | 0.00000000% | 0.30606269% | 4.44129696% | 0.00000000% |
| Weather | 0.00000000% | 0.34024378% | 4.55093627% | 0.00000000% |
| Microscopy | 0.00000000% | 0.43567140% | 5.10066406% | 0.00000000% |
| Astronomy | 0.00000000% | 0.39492686% | 4.62738967% | 0.00000000% |
| Seismogram | 0.00000000% | 0.44166548% | 4.41346335% | 0.00000000% |
| Satellite | 0.00000000% | 0.43871661% | 4.61433765% | 0.00000000% |
| Multilingual | 0.00000000% | 0.43718251% | 4.54941341% | 0.00000000% |

## Price floors in bits per query

| Home | Whole | 16 bits | Per bit | Normalized |
|---|---:|---:|---:|---:|
| Speech | 1384.06771879 | 1136.60524504 | 652.40659335 | 1331.81703841 |
| ECG | 782.48450787 | 642.13577809 | 484.02584654 | 766.71261124 |
| EEG | 933.52824392 | 723.29796449 | 415.03014990 | 1049.28008634 |
| Weather | 892.94322313 | 751.70427658 | 488.50356826 | 888.58560959 |
| Microscopy | 542.04876479 | 433.01657005 | 324.23709321 | 686.60686156 |
| Astronomy | 1041.16310383 | 895.90518180 | 636.23780884 | 1034.21890448 |
| Seismogram | 1625.38468511 | 1449.81587667 | 1021.76515963 | 1610.97913382 |
| Satellite | 1266.43521728 | 1114.84112109 | 769.77311921 | 1284.27307351 |
| Multilingual | 1104.55785334 | 858.82082021 | 442.46212197 | 1101.18403643 |

The judge adds exact binary64 wire prices as integers in units of 2⁻⁵⁹ bits. It deducts 0.000001 bits per visit for aggregate pricing error and rounds down. Private replay verifies the prices with a second summation. The envelope covers these specific fitted projections on this sample. It does not constrain all possible representations, training objectives or observations.
