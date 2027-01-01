# Do other domains teach a learner which phrases to keep?

**Omit this admission rule.** Searching every fixed instruction and both foreign mixtures saved 1.920 bits over the complete reference across 144 visits. That was **0.000200%** of 959,883.49 charged bits. The registered 2% cutoff would have required about 19,198 bits. No earlier support fragment chose the foreign addition over the full menu.

## What the representation retains

Each private parser extends its current phrase until a missing edge or a length limit. The previous completed phrase and the current prefix jointly index the recipient's next-bit counts. The instruction controls when a previously missing edge becomes available on a later visit. It can consider recurrence and disagreement between counts with and without the previous phrase. The recipient cannot revise a past boundary. The only foreign signal is a set of initial weights on 64 possible instructions fitted on the eight other homes.

There were only **9 to 11 distinct standalone forecasts** among 64 masks per query. For the highest-weight foreign mask the 144 dictionaries promoted just 246 entries. All of those entries were used again, yet the mean longest completed phrase was only 1.82 bits. The [structural audit](results/ALIASES.md) shows why. The disagreement threshold is unreachable at the first occurrence. All 32 masks that admit then behave identically. Accounting for later redundancies gives an upper bound of 14 distinct behaviors. The most probable foreign rule gave exactly the same predictions as never adding a phrase on 106 of 144 visits. Removing the provably redundant masks from the retrospective search left its savings unchanged.

## What improved and what failed

The [matched tables](results/RESULTS.md) compare each method on the same query. Raw losses in this table exclude the native blend. All local observations still arrive one bit at a time.

| Standalone method | 25 bytes | 100 bytes | 200 bytes |
| --- | ---: | ---: | ---: |
| Foreign admission prior with private updates | 7.10317 | 7.03324 | 6.98928 |
| Same updates starting uniformly | 7.12836 | 7.04079 | 6.99265 |
| Frozen foreign mixture with private counts | 6.90448 | 6.87596 | 6.79623 |
| Remove the preceding phrase from prediction | 7.30236 | 7.41908 | 7.35568 |
| Same selected lengths, count every matching suffix | 6.85688 | 6.74195 | 6.65473 |
| Simple eight-bit suffix | 6.91807 | 6.50776 | 6.49576 |

The foreign prior saved 0.02519 bits per byte against uniform initialization with private updating in the first 25 bytes, with a descriptive 95% panel interval of [0.02086, 0.02952]. Its final 100-byte saving was −0.00083 [−0.00182, 0.00017]. Keeping the foreign weights frozen performed better over the whole query. Conditioning on the previous phrase was useful, but retaining only observations at matching parse boundaries lost 0.33456 bits per byte compared with using all earlier matches at the same lengths. That control held the parser and evolving weights fixed. Even the simple eight-bit control lost to the support-selected native menu at 5.62004 bits per byte.

The interpolated 24-depth suffix control cost 10.00717 bits per byte, worse than predicting one half throughout. Each additional depth can reuse observations that already influenced the shorter estimate and can compound confidence. This is a possible explanation, without a causal test here. Its poor performance cannot establish a transfer gain against the stronger alternatives.

## History and scope

With an unchanged query the mean prefix cost increased on every step, from 7.03329 to 7.06545 bits per byte. The [separate history intervention](results/HISTORY.md) examines how much of this increase came from stronger prior weights.

For the registered symmetric decomposition, stronger prior weights accounted for **0.02770 of the 0.03217 bits per byte increase (86.1%)**. Their contribution stayed positive after dropping any one home. The effective number of initially weighted masks fell from 25.65 to 2.19. Holding the evidence scale at its first value, the four rounds cost 7.03329, 7.03450, 7.03410 and 7.03314. This removes the large deterioration without establishing sustained gains. Sharing the starting mass equally among identical historical cost profiles still left confidence dominant, contributing 0.03699 of the 0.04084 increase. This secondary comparison was registered after seeing the primary decline.

The [next registered experiment](../roles/SCREEN.md) uses all earlier observations, letting the recipient reassign the meaning of each selected lag rank.

The nine familiar homes recur across all 16 seeds. Seeds eight apart reuse training panels. Comparisons are exploratory and no independent test was opened. Extra dictionary, support and search costs are waived in the optimistic opportunity decision. The screen used 44,369,664 native neuron steps including the successful checkpoint check, and 370.81 CPU seconds including external diagnostics. No new C learner qualified.

[Registration](SCREEN.md) · [Results](results/RESULTS.md) · [History protocol](HISTORY.md) · [Evidence](results/paths.npz) · [Reproduction](../roles/REPRODUCE.md)
