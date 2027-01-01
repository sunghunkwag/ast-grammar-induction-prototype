# Is the cost of excluding multiples of eight specific to those lags?

This exploratory diagnosis follows the [role results](results/RESULTS.md). Removing lags divisible by eight raised standalone loss by over one bit per byte. Merely shrinking the candidate set, changing decision cells or fitting a different table could matter. Compare eight removals of identical size. No opportunity decision or development evaluation may use these contrasts.

## Matching and interventions

Keep the same raw-bit training segments, 16 paired seeds, nine homes, 200-byte queries, likelihood, rank statistics, block schedule, ties and exact training-cost arithmetic as the [primary protocol](SCREEN.md). Use no support selection or native blend. For each residue r = 0,…,7 remove exactly the eight lags in 1,…,64 congruent to r modulo eight. Rank the remaining 56, including at time zero. Use every intervention below for every residue.

1. **Positions only.** Replace the six ranked positions in the recipient. Use the original dynamic action at every block, retaining rank masks and widths. Reindex all counts from the same private history.
2. **Also update cells.** Use the new evidence cells with the original learned dynamic table.
3. **Also refit.** Train a separate foreign table with that removal using the corresponding new cells and apply it in the recipient. This reproduces the registered Excluded arm at r = 0.

Reconstruct the complete dynamic bank and original r = 0 intervention. Require identical lag orders, cells, historical totals, fitted rules, wire hashes and prefix losses in both original conditions. Share work only for identical training panels. Keep the forecast digest, 25, 100 and 200-byte prices, training digests and compact rule or action evidence. Report CPU and elapsed seconds, number of ranking and memory operations, fitting and evaluation. Use the comparison lock, bounded working memory and atomic receipt. No raw data in the publication.

## Estimands

For each stage show the 200-byte excess loss versus the original dynamic path for all eight removals. The main contrast is the excess for removal zero minus the mean excess for the other seven. Report the contrast by home, by prefix, over all 16 seeds and with descriptive 95% intervals on eight reused panels. Include leave-one-home ranges. Positive values mean that removing multiples of eight is more damaging. Decompose the final contrast into the positions-only value, change from updating cells and further change from refitting. Keep all signs.

Call the effect specific to these positions only if at **both the first and final stages** zero gives strictly the largest mean 200-byte penalty, the contrast exceeds 0.10 bits per byte, its 95% panel lower bound is positive and the contrast stays positive after omitting each home in turn. Repeated panels provide no independent kind-level inference. The manipulation tests a set of relative lags, without distinguishing file encoding from genuine periodicities in the observed process. It neither tests absolute alignment of a starting position nor justifies a domain-specific byte rule.
