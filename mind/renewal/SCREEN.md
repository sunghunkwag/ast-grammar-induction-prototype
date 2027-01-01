# Can foreign experience tell a private model when to forget?

The [copy experiment](../cursor/README.md) found that occasional errors can be worth ignoring. A donor may still know how persistent a change must be before old statistics become harmful. Test a rule for discarding **all private frequency counts** on selected block boundaries. First bound every possible schedule, including ones no causal rule can discover. Separately ask whether a rule fitted on earlier observations of other homes helps in forward use.

## Fixed inputs

Start from da4da82. Use seeds 1–16, the original coupled generation-four checkpoint digests, and only the nine verified home streams. Use support bytes [6825,7025) and query [7025,7225) with separate fresh recipients and private state for each. Preserve pooled slots 0,14,7,8 and a fresh local worker's slots 0,14. Check the entire pooled packet sequence and final state under an alternate execution and the seed 16 first support at an 81-byte restart. Test a changed suffix. Keep every development and examination input closed. The worker remains unchanged. The external judge makes all counterfactual calculations.

## Private counts and the retrospective limit

Split each fragment into 16-bit blocks. Use all raw bits, most significant first. At each tick look up the suffix of length 0, 3, 6 and 9 of previously disclosed bits, padded with zeros on the left. Use the mean of four predictions (ones + 1/2)/(visits + 1) over matching suffixes since the last reset. Count only earlier ticks. Reset counts before a block, keeping the suffix itself. The first block starts empty. Search all schedules of resets at the subsequent 99 boundaries. The reset acts jointly on the four counts. For each schedule separately consider the standalone probability, its equal mixture with the original delayed slot 14, or its equal mixture with fresh slot 14. Keep the mixture fixed throughout. Mix unrounded values with the decoded native probabilities. Round once to the nearest 16-bit wire code, ties up and clipped to [1,65535].

Compute each possible segment loss and minimize the sum over segmentations by dynamic programming. The best cost ending before block b is the minimum over a below b of the best cost ending before a plus the loss of segment [a,b). Break ties by smaller a. Roundoff in summing positive losses must be negligible at the decision threshold. Reconstruct the path, rescore its wire predictions, and record its reset count. This is a limit for the specified hard reset schedules, with free access to outcomes and no policy cost. It does not cover continuous mixtures of memory ages.

## Timing decisions without query hindsight

For a boundary before block b use the following quantities. On block b−1 compute the no-reset standalone loss minus the standalone loss starting with empty counts at b−1. Repeat with counts starting at max(0,b−4). Use 16-bit wire losses. Bin each difference by cut points −2, 0 and 2 bits, equality goes to the higher bin. The cell is four times the first index plus the second index. The disclosed training response for boundary b is the no-reset loss minus the loss of an empty start on block b alone. Clip to [−8,8]. These signals are invariant to the chosen schedule. The response can only enter a private decision after that block ends. Use b from one onward.

Train on the first eight disjoint 128-byte segments of each home separately. At seed i take segment (i−1) modulo eight from each of the other eight homes. A historical local control uses all eight segments of the destination. In each cell sum responses and divide by the number of observations plus eight. Pass only these 16 values. Private recent evidence is the sum of all earlier responses in that cell within this fragment. Reset when private evidence plus 16 times the transferred value is strictly positive. This tests whether a fixed prior helps while the private predictor specializes. Include a frozen prior alone, private alone, the same adaptive rule with permuted prior (NumPy PCG64 at the paired seed), and the adaptive historical local control. No actual observation or schedule is exported from another home.

## Single decision and diagnostics

Include the six native forecasts in the specified order followed by neutral half. Then for each schedule below use all three mixture choices in the specified order.

1. Never reset, periodic reset every 1, 4 and 16 blocks, then a constant probability of reset of 1/8 per boundary with draws from a new PCG64 at the paired seed, reused across fragments.
2. Private alone, adaptive foreign, frozen foreign, permuted foreign, historical local.
3. Hindsight minimum, one independently optimal schedule per mixture, excluded from all forward comparisons.

The reference uses the first seven columns plus every choice through Private alone. Add only the three hindsight minima with free fallback. Divide the total reduction in whole-query minima over 144 visits by summed original pool raw loss plus 5,504 program bits and 51,200 steps at 1/65,536 bit per step per query. Only if the unrounded opportunity is at least **2%** proceed to a registered causal C learner and the original matched 16-seed transfer wall. Otherwise omit this family. Never supply hindsight decisions to the worker.

For forward comparisons select each menu's cheapest whole support trajectory and freeze its index for the query, first tie wins. Compare adding adaptive foreign to the reference with adding permuted foreign. Compare individual groups including each ablation and standalone paths. Report query prefixes of 25, 100 and 200 bytes, matched seed and eight donor panel uncertainty, omission sensitivity, resets, duplicate paths, work and checkpoints. In a separate history check pool the first 2g panels in each other home for rounds g=1 through 4. Evaluate only the standalone adaptive path on identical queries. Measure adjacent savings in the three-prefix average, changes in resets and comparison to private and never. This single deterministic history has no decision power. No result here establishes transfer on new kinds.
