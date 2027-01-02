# Can donors teach the timing of individual returns?

Register from b257b98. The [frequency correction](../spectrum/results/CAPACITY.md) could never change the ordering of equally frequent values. [Short-term population movement](../spectrum/results/SHRINKAGE.md) helped late. Test whether each value's own intervals reveal when to expect it again. A shared discrete hazard ratio can act differently even on candidates of equal count.

## Decision and scope

Use all nine original homes and 16 paired generation-four seeds. Preserve the [previous constraints](../spectrum/SCREEN.md), sandboxed C schedules, external Python judge, raw bits only and 81-byte wake. Use logical support [15625,15825) and query [15825,16025). Weather alone moves to [4000,4200) and [4200,4400) in the [2016–2025 continuation](../worlds/CONTINUATION.md), SHA-256 ea27aa5e5df757354d4d85eb68ea3ae575245ca52568a30b7a09c3355b5098c3. Recheck digests and report excluding weather. History is the first 1,024 original bytes of each home split into eight 128-byte segments. For seed i pool segment (i−1) modulo eight from every other home. Local uses all eight earlier segments of the destination. Reset each fragment. No newcomers or sealed data.

Add only Gaps to Base with free fallback to the cheapest whole-query path in columns 0–194 on each of 144 visits. Require unrounded savings of at least 2% of pooled raw loss plus 144 × (5,504 + 51,200 / 65,536) bits. Omit the family below threshold. Waive fitting, extra inference, support, selection, search and storage only in this optimistic decision. Record these costs separately. No secondary result changes this decision or later gates.

## Competing clocks

For each width 2 through 17 read disjoint groups high bit first from tick zero. After t completed groups, a candidate word y has count r, last observation index j (zero based), and age a = t−j. For r at least two use the last min(3,r−1) completed interarrival gaps of y. Let g be their upper median (larger of two). Derive four indices before the next observation.

* b is 0 for counts 2–3 and 1 for counts at least four.
* d is the zero-based age bin 1, 2–3, 4–7, 8–15, 16 or more.
* s is 0 for identical past gaps, 1 for unequal gaps with largest at most twice the smallest, and 2 otherwise.
* u is 0 for 2a < g, 1 for 2a ≥ g and a < g, 2 for a = g, 3 for g < a ≤ 2g and 4 for a > 2g.

Use cell 75b + 15d + 5s + u. At each complete disclosure, every candidate with r ≥ 2 adds one exposure to its previous cell and only the realized eligible candidate adds a hit. An ongoing wait accumulates exposures and never a fabricated terminal hit. No incomplete word updates history. Unseen words and singletons carry the neutral factor 2,048 in cell 150, with no exposures or hits. Bound each private dictionary to the words already observed in 1,600 bits. At most 800 complete words, 799 transitions, four latest indices per value and 114 eligible clocks per width at a time. Never transfer identities.

Use integer mass A(y) = B(y) + 4,096 × (r + 4D(y)), the [unchanged private base](../spectrum/SCREEN.md#private-prediction) with its exact bit tree B and previous transition counts D. Multiply by the word's cell factor. Freeze these masses through a group and sum over completions for each next bit, including partial tails. Divide one mass by the combined mass, scale by 65,536, round half up exactly and clip to 1–65,535. Combine widths by interleave.mix.mixture with equal priors and past wire losses only. Score before disclosure.

## Estimation

For each width and cell use total hits h and exposures n. Its parent has the same b and d but pools both s and u, giving H and N. Let v be the number of included historical segments divided by eight. Estimate parent hazard p = (H + v)/(N + 4v), then shrink the cell hazard toward p with 8v trials. Export only the relative multiplier

    clamp(round_half_up(2048 × (h + 8v p) / ((n + 8v) p)), 128, 32768).

Use integer arithmetic. The 16 × 151 unsigned 16-bit table including neutral occupies 4,832 bytes. Online starts empty with v = 1 and updates after complete words. For removals pool h,n over the missing axes before smoothing. Pool the same missing axes in the parent if applicable. This is a relative hazard weighting of competing word proposals. Even a factor of two per group can matter over 200 eight-bit groups. The required gain is roughly 132 bits per visit. Measure feasibility directly.

## Comparisons and growth

Keep all 191 prior causal paths. Append twelve columns, in order.

1. Recency assigns one token per word plus 2^width × floor(1024/a) to each known value.
2. Online, Local and Neutral use the online fit, equal-volume local fit and constant 2,048 respectively.
3. Gaps uses the foreign fit. Rotated moves completed gap histories one position forward in order of first appearance within each exact prior count r ≥ 2, wrapping around. Thus the first receives the last history. Keep the recipient's age, count and private mass.
4. No relative, No spread and No age remove u, s and d respectively. Keep all other indices, so No age can still use age through u. Only No age also changes the parent.
5. No direct removes D. No bits spreads B uniformly within the alphabet. Keep the original factors and training.
6. Frequency uses one token per word plus 2^width × r.

Base includes the first four additions. Full adds Gaps, Null adds Rotated. Repeat omitting 0–5. Keep Previous 0–190 and Native 0–6. Lock forward choices on cheapest whole support with ties to the lowest index. Report 25, 100 and 200-byte prefixes and disjoint windows, all paths, duplicates, single-home omissions and descriptive paired intervals across seeds and eight historical panels. Require positive last-window savings over Online, Local, Neutral and No relative, including each omission for both the paired rule and the final fit.

Retain [all schedules and criteria](../merging/ORDER.md), chronology first. Use 127 nonempty even subsets, two additional segments per donor each round. Compare keeping all, the latest pair and the first pair. Also fit four growing-volume controls keeping v = 1. Bound historical search per recipient to 140 regular fits and 25 removal projections including the final No relative control. No schedule can replace chronology.

## Independent tests and identification

Check exact small alphabets, equal-count rotation, relabeling of clock statistics, censored waits, causal prefixes, reset, isolation and restart. Independently reconstruct historical training and the eight foreign panels plus the final query fit, copying private state after bit 648. Use the lowest-loss Gaps width on support, breaking ties by smallest width, for all controls on each panel and home. On complete query words decompose losses into earlier count and identity given count, keeping the wire residual. Require positive savings in conditional identity against Rotated, No relative and Online for the whole query and after byte 25 including every single omission. Assign by final bit. Report coverage of repeated values and of eligible competitors within each count.

Use the [previous convex certificate](../spectrum/BOUND.md) with these new cells to relax fixed factors to any real values in the registered box per width and query, including free choice of the neutral factor. Within each cell keep A. On a partial tail grant the best conditional probability in any cell. Compare with free cell choice at every group and free choice of eligible versus ineligible only. In each case allow hindsight width and Base fallback. Include ideal and conservative wire limits, one-unit posterior verification and every destination omission. These limits use outcomes only for diagnosis.
