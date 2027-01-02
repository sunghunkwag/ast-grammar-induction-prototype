# How much could perfect selection recover?

**The full-policy ceiling is below 2%. Omit this family.**
On previously examined queries the judge sees all outcomes and can pick any one of 135 grammars fitted without the destination. It takes the cheapest complete trajectory, including the private count updates under that grammar. Only this column and the [Parse comparison](RESULTS.md) can rule out this family under the [protocol](../SCREEN.md).

The second column lets the judge switch between independently maintained experts every 16 bits. The third does so every bit. Each expert retains its own shadow history. These choices can use the answers. The final column rounds the two outcome maxima back to one probability distribution. These diagnostics give no learner access to answers.

## Charged savings with free fallback

Each visit retains the cheaper of the indicated price and the best complete original path among 351 options. Each omission removes one destination from scoring. The 16 seeds repeat the same nine envelopes.

| Omitted | Whole | 16 bits | Per bit | Normalized |
|---|---:|---:|---:|---:|
| None | 0.00000000% | 0.00000000% | 0.00000000% | 0.00000000% |
| Speech | 0.00000000% | 0.00000000% | 0.00000000% | 0.00000000% |
| ECG | 0.00000000% | 0.00000000% | 0.00000000% | 0.00000000% |
| EEG | 0.00000000% | 0.00000000% | 0.00000000% | 0.00000000% |
| Weather | 0.00000000% | 0.00000000% | 0.00000000% | 0.00000000% |
| Microscopy | 0.00000000% | 0.00000000% | 0.00000000% | 0.00000000% |
| Astronomy | 0.00000000% | 0.00000000% | 0.00000000% | 0.00000000% |
| Seismogram | 0.00000000% | 0.00000000% | 0.00000000% | 0.00000000% |
| Satellite | 0.00000000% | 0.00000000% | 0.00000000% | 0.00000000% |
| Multilingual | 0.00000000% | 0.00000000% | 0.00000000% | 0.00000000% |

## Price floors in bits per query

| Home | Whole | 16 bits | Per bit | Normalized |
|---|---:|---:|---:|---:|
| Speech | 1548.35014473 | 1543.19143694 | 1509.04149257 | 1550.79909611 |
| ECG | 1071.20313952 | 1064.59809271 | 1043.26311621 | 1075.34793355 |
| EEG | 1055.78474476 | 1047.31478645 | 1028.67645338 | 1058.36665385 |
| Weather | 1017.86906645 | 1012.08344103 | 989.97187982 | 1023.57738870 |
| Microscopy | 770.64419678 | 761.37841099 | 749.55329356 | 778.16953119 |
| Astronomy | 1210.30155581 | 1203.02226707 | 1174.37337557 | 1214.71786905 |
| Seismogram | 1638.11360627 | 1633.20040529 | 1602.27247334 | 1640.99797097 |
| Satellite | 1213.79061852 | 1204.44833834 | 1181.30327267 | 1215.18144428 |
| Multilingual | 976.89733534 | 971.95254411 | 953.67147764 | 981.91192661 |

The judge adds exact binary64 wire prices as integers in units of 2⁻⁴⁹ bits. It deducts 0.000001 bits per visit for aggregate pricing error and rounds down. Private replay verifies the prices with a second summation. The envelope covers these specific fitted grammars on this sample. It does not constrain all possible representations, training objectives or observations.
