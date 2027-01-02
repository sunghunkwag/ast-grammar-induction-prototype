# Is validation or sharing the limiting constraint?

This [secondary diagnostic](../SPECIALIZATION.md) lets the judge see every answer. The comparison holds the 585 program definitions and their private counters fixed. A shared program serves every position at a given width. Separate programs can change independently at each position. Validated extensions have to beat the parent over the last complete block with the prescribed delay. Free extensions remove both constraints. Free blocks permit arbitrary replacement, including on the opening block.

**Omit position-only extensions of this grammar.** The optimistic bound remains below 2%.
The [original decision](RESULTS.md) cannot change. All measurements use the same spent queries.

## Upper estimates of charged savings

The denominator and fallback use the [original 299 paths and charges](CAPACITY.md). Each omission removes only that destination from scoring.

| Omitted | Shared validated | Shared extension | Shared free blocks | Separate validated | Separate extension | Separate free blocks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| None | 0.00000000% | 0.00000000% | 0.01512904% | 0.01053048% | 0.02647070% | 1.07520481% |
| Speech | 0.00000000% | 0.00000000% | 0.01712883% | 0.01192243% | 0.02996966% | 0.98387887% |
| ECG | 0.00000000% | 0.00000000% | 0.01696741% | 0.01181007% | 0.02968724% | 1.13982714% |
| EEG | 0.00000000% | 0.00000000% | 0.01699608% | 0.01183003% | 0.02973740% | 1.10224146% |
| Weather | 0.00000000% | 0.00000000% | 0.00000000% | 0.00000000% | 0.00000000% | 0.95175203% |
| Microscopy | 0.00000000% | 0.00000000% | 0.01692530% | 0.01178076% | 0.02961355% | 1.20286291% |
| Astronomy | 0.00000000% | 0.00000000% | 0.01702099% | 0.01184737% | 0.02978098% | 1.03283877% |
| Seismogram | 0.00000000% | 0.00000000% | 0.01715816% | 0.01194284% | 0.03002098% | 0.90605500% |
| Satellite | 0.00000000% | 0.00000000% | 0.01704360% | 0.01186310% | 0.02982054% | 1.14771248% |
| Multilingual | 0.00000000% | 0.00000000% | 0.01698400% | 0.01182162% | 0.02971626% | 1.20703500% |

## Price floors in bits per 200-byte query

Removing delay and validation lowered the average oracle floor by 17.14741 bits when sharing and 40.49103 with separate programs. These compare optimistic schedules. A common action with positive total savings can have negative savings at a specific position, so specialization under validation need not help on each query.

| Domain | Shared validated | Shared extension | Shared free blocks | Separate validated | Separate extension | Separate free blocks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | 1399.845779 | 1387.311841 | 1334.932589 | 1373.408018 | 1316.049979 | 1082.026048 |
| ECG | 829.336783 | 816.381865 | 766.115733 | 880.354270 | 770.730305 | 626.571218 |
| EEG | 987.235131 | 946.899362 | 871.676366 | 949.291317 | 897.034710 | 737.060340 |
| Weather | 823.638529 | 820.931460 | 794.162635 | 796.920624 | 787.360462 | 667.571617 |
| Microscopy | 847.633112 | 804.163716 | 684.761125 | 815.694344 | 774.005324 | 602.976541 |
| Astronomy | 961.978069 | 956.167160 | 925.074676 | 948.618603 | 934.677286 | 824.675657 |
| Seismogram | 1576.340604 | 1571.507913 | 1520.766251 | 1550.389480 | 1527.536513 | 1271.604813 |
| Satellite | 1223.324310 | 1209.383413 | 1163.307303 | 1208.040160 | 1180.980642 | 1028.857676 |
| Multilingual | 1012.053343 | 994.312241 | 957.895129 | 994.277507 | 964.199867 | 855.577713 |

For each width, the independent position products multiply before the width likelihoods are averaged. Two exact dynamic programs must agree. The shared extension and shared free-block floors reproduce their primary values. Each cell includes the same wire and numerical allowances. Positions can share past input bits because the observed history is fixed, and the upper bound does not assume statistical independence.

The [receipt](diagnostic.json) includes the [opening check](OPENING.md). Together these used 242.095 CPU seconds over 246.655 seconds with 1 worker processes. The judge rebuilt 134,784,000 width and program codes for the nine queries and checked the input digests. No new training, native interactions or data.
