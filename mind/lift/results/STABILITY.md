# When did the transferred choice stop changing?

This [post hoc check](../STABILITY.md) reads only published prices and forecast digests. Once **4 of eight panels** are available, every subset of that size or larger selects the final program at every width and destination. A panel adds one 128-byte segment from each of eight donors. A round adds two panels.

## Sensitivity to historical composition

The 255 nonempty panel subsets include odd sizes. Stable gives the smallest size from which all subsets agree with the final winner. Deletions allow unbalanced removal of individual segments from the 64-segment full fit. A dash means no nonempty remainder can change that choice. For each rival we remove the greatest contributions to the winner’s advantage first. An independent dynamic program verifies every deletion count with the original tie rule.

| Home | Width | Winner | Distinct | Stable | Deletions | Disagreements at sizes 1–8 |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Speech | 2 | 7 | 2 | 3 | 11 | 1, 1, 0, 0, 0, 0, 0, 0 |
| Speech | 3 | 0 | 1 | 1 | 49 | 0, 0, 0, 0, 0, 0, 0, 0 |
| Speech | 4 | 6 | 1 | 1 | 16 | 0, 0, 0, 0, 0, 0, 0, 0 |
| ECG | 2 | 7 | 2 | 2 | 11 | 1, 0, 0, 0, 0, 0, 0, 0 |
| ECG | 3 | 0 | 1 | 1 | 47 | 0, 0, 0, 0, 0, 0, 0, 0 |
| ECG | 4 | 6 | 1 | 1 | 18 | 0, 0, 0, 0, 0, 0, 0, 0 |
| EEG | 2 | 7 | 2 | 3 | 8 | 2, 1, 0, 0, 0, 0, 0, 0 |
| EEG | 3 | 0 | 1 | 1 | 46 | 0, 0, 0, 0, 0, 0, 0, 0 |
| EEG | 4 | 6 | 1 | 1 | 13 | 0, 0, 0, 0, 0, 0, 0, 0 |
| Weather | 2 | 7 | 2 | 2 | 15 | 1, 0, 0, 0, 0, 0, 0, 0 |
| Weather | 3 | 0 | 1 | 1 | 46 | 0, 0, 0, 0, 0, 0, 0, 0 |
| Weather | 4 | 6 | 2 | 3 | 14 | 2, 1, 0, 0, 0, 0, 0, 0 |
| Microscopy | 2 | 7 | 2 | 4 | 8 | 2, 3, 1, 0, 0, 0, 0, 0 |
| Microscopy | 3 | 0 | 1 | 1 | 46 | 0, 0, 0, 0, 0, 0, 0, 0 |
| Microscopy | 4 | 6 | 2 | 2 | 15 | 1, 0, 0, 0, 0, 0, 0, 0 |
| Astronomy | 2 | 7 | 2 | 2 | 13 | 1, 0, 0, 0, 0, 0, 0, 0 |
| Astronomy | 3 | 0 | 1 | 1 | 46 | 0, 0, 0, 0, 0, 0, 0, 0 |
| Astronomy | 4 | 6 | 1 | 1 | 15 | 0, 0, 0, 0, 0, 0, 0, 0 |
| Seismogram | 2 | 7 | 2 | 2 | 13 | 1, 0, 0, 0, 0, 0, 0, 0 |
| Seismogram | 3 | 0 | 1 | 1 | 53 | 0, 0, 0, 0, 0, 0, 0, 0 |
| Seismogram | 4 | 6 | 1 | 1 | 18 | 0, 0, 0, 0, 0, 0, 0, 0 |
| Satellite | 2 | 7 | 2 | 2 | 15 | 1, 0, 0, 0, 0, 0, 0, 0 |
| Satellite | 3 | 0 | 1 | 1 | 51 | 0, 0, 0, 0, 0, 0, 0, 0 |
| Satellite | 4 | 6 | 1 | 1 | 21 | 0, 0, 0, 0, 0, 0, 0, 0 |
| Multilingual | 2 | 7 | 2 | 2 | 8 | 1, 0, 0, 0, 0, 0, 0, 0 |
| Multilingual | 3 | 0 | 1 | 1 | 49 | 0, 0, 0, 0, 0, 0, 0, 0 |
| Multilingual | 4 | 6 | 1 | 1 | 24 | 0, 0, 0, 0, 0, 0, 0, 0 |

Of 27 full-fit decisions, 27 could change under individual deletions. The minimum numbers of removals ranged from 8 to 53.
Deleting examples changes the training distribution. This sensitivity analysis does not select training data for the learner.

## Could a fixed recipient improve three times?

Each code is a vector across the nine destinations. The registered code for this screen contains the winning program at each of three widths. A deterministic recipient starting from the same state with identical input cannot produce four different losses from fewer than four distinct codes. Repeating a code at nonadjacent rounds also precludes three strict gains. This argument assumes the code is the only input that changes with the round.

The first row instead compares actual query forecasts. Longer ordered lists below are hypothetical. They record more information about the training rankings without changing any forecast. All counts are out of 2,520 orders.

| Code | Unique by round | Equal at 1→2, 2→3, 3→4 | Any adjacent repeat | Every step changes | Four distinct | Four distinct, drop one |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Wire | 4, 1, 1, 1 | 2160, 2520, 2520 | 2520 | 0 | 0 | 0–0 |
| Winner | 4, 1, 1, 1 | 2160, 2520, 2520 | 2520 | 0 | 0 | 0–0 |
| Top 2 | 25, 37, 15, 1 | 270, 468, 90 | 691 | 1829 | 1660 | 1416–1660 |
| Top 3 | 25, 37, 15, 1 | 246, 468, 90 | 672 | 1848 | 1686 | 1443–1686 |
| Top 4 | 28, 57, 21, 1 | 12, 114, 90 | 202 | 2318 | 2258 | 2132–2252 |
| Top 8 | 28, 70, 28, 1 | 0, 0, 0 | 0 | 2520 | 2520 | 2520–2520 |
| Top 36 | 28, 70, 28, 1 | 0, 0, 0 | 0 | 2520 | 2520 | 2520–2520 |

More distinct codes only satisfy a necessary condition. The [prior bound](DIAGNOSTIC.md) also applies to any use of these rankings as initial weights for Bayesian mixtures over the same 108 fixed paths. The bound leaves the behavior of other downstream updates open.

## Reproduction

The judge verified 1,215 registered policy digests, recomputed 6,885 width choices, and cross-checked all 2,520 schedules by an independent permutation enumeration. The analysis used 1.630 CPU seconds over 1.650 seconds. The [receipt](stability.json) retains all omissions. No raw observations or new query scores entered this analysis.
