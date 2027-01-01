# Does a learned one-bit recurrence help across domains?

**Omit this family.** The [registered search](SCREEN.md) added **0.047717%** of the original charge. Its descriptive 95% interval was 0.04495% to 0.05048% across eight donor panels. Even after inspecting each whole query, the expansion saved 456.99 bits across 144 visits. The threshold was about 19,154 bits. On the preceding support, the full menu selected the extra foreign mixture **zero times**.

## Test

The [interleaving study](../interleave/README.md) let recurring positions evolve separately. We tested whether passing one bit of state between neighboring positions would help. At each width from 2 to 33, a private recipient predicts the difference from the matching position of the previous word, corrected by the current state. It updates the state only after observing the bit. All 256 binary transition tables compete, including familiar arithmetic rules. No width or rule is keyed to a domain.

Each program averages widths from earlier evidence. The other eight homes vote on how much initial probability to give each program. The recipient continues updating these weights online. Private uses the same computation from a uniform start. Local learns from the same volume of older destination observations.

## Results

Raw query losses in bits per byte. Lower is better. Each row uses a single forecasting strategy across the full query.

| Strategy | 25 bytes | 100 bytes | 200 bytes |
| --- | ---: | ---: | ---: |
| Difference by XOR alone | 6.61561 | 5.80207 | 5.72751 |
| Subtraction with borrow | 6.50440 | 5.64454 | 5.57063 |
| Foreign fit on 16 memoryless rules | 5.94487 | 5.20259 | 5.11109 |
| Full private model | 5.96127 | 5.18571 | 5.09990 |
| Full foreign model | 5.93579 | 5.17878 | 5.09299 |
| Full local fit | 5.90476 | 5.15842 | 5.08552 |
| Foreign fit with displaced predecessor | 6.71216 | 6.14982 | 6.09421 |
| Choice based on earlier support, with or without the full foreign option | 5.87430 | 5.07504 | 4.90992 |

The full foreign model saved 0.02548 bits per byte over the private model in the first 25 bytes. Over the next 75 the gain was 0.00074 with an interval spanning zero. Over the final 100 it was 0.00689. At 200 bytes the full foreign model beat Private by 0.02077% of the original charge. The historical local fit beat the foreign fit by 0.02246% and won all 16 seed means. Each donor panel was reused twice, and all panels saw the same nine queries.

Moving the predecessor one position around the preceding word, with the prior retrained and the same number of predictions, cost 1.00122 bits per byte. Every fixed optimum on the nine queries used a width divisible by eight. This could reflect common digital representations. Expanding from arithmetic and memoryless rules to all 8,192 fixed program and width pairs saved only 0.03941 bits per byte in hindsight before considering other controls. A [symmetry analysis](results/REDUNDANCY.md) reduced the grid to 6,976 representatives without changing any optimum on any of the 18 support and query fragments. The original mixtures kept their registered weights.

Increasing training history gave successive savings of −0.002469, +0.006041 and +0.002722 bits per byte averaged over the three prefixes. The fourth round had the lowest loss. The first transition regressed and the final gain shrank. These deterministic curves on familiar data do not establish sustained improvement.

## Why a larger search for starting weights would fail

For this fixed set of width-averaged programs, a uniform Bayesian mixture gives each path 1/256 of the initial mass. Even the ideal starting distribution for the entire outcome can therefore save at most eight bits over uniform before final rounding. The 2% threshold here requires roughly 133 bits per query. The [exact replay and derivation](results/PRIOR.md) bound the rounded gain at **0.113621%** of the original charge on these queries, with each single-home omission below 0.118%. This covers the standalone online prior change only. A learned rule that changes how a recipient forms or updates its predictors could operate outside this bound.

## Limits and evidence

The [full report](results/RESULTS.md) gives all comparisons, history interventions, timing, memory costs and restart checks. The [receipt](results/summary.json), [price archive](results/paths.npz) and [reproduction guide](../interleave/REPRODUCE.md) support an offline audit. The screen waives fitting, search, storage and extra evaluation costs. The original native control is present in both full menus. The reference also includes the learned memoryless mixture. No matched native training, retention test or unseen-family trial qualified.
