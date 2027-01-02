# Can donors teach how to apply past changes to a new value?

Register from 1745998. The [earlier census](../gaps/results/REACH.md) found 16.22 percentage points of excess coverage on first appearances. It conditioned on novelty and gave no price to wrong guesses. Test a shared rule for reweighting exact private transformations prospectively, before knowing whether the next value has appeared. This can put probability on new identities that the [return clocks](../gaps/results/IDENTITY.md) could never distinguish.

## Decision

Retain the [home protocol](../gaps/SCREEN.md) with all nine familiar destinations, original 16 generation-four seeds, sandboxed C schedules, independent Python judge, raw bits and restart at byte 81. Use logical support [16025,16225) then query [16225,16425). Weather alone uses [4400,4600) and [4600,4800) of the [registered continuation](../worlds/CONTINUATION.md), SHA-256 ea27aa5e5df757354d4d85eb68ea3ae575245ca52568a30b7a09c3355b5098c3. Check digests and report excluding weather. Historical observations are the first 1,024 original bytes from each home split into eight disjoint 128-byte segments. Seed i pools segment (i−1) modulo eight from each of the eight other homes. Local pools all eight segments of the destination. Reset at every fragment. No newcomer, sealed input, label, identity or query observation enters these historical fits.

On each of 144 visits give Analogy free fallback to minimum whole-query loss over Base columns 0–206. Only if adding column 207 saves at least 2% of pooled raw loss plus 144 × (5,504 + 51,200 / 65,536) bits, using unrounded totals, implement a native learner. Below threshold omit the family. This optimistic decision grants selection in hindsight and waives support, additional fitting, search, storage and inference. Record costs separately. Keep all earlier development and examination gates unchanged. No alternative result can qualify this study.

## Private proposals

Group successive bits high bit first from tick zero, separately at widths w from 2 through 17. Use the [unchanged private base](../spectrum/SCREEN.md#private-prediction) A(y) = B(y) + 4,096 × (r(y) + 4D(y)), with B the private bit tree including one token per word, r the earlier occurrence count and D the observed transitions from the latest word to y. Fix masses at group start. The first group's bit tree is uniform. Never read a transition until both words are complete. Store at most 800 words, 799 transitions and a buffer of the latest 128 adjacent transitions per width.

For each buffered transition a → b, in chronological order, propose x XOR a XOR b and (x + b − a) mod 2ʷ, where x is the most recent word. Retain proposals for known and unseen words. Deduplicate by proposed value. Each transition votes once per operation, including coincident outputs. Use these indices.

* k is zero if unseen, one otherwise.
* o is 0 for XOR alone, 1 for addition alone and 2 for both.
* v is 0 for one vote, 1 for 2–3 and 2 for 4 or more.
* d is the minimum Hamming distance between x and the origin a of any contributing transition. Index m is zero for d = 0, one for 0 < 4d ≤ w and two otherwise.
* s is 1 if B(y) × 2ʷ ≥ 2²⁰ + 2ʷ and 0 otherwise.

Use cell 54k + 18o + 6v + 2m + s for each proposed value and the single cell 108 for every other value. Empty buffers have just cell 108. Multiply A by the cell factor and normalize over the entire alphabet. At each bit sum masses over matching completions, scale the conditional probability of one by 65,536, round half up exactly and clip to 1–65,535. Combine widths with interleave.mix.mixture using equal starting weights and previous wire losses. Score before disclosure, including partial tails. Update only on completed words.

## Learning

For each width allocate 65,536 exposure units per complete group to the cells in proportion to unadjusted A. Floor the quotas then assign remaining units by decreasing fractional remainder, lower cell first on ties. Add one hit to the realized cell. After pooling the registered observations, let h and e denote cell hits and exposure units. Let u be the number of segments divided by eight. Estimate a smoothed likelihood ratio with half an observation per cell per unit of volume. Export the following integer factor and nothing else.

    clamp(round_half_up(2048 × 65536 × (2h + u) / (2e + 65536u)), 128, 32768)

An empty fit has factor 2,048 everywhere. The transfer payload is 16 × 109 unsigned 16-bit values, 3,488 bytes. Online uses strictly previous groups of its own fragment and u = 1. For feature removals sum h,e over the removed axis before smoothing and leave cell 108 separate. Use exact integer arithmetic. No training uses future evidence from the current group.

## Comparisons

Keep all 203 prior columns, including Neutral at 194. Append 13 paths in this order.

1. Uniform mixes the private base distribution with uniform over the distinct proposals in equal proportions. Online and Local follow. Copy mixes the base equally with the empirical distribution of exact destinations b in the buffer, counting multiplicity. Both mixtures revert to A when empty.
2. Analogy uses the foreign fit. Displaced substitutes the penultimate word as x for proposals and matching only. Keep A unchanged.
3. No match, No votes and No support remove m, v and s respectively through historical projections.
4. XOR alone and Add alone each recompute cells with only that operation using the unchanged foreign fit. Rotated replaces the origin for the distance calculation only with the preceding buffered transition's origin, wrapping the first to the last. The changes, proposals and private probabilities stay fixed.
5. Bits uses B alone.

Full adds Analogy to Base. Null adds Displaced. Repeat excluding 0–5. Preserve Previous 0–202 and Native 0–6. Lock selections using whole support alone with ties to the lowest index. Report 25, 100 and 200-byte prefixes, disjoint windows, duplicate paths, seed and historical panel intervals, and single-home omissions. Require positive last-window savings over Online, Local, Neutral and No match for both the paired fit and final pooled fit, including each omission.

Use the [registered acquisition test](../merging/ORDER.md). Evaluate every nonempty even subset, all 2,520 pair orders, original chronology, first and latest pair controls and four growing-volume fits at u = 1. Preserve the original criteria. Limit training per destination to 140 regular fits and 25 removal projections including final No match. These diagnostics cannot replace the chronological test or authorize implementation.

## Independent checks

Test small alphabets, chronology, exact buffer eviction, duplicate votes, normalization, ablations, causal prefixes, isolation and restart. Independently rebuild training counts and estimates, eight paired support and query fits and the final pooled query fit, copying state after bit 648 and checking the rest. Fix the width of each paired fit by lowest support loss, smaller width on ties. At that common width compare all additions and Neutral on complete query words. Split ideal loss into probability of a first appearance versus a return and conditional identity, with the wire residue. Split by final bit through byte 25 and later. Report coverage by novel versus known and proposed versus missed. Require improved first-appearance identity against Displaced, Online, Local and No match over the full query and after byte 25, with nonnegative wire savings on returns against Online and Local, including each single-home exclusion.

Apply the [fixed-factor certificate](../spectrum/BOUND.md) with 109 cells, unmodified A and arbitrary real multipliers in [128,32768] per query and width. Compare free cell choice at every word and free proposed versus unproposed status only. Grant the best compatible cell on a partial tail for the fixed case. Include ideal and conservative wire limits, exact posterior checks and omissions. These are answer-dependent bounds only.
