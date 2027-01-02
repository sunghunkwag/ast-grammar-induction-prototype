# Can other domains teach a recipient how to fit a joint regression?

Register from c7b21d0 before implementation. Even seeing each next answer and blending the previous two estimates freely [could save at most 1.333%](../partial/results/CAPACITY.md). Here every recipient can learn signed coefficients outside that range and revise one coefficient in response to evidence on another. Donors teach the initial relative precision of groups of coefficients. Only the recipient sees its fitted relationships.

## Decision and observations

Preserve the [home protocol](../partial/SCREEN.md), all 229 paths, original generation-four checkpoints, 16 paired seeds, nine familiar homes, C sandbox and independent Python pricing. Use logical support [16825,17025) then query [17025,17225). Weather alone uses [5200,5400) and [5400,5600) of the [verified 2016–2025 continuation](../worlds/CONTINUATION.md), SHA-256 ea27aa5e5df757354d4d85eb68ea3ae575245ca52568a30b7a09c3355b5098c3. Verify original and continuation digests. Use the first 1,024 original bytes per home as eight disjoint historical segments of 128 bytes. Seed i takes segment (i−1) modulo eight from each of the other eight homes. Local uses every segment from the destination. Each history, support and query starts empty. No metadata, newcomer or sealed observation enters the study.

At each of 144 visits compare the cheapest whole-query trajectory in Base (0–232) against that minimum with Ridge (233) added. Sum reductions and divide by pooled raw query bits plus 144 × (5,504 + 51,200 / 65,536). Implement only at or above 2% with unrounded charges. Otherwise omit the family. This optimistic screen grants the judge free retrospective fallback and waives support, fitting, inference, selection, storage and search. Account separately for all work. No diagnostic, ablation or secondary result can qualify a learner. Keep all development and examination requirements unchanged.

## Recipient calculation

Use high-bit-first widths w = 2 through 17, each starting at tick zero. Keep a separate private regression for each width and position j within the word, both ordered ascending, for 152 positions in total. Map every disclosed bit to −1 or +1 and missing values to zero. Let a and b be the bits at position j in the preceding and second preceding words. Let c and d be the immediately preceding and second preceding bits within the current word, zero for missing prefix positions. Use x in the following fixed order.

    1, a, b, ab, c, d, cd, ac, bc, ad

The intercept precision is 8. Group 0 contains a, group 1 contains b and ab, group 2 contains c, d and cd, and group 3 contains ac, bc and ad. Action 0 gives every group precision 8. For k in 1 through 16 give group g precision 1 if bit g of k−1 is set (least significant bit first) and 64 otherwise. Initialize coefficient vector z to zero and inverse precision P to the reciprocal diagonal. At each tick, before disclosure, compute

    v = P x
    r = 1 + xᵀv
    m = (xᵀz) / r
    q = clip(floor(32768 × (1 + m) + 0.5 + 0.00001), 512, 65024).

This link shrinks uncertain scores toward a fair bit. The 0.00001 code-unit offset fixes near-ties for both calculations. Reported forecasts use integer wire codes and common interleave.mix.mixture with initially equal width weights, updated from earlier bits. Score partial tails. After the true signed bit y arrives use the old values on the right in both updates.

    z ← z + v (y − xᵀz) / r
    P ← P − vvᵀ / r

Use binary64 and reject nonfinite results, r below 1 minus 10⁻⁹ or inverse asymmetry above 10⁻⁸. For Diagonal use the same update, zeroing off-diagonal terms of P after every step. Operations on different positions can be batched because each depends on its own earlier updates and only the disclosed prefix. Cap each segment at 1,600 bits and each position at 17 regressions per intervention, each holding 10 coefficients and 100 inverse entries. The judge may cache bounded trajectories.

## Fitting

