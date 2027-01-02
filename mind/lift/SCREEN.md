# Can a learned reversible representation transfer?

Register from e9bd4cb before implementation. [Parse](../parse/README.md) improved over one split but lost to equal-volume local training in all nine homes. Even perfect choice among those terminals every eight bits left only 0.2322% room. Test a different hypothesis. A shared pair of reversible integer lifting steps may expose coarse values and details that are easier to estimate independently from short private histories. Learn only which operations to apply. No symbol, count, domain identifier or future bit enters a transferred rule.

## Fixed decision

Reuse exactly the spent [Parse data](../parse/SCREEN.md). Split the first 1,024 original bytes per home into eight separate 128-byte training histories. Support [18025,18225) and query [18225,18425) each start empty. Only weather maps to [6400,6600) and [6600,6800) of the verified [2016–2025 continuation](../worlds/CONTINUATION.md), SHA256 ea27aa5e5df757354d4d85eb68ea3ae575245ca52568a30b7a09c3355b5098c3. Preserve both unspent pairs, development newcomers and sealed exams. This is exploratory.

Restore the original 16 generation-four paired seeds and nine home destinations. Recheck the seven sandbox and neutral paths and the seed 16 wake at support byte 81. Retain the 357 other earlier prices. Charge column-zero query loss plus 144 × (5,504 + 51,200/65,536) bits. Require **both** of the following positive savings totals to reach 2% of the full charge before rounding.

1. The best complete trajectory among 135 foreign fits with free fallback per visit to the best of 364 earlier paths.
2. Only paired Lift with free fallback to the best Base path (0–370).

Use exact fractions of the stored binary64 prices. For the first envelope sum individual wire prices in units of 2⁻⁴⁹ bits, deduct a millionth of a bit per query and round down as in [Parse](../parse/capacity.py). Also report free switches every 16 bits and every bit and a normalized forecast from the two outcome maxima. Keep oracle choices separate from all predictions.

Below either threshold omit this family, publish failures and complete the diagnostic checks. A spent-data pass requires independent prospective registration on fresh home observations. Only fresh qualification could permit a native learner under the [original wall](../lens/PLAN.md). No equal-compute transfer inference follows from free training, storage, search, extra updates, inference or fallback in this external Python screen.

## Reversible block models

Use widths w = 2, 3, 4 and K = 2^w. From tick zero read four consecutive symbols x0 through x3 of w raw bits each, most significant first. No real tick is skipped. For a pair (a,b) let

    d = (b - m*a) mod K
    signed = d if d < K/2 else d-K
    c = (a + floor(u*signed/2)) mod K

Return (c,d). The ordered choices of (m,u) are (0,0), (1,0), (1,1), (1,-1), (-1,0), (-1,-1). The first stage applies choice f to (x0,x1) and (x2,x3), producing (A,D) and (B,E). Apply stage g to (A,B), giving (C,F). The four modeled coordinates are (C,F,D,E). Index programs by 6f+g from 0 through 35. For the disrupted pairing control use (A,E) at stage g and model (C,F,D,B). Every program is a bijection. No predictor has access to any undisclosed coordinate.

Maintain private counts per coordinate of its value and its change modulo K from the previous completed block. The initial previous value is zero. At N completed blocks the mass of coordinate value z is

    (1 + count_value[z] + count_change[(z - previous) mod K]) / (K + 2N).

Multiply these four masses. The sum over all K^4 raw completions must be one. Before forecasting a bit, sum over completions consistent with the disclosed prefix, including all possible suffixes. Divide the mass extending by a one by the current mass. Equivalent exact factorization is allowed. Round to nearest integer after multiplying by 65,536, ties up, clip codes to [128,65408]. Update both sets of counts only when all four symbols are disclosed. Score incomplete tails by prefix marginalization without updating. Verify normalization by exhaustive small cases, inverses at all widths, changed suffixes, a second calculation and mid-block restart.

## Training and comparisons

