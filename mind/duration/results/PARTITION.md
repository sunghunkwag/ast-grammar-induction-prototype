# How much does the choice of age bins matter?

**0.112697%** is an upper bound on additional charged savings for fixed partitions chosen separately for each position and query. The enlarged class still falls below 2%. Only the [primary search](RESULTS.md) governs eligibility.

## Savings with free fallback

Use the cheapest whole-query trajectory among columns 0–83 on each visit as reference. The denominator is the original pooled charge. All rows allow hindsight and waive the cost of search and specifying the answers. The nine-group row varies the width and the original eight cut bits. Common allows every possible cut, shared by all positions at one width. Separate gives each position its own cuts. In both cases counts remain private to the position. The uniform mixtures combine the 32 individually optimized trajectories. Each ceiling covers arbitrary starting weights on all fixed trajectories in its class, updated by Bayesian conditioning.

| Analyst choice | Savings | Drop one destination | Without weather |
| --- | ---: | ---: | ---: |
| Nine groups, fixed width | 0.000000% | [0.000000%, 0.000000%] | 0.000000% |
| Common, fixed width | 0.000000% | [0.000000%, 0.000000%] | 0.000000% |
| Common, uniform mixture | 0.000000% | [0.000000%, 0.000000%] | 0.000000% |
| Common, arbitrary prior ceiling | 0.000000% | [0.000000%, 0.000000%] | 0.000000% |
| Separate, fixed width | 0.109352% | [0.022179%, 0.123309%] | 0.100710% |
| Separate, uniform mixture | 0.092647% | [0.012705%, 0.104471%] | 0.091343% |
| Separate, arbitrary prior ceiling | 0.112697% | [0.024076%, 0.127080%] | 0.102586% |

## Best single width on each 200-byte query

Costs are bits before fallback or program charges. Parentheses show the first minimizing width in bits. Allowance is the rounded-up likelihood advantage in bits for a one-unit output tolerance. The last column gives the mean number of cuts per position at the best separate width.

| Destination | Nine groups | Common | Separate | Allowance | Cuts |
| --- | ---: | ---: | ---: | ---: | ---: |
| Speech | 1312.733 (16) | 1298.716 (16) | 1287.375 (16) | 1 | 1.38 |
| ECG | 602.362 (16) | 602.362 (16) | 587.789 (16) | 1 | 1.25 |
| EEG | 1009.661 (16) | 968.203 (16) | 947.768 (16) | 1 | 3.75 |
| Weather | 835.729 (16) | 835.729 (16) | 800.472 (16) | 1 | 1.06 |
| Microscopy | 692.959 (8) | 692.959 (8) | 678.913 (8) | 1 | 2.88 |
| Astronomy | 1125.122 (8) | 1123.679 (8) | 1100.557 (8) | 1 | 2.75 |
| Seismogram | 1598.892 (2) | 1596.969 (4) | 1514.609 (32) | 1 | 2.44 |
| Satellite | 1304.176 (8) | 1296.553 (8) | 1260.989 (8) | 1 | 3.88 |
| Multilingual | 1436.492 (4) | 1420.204 (4) | 1390.805 (8) | 1 | 3.62 |

Averaged over the nine queries before fallback, refining the bins saved 9.195 bits, then allowing a separate partition for each position saved another 29.566 bits. Each stage can change the best width.

## How the bound was checked

There are 2⁶⁴ partitions of capped ages 1 through 65. Each interval can be priced independently because only earlier observations within it affect its counts. For each last age, minimize over possible starts of the last interval plus the optimal price for earlier ages. The earliest start wins ties. Each position has a neutral first observation. Both optimal partitions were replayed chronologically. The restricted prices match all 73,728 width and mask costs. The 2,304 width mixtures reproduce the original query hashes and prefix prices.

The likelihood of an exact Bayesian mixture is a weighted average of trajectory likelihoods. Its maximum is bounded by the best fixed member. At any tick the assigned probability in wire units is at least the minimum m over all allowed intervals and widths. Rounding can multiply the likelihood by at most (m+1)/m at that tick. Integer cross multiplication bounds the product over time. Another 0.001 bit per query covers the verified tariff precision. The two reported mixtures were checked against exact posterior products for all 28,800 predictions. The bound assumes at most one unit of output error. It leaves open dynamic changes to the partition, alternative hazard laws and dependence between positions.

## Work

The replay took 25.92 CPU seconds and 14.40 elapsed seconds with 0 of nine query checkpoints reused. It includes input and primary receipt checks, the replay, the search and the tariff check. Separate report and audit invocations are outside this timing.

| Work | Count |
| --- | ---: |
| Noninitial exposures across widths | 455,760 |
| Interval prices | 80,264,573 |
| Dynamic programming candidates | 11,428,560 |
| Restricted interval lookups including padding | 663,552 |
| Restricted width prices checked bit by bit | 117,964,800 |
| Restricted mixture terms | 117,964,800 |
| Selected partition replay ticks | 921,600 |
| Optimized mixture terms | 921,600 |
| Wire tariffs checked | 65,535 |

[Registration](../PARTITION.md) · [Search](../intervals.py) · [Replay](../partition.py) · [Receipt](partition.json) · [Prices and cuts](partition.npz)
