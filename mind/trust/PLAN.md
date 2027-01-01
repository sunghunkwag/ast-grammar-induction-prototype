# Causal trust in transfer · four-generation development test

The [screen](SCREEN.md) passed at 5.9694% under the original common tariff. Choosing in hindsight from eight groups saved only 0.6233%. The matrix alone offered 0.2297%. Billing both predictors separately raises cost by at least 42.6140% on these short home streams. These [measurements](results/screen.json) authorize testing the whole transfer decision. No diagnostic table, outcome or hindsight choice enters the learner.

## Intervention

A is the original full hiring predictor with imported address programs and learned scoring matrix. B uses the same seed and learning code with private scoring matrices and no address import. Both issue quantized probabilities before disclosure. Their updates are independent of the gate. The shared rule predicts a convex mixture with a sigmoid weight on A. Its twelve inputs are as follows.

* A constant.
* Three moving means of B minus A squared error, divided by their moving mean absolute difference plus 1/64. Rates are 1/4, 1/32 and 1/256. Only previously revealed bits enter these private histories.
* Current variance of B's eight resident forecasts minus the variance of A's, divided by the sum plus 1/256. Also the absolute difference of A and B forecasts.
* Six products between the three error and two disagreement inputs.

Start at zero weights. Bound the logit at ±12. After scoring and reveal, update by the natural log likelihood direction (y−p)(A−B)t(1−t)x / (p(1−p)) for outcome y, unrounded mixture p, trust t and feature x. Use AdaGrad with step 0.25 divided by sqrt(1 + accumulated squared direction), clipping coefficients to ±4. Only coefficients transfer at birth, with a fresh optimizer. Keep target feedback and local history out of donor training.

## Matched comparison

Use the [hiring design](../hiring/PLAN.md), seeds 1–16, four generations, 256 new bytes each from the nine homes in order each generation. Independently fork the six public newcomers at each generation on their same first 200 bytes. Verify both component paths against every published full and cold birth, and the first solo path against previous solo. Do not tune or stop based on scores.

Evaluate joint, errors only, disagreement only and intercept only as independent heads on the two predictors. Mask absent features during prediction and update. Also evaluate a fresh joint rule, the inherited rule frozen on target, fixed half, always transfer and always cold. Compute frozen updates in shadow. No head affects any other. All predictions are collected in a common execution.

Replace all donor work in the two solo controls with replay. Both components are cold. A uses the [original cyclic replay](../REALLOCATION.md) and B spends as many steps repeating its most recent eight disclosed bytes, both ending in identical context. Report A and a joint blend. Since the replay labels can differ, compute gate updates in shadow on replay ticks. Solo trust and error histories learn from fresh paired predictions only.

Match 256 × (2,304 × generation + 200) neuron steps per birth with six gate calculations and updates per paired tick. Charge 3,456 bits for two 1,536-bit predictors and twelve float32 weights plus 1/65,536 bit per step. Also report actual program costs, including the cheaper single path and splitting donor programs over six recipients. Count physical work once per shared execution. Matching is per generation at 200 fresh bytes. Prior work increases across generations and solo spends its budget gradually.

## Decision

Average raw cumulative bits per byte at 25, 100 and 200 fresh bytes equally for each target, then average six targets equally within seed. Report paired differences and two-sided 95% Student intervals across the 16 seeds. A pass requires three consecutive strictly positive, nonshrinking savings in learning cost in the same 12 or more seeds, positive nonshrinking aggregate gains and positive lower bounds on each. At 200 bytes in generation 4 require positive lower bounds on savings against transfer, cold, fresh, solo, solo blend and both single-feature-group ablations. Report incremental progress relative to transfer. Require lower actual cost for economic claims.

Check step prices, no-op rejection, suffix invariance, replay causality, gradients, masks, restart and frozen behavior before the comparison. Use the Linux sandbox, local checkpoints and a separate final seed 16 research checkpoint. Stop after a failed development gate. Leave exam and replication worlds sealed. Publish failures first. No merge.