For each historical segment separately, compute all 108 complete causal code paths including tails. Sum per-bit observed wire prices rounded to 2⁻²⁰ bits, nearest with ties up. For each width choose the program minimizing summed cost on the selected histories, breaking ties by lowest index. Paired fit i uses segment (i−1) modulo eight in each of the eight other homes. Also fit the 127 nonempty even subsets of the eight panels in ascending mask order and append Local. Each recipient starts all counts at zero. Mix the three selected width trajectories with equal prior via exact Bayesian updating on issued wire codes through the previous tick, rounding nearest with ties up. This calculation uses integer products. Retain the independent width paths by digest.

* 364 Local uses the destination's own eight historical segments. 365 Replay refits each width by least cumulative price on completed private blocks of that width before predicting the next block, same rounding and ties, with all programs maintained in parallel. 366 Identity uses (0,0) for the pair of stage indices. 367 Difference uses (1,1). 368 Average uses (2,2). 369 Uniform mixes all 108 fixed trajectories directly with equal priors and prefix likelihoods. For this large mixture only, use the existing [numerical implementation](../interleave/mix.py) checked against exact arithmetic within one wire unit. 370 Blend mixes Replay, Identity, Difference, Average and Uniform by exact Bayesian updating on their five issued paths.
* 371 Lift uses the paired foreign fit. 372 Cross disrupts second-stage pairing without refitting. 373 Single keeps f and sets g to 0. 374 No update replaces both stage choices by their corresponding zero-update choices (0,1,1,1,4,4). 375 Shallow refits against the same training prices restricted to g = 0. 376 Detail refits restricted to zero update at both stages. Save final-fit Cross, Single and No update separately. Only Lift can qualify.
* Base includes columns 0–370. Full adds 371 and Null adds 372. Minimize complete support cost once per visit with first-index ties. Repeat excluding 0–5. Require lower opening 25-byte and last 100-byte loss against Local, Replay, Uniform, Blend, Horizon Axis (327), Cross, Single and No update for paired and final fits overall and after omitting each home in turn. This diagnostic cannot change eligibility.

Retain all seed results, 25, 100 and 200-byte prefixes, accuracy with ties to one, disjoint windows, descriptive paired Student 95% intervals over nine home means and eight historical panels, every omission and forecast aliases. Preserve chronological rounds of two panels each, [all 2,520 orders](../merging/ORDER.md), original robustness test and [retention](../partial/RETENTION.md) using complete reset 1,024-bit segments and the same rounded tick prices.

## Diagnostic limits

For each query grant a perfect prior over all 108 fixed paths. The ideal Bayesian mixture price is bounded below by the best complete individual price. Nearest rounding after mixing can inflate likelihood by at most 257/256 per tick since all component outcome codes are at least 128. Calculate exact product floors to whole bits per query, then subtract one millionth of a bit and offer free fallback to the 364 prior paths. Separately grant a new best trajectory at every aligned 48-bit boundary, including the tail, and every 16 bits with continuous shadow histories. Report ideal and wire limits with all omissions. These do not cover arbitrary new coordinate estimators or changes to the shadow states.

Compare raw Lift to Identity, Single, Shallow, No update and Detail on all paired queries. Count paired stage choices, effective second stages and fits affected by the controls. Diagnose whether fewer dependencies remain between coordinates by comparing the empirical sum of four marginal entropies on complete blocks of paired training segments and entire queries with the same fits. Compute each segment separately and average its bit rates equally across widths. The joint empirical entropy is invariant under the bijection. For evidence that a second stage decorrelates and helps, require lower summed marginal entropy on training and query and lower complete raw query loss against both Single and Shallow overall and with every one-home omission. This descriptive check cannot change eligibility. The entropy calculation sees answers and never issues a forecast.

Use four CPUs and 16 GiB, the exclusive comparison lock and bounded digest-checked receipts. Keep the C sandbox unchanged. Publish aggregate statistics, prices, hashes, physical times and logical work including search, verification, earlier cost reuse and evaluation. Keep raw streams private.
