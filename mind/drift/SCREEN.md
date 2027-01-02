# Can a recipient learn where uncertainty should grow again?

Register on b36326f before implementing the external calculation. [Remembered surprise](../metastep/README.md) helped in eight of nine homes but scrambling signed gradient memory also helped in seven. Even answer-aware selection among 135 existing histories yielded nothing. Change the predictive distribution itself. Transfer the dynamics of a private Gaussian coefficient distribution. Test whether growing uncertainty along the current measurement after unexpectedly large errors helps later predictions.

## Single eligibility decision

Use the [existing native sandbox and paired judge](../judge/extended.py), four CPUs and 16 GiB. Use all nine original homes and checked generation-four checkpoints for seeds 1–16. Use original bytes [0,1024) only for historical fits. Fresh support [17625,17825) precedes query [17825,18025). Weather alone maps to [6000,6200) and [6200,6400) of the [verified continuation](../worlds/CONTINUATION.md) ea27aa5e5df757354d4d85eb68ea3ae575245ca52568a30b7a09c3355b5098c3. Report its omission. No other domains or held-out observations. Only raw bits, high bit first. Reset every private filter and mixture for each historical segment, support and query. Score each bit before disclosing it.

Keep all 268 [existing paths](../metastep/SCREEN.md). Add Local, Replay, Online, Grid and Center as 268–272. Base is the cheapest whole query path among columns 0–272 per visit. Add only Drift (273) with free fallback. Sum savings over 144 visits. Divide by the total raw column-zero query cost plus 144 × (5,504 + 51,200 / 65,536). Require at least 2% using exact fractions of stored prices, otherwise omit this family. The opportunity is optimistic. Extra training, inference, selection, storage, search and support are waived. Record the actual work separately. A pass requires a separately registered, frozen and pushed native trial at equal work under the [original wall](../lens/PLAN.md).

The [fixed selection bound](../ridge/REPLAY.md) constrains selection of a single Grid member to roughly log₂27 bits plus wire rounding over the entire query. Drift deploys interpolated log parameters, evolving a different sequence of private means and covariances. Grid has no guaranteed minimum likelihood share of these new trajectories. No similar small bound follows in advance. Test once.

## Binary observation filter

Use widths 2–17 and one private filter per position within each width. At time t within a fragment, width w and position j = t modulo w, form a length-six column x. Start with 1. Then use the signed bits (2y−1) at t−w, t−2w, t−3w, and at t−1 and t−2 only when those last two are within the same word. Missing entries are zero. No domain, clock, width or generation label enters x. Run one update per width per bit at the active position only.

Each policy stores three log parameters a, b, c. Initialize mean m to zero, covariance P to 2^a I and surprise s to zero. Assume a probit observation with unit noise. Before disclosure let u=P x, v=1+xᵀu, r=mᵀx / √v. Emit Φ(r) rounded by floor(65536 p + 0.5) clipped to [512,65024]. Combine the 16 wire forecasts using the existing uniform prior and earlier-loss [mixture](../interleave/mix.py). After disclosure let h=2y−1, z=h r, λ=φ(z)/Φ(z), with φ and Φ the standard normal density and CDF. Use the following Gaussian moment projection, then directional process noise.

    m' = m + h λ u / √v
    P* = P − clip(λ(λ+z),0,1) u uᵀ / v
    s' = (3s + clip(−log₂ Φ(z) − 1,−1,3)) / 4
    Q  = 2^clip(b+c s',−20,−1)
    P' = P* + Q x xᵀ / (xᵀx)

Use binary64 and stable Gaussian tails. Reject nonfinite states or materially negative variance. Check positive definiteness on synthetic trajectories. At most 1,600 bits imply trace bounded by 6 × 4 + 800 for ordinary updates. Use one set of dynamics for all positions and widths. Never transfer private estimates.

## Historical fitting and controls

For each of 72 historical 128-byte segments from the first 1,024 bytes of each home, compute the actual mixed wire loss L in bits of each of 27 triples in lexicographic order on (−4,−1,2) × (−14,−9,−4) × (−3,0,3). Weight triples by 2^((min L − L)/4) normalized over the grid. Fit the weighted mean log parameters, rounding each by floor(256 value + 0.5) to signed 16-bit units. No hyperparameter search outside this prescription. Record all grid prices and the fitted loss. For several segments average the resulting integers once with ties toward positive infinity. Transfer only six bytes. For Drift take segment (seed−1) modulo eight from each other home. For Local take all eight destination segments. This matches both volume and grid work.

* Replay starts with the center (−1,−9,0). Every 256 disclosed bits refit from the complete prefix with the same grid and weights. Rebuild the private state under that policy on that prefix before predicting the next block. Width weights retain the evidence from issued predictions. Online estimates the same weighted parameters from past grid losses before every bit and keeps its existing private state through parameter changes. Grid uses the Bayesian mixture of all 27 mixed grid trajectories with equal prior. Center is the central grid trajectory.
* Apply the transferred parameters to each of these interventions, in order starting at 274. Scramble cyclically rolls both axes of P' forward one coordinate after each update, keeping m unchanged. Constant fixes c=0. Static sets Q=0. Fixed holds P at its initial value. Scalar replaces P' by its mean diagonal times I. Diagonal keeps only its diagonal. Point issues Φ(mᵀx) with unchanged updates. Error sets P' to (2^a + Q) I, discarding directional and accumulated uncertainty. Isotropic adds Q I/6 to P* in place of the rank-one process term. Reverse negates c. These are causal controls. None can authorize a trial.

## Diagnostics and checks

Choose Base, Full adding Drift and Null adding Scramble by support with first-index ties. Repeat after removing 0–5. Include complete-query hindsight, forward selection, repeated forecasts and disjoint windows 1–25, 26–100 and 101–200. Report paired savings, descriptive 95% Student intervals by home and historical panel, seed outcomes and omissions. Duplicate panels are dependent. Require positive final-window savings against Local, Replay, Grid, Error, Scramble and Constant for the paired fit and chronological final fit, overall and with each destination omitted, to support the proposed role of adaptive, directional uncertainty. Neither this nor any diagnostic changes eligibility.

Evaluate all eight panel fits and 127 nonempty even subsets of historical indices, adding 256 bytes per donor per round. Preserve all [2,520 orders](../merging/ORDER.md), cumulative, first and latest comparisons, omissions and alias counts. Use the [retention criterion](../partial/RETENTION.md) on all 1,024 bits per segment with mixed forecasts and all three sets. Bound selection over the 135 foreign histories with complete, three-window, single-bit and normalized hindsight as in the [previous study](../metastep/results/ENVELOPE.md). Measure initial and final accuracy and historical cost versus Center and Grid. Do not tune using queries.

Verify the moment update independently, raw-prefix isolation, state and mask isolation, covariance positivity and ablation effects. Independently reconstruct fits, controls and all foreign mixtures. Verify mixed codes against integer posterior products within one unit on paired and final Drift paths. Check the native wake after byte 81 of seed 16. Use the comparison lock, resumable signature-bound checkpoints, aggregate prices and digests. Publish all outcomes including failures. Keep raw streams and native states private.