For each historical segment fit from the first bit and accumulate predictive prices at ticks 256 through 1,023 inclusive, counting the partial tail. At each position and action sum judge loss rounded to 2⁻²⁰ bit units with ties up per forecast. Over the selected segments choose the action of lowest total price plus u × 1,048,576 units for any nonzero action, with u the number of segments divided by eight. Break ties by lowest index. Transfer just the 152 one-byte action indices. Online starts from zero costs and pays the same one-bit penalty per nonzero action. At each position it uses all earlier prices from that fragment including the opening ticks. Only historical fitting has a warmup. Use unrounded wire costs for reporting.

## Comparisons and acquisition

Append the following columns in order. Interventions keep the foreign action indices unless otherwise specified. Recompute all affected private histories.

* 229 Isotropic uses action zero. 230 Online follows the earlier private losses. 231 Local uses destination history. 232 Uniform uses a Bayesian mixture of all 17 actions within each position, with equal starting weights and previous wire losses at that position. Mix resulting width forecasts as usual.
* 233 Ridge uses the foreign table. 234 Displaced reads a and b at (j+1) modulo w of the same earlier words. 235 Diagonal drops coefficient covariance. 236 No prefix sets c and d to zero. 237 No past sets a and b to zero.
* 238 No products removes all five pair products (ab, cd, ac, bc and ad). 239 Shared pools historical action prices across positions within each width, multiplying the penalty by w. 240 No second sets b to zero. 241 No shrinkage sets m = xᵀz for prediction only.

Compare Base, Full adding Ridge and Null adding Displaced, also removing 0–5. Preserve Previous 0–228 and Native 0–6. Choose by whole support loss alone, ties to lowest column. Report cumulative costs at bytes 25, 100 and 200, disjoint windows, duplicate paths, historical panel and seed paired descriptive 95% t intervals, all single-destination omissions and costs. Require positive last-window savings over Online, Local, Uniform and Shared for the paired and final chronological fits and all omissions.

Preserve the [2,520-order test](../merging/ORDER.md), all 127 nonempty even subsets of the eight historical indices and the original four rounds of 256 new bytes per donor per round. Compare with keeping only the first or latest pair and with holding u at one. Fit 140 regular and nine shared tables per destination. For a historical retention check evaluate the cumulative, first and latest fits on the original first pair across the eight training donors and on the first and last pairs of the excluded home. Keep the [prior criterion](../partial/RETENTION.md) and use the registered historical prices after warmup with equal weight per width.

## Verification and capacity

Reproduce all historical prices from direct ridge solves on prefixes. Independently recompute all 17 standard actions on support and query and compare with the recursive calculation. For each previous design matrix X and targets Y solve (D + XᵀX)z = XᵀY and (D + XᵀX)v = x, with D the initial precision. Check normalized predictive means within 10⁻⁸ and exact wire codes. Check changed suffixes, reset, intervention isolation and the native checkpoint wake after byte 81. Reproduce paired support and query trajectories, final fit, and continuation after copying private state at bit 648. Verify exact posterior likelihood ratios within one code unit on the eight paired and final query mixtures.

At each panel's minimum support-cost Ridge width, smaller width on ties, split query loss between first appearances and returns. Assign complete words by last bit through byte 25 and later. Report tail prices. Divide each contribution by all complete bytes of the window, including fractional bytes, and give homes and panels equal weight. Require positive savings versus Isotropic and Diagonal on first appearances and nonnegative return savings versus Online and Local, overall and after byte 25, including every omission.

Use [integer log enclosures](../spectrum/capacity.py) and [the earlier wire allowance](../partial/CAPACITY.md) to bound any fixed per-position action, two free table revisions at bytes 25 and 100, and arbitrary action per bit. Keep each action's private regression trajectory intact, grant best width, include all tails and allow Base fallback. The probability floor exceeds 2⁻¹¹. Use exact tolerance checks on actual mixtures and disclose the assumption for hypothetical mixtures. These answer-dependent limits cannot qualify a predictor.
