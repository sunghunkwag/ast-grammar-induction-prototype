# How much could perfect selection recover?

**The full-policy ceiling is below 2%. Omit this family.**
On previously examined queries the judge sees all outcomes and can pick any one of 135 policies fitted without the destination. It takes the cheapest complete trajectory, including the private count updates under that policy. Only this column and the [Lift comparison](RESULTS.md) can rule out this family under the [protocol](../SCREEN.md).

The second column lets the judge switch between independently maintained experts every 16 bits. The third does so every bit. Each expert retains its own shadow history. These choices can use the answers. The final column rounds the two outcome maxima back to one probability distribution. These diagnostics give no learner access to answers.

## Charged savings with free fallback

Each visit retains the cheaper of the indicated price and the best complete original path among 364 options. Each omission removes one destination from scoring. The 16 seeds repeat the same nine envelopes.

| Omitted | Whole | 16 bits | Per bit | Normalized |
|---|---:|---:|---:|---:|
| None | 0.00000000% | 0.00000000% | 0.01273493% | 0.00000000% |
| Speech | 0.00000000% | 0.00000000% | 0.01441826% | 0.00000000% |
| ECG | 0.00000000% | 0.00000000% | 0.01428239% | 0.00000000% |
| EEG | 0.00000000% | 0.00000000% | 0.01430652% | 0.00000000% |
| Weather | 0.00000000% | 0.00000000% | 0.00000000% | 0.00000000% |
| Microscopy | 0.00000000% | 0.00000000% | 0.01424694% | 0.00000000% |
| Astronomy | 0.00000000% | 0.00000000% | 0.01432749% | 0.00000000% |
| Seismogram | 0.00000000% | 0.00000000% | 0.01444295% | 0.00000000% |
| Satellite | 0.00000000% | 0.00000000% | 0.01434652% | 0.00000000% |
| Multilingual | 0.00000000% | 0.00000000% | 0.01429635% | 0.00000000% |

## Price floors in bits per query

| Home | Whole | 16 bits | Per bit | Normalized |
|---|---:|---:|---:|---:|
| Speech | 1320.39656878 | 1319.98681140 | 1319.35792928 | 1320.44797198 |
| ECG | 790.75675695 | 790.53619197 | 790.04860284 | 790.81822446 |
| EEG | 822.69760327 | 822.03837306 | 820.54412257 | 822.74651917 |
| Weather | 858.87648666 | 824.95674476 | 795.59850439 | 853.11907065 |
| Microscopy | 641.64821534 | 627.62414274 | 598.17912074 | 678.08588737 |
| Astronomy | 1043.15896732 | 1043.15896732 | 1043.15896732 | 1043.15896732 |
| Seismogram | 1565.83646938 | 1551.93615916 | 1528.40658071 | 1564.10864725 |
| Satellite | 1260.17685760 | 1230.61069159 | 1160.04624364 | 1257.39048403 |
| Multilingual | 1082.02447944 | 1034.35304810 | 989.22582022 | 1078.78807520 |

The judge adds exact binary64 wire prices as integers in units of 2⁻⁴⁹ bits. It deducts 0.000001 bits per visit for aggregate pricing error and rounds down. Private replay verifies the prices with a second summation. The envelope covers these specific fitted policies on this sample. It does not constrain all possible representations, training objectives or observations.
