# Can a neuron learn when another neuron's vote is useful?

The [predeclared diagnostic](../interaction/SCREEN.md) passed the 2% threshold on the nine home streams. Its [supporting bound](../interaction/results/summary.json) put the fitted incremental opportunity between 3.26544% and 3.97784%. Both forward checks failed against learned additive calibration and the delayed control was competitive. A large function class can readily fit noise. Test whether online credit improves transfer beyond those controls. Use none of the fitted coefficients, targets, scores or private histories of the diagnostic.

## Three causal variants

Attach one trainable interaction layer to the original two-bank neuron network. Each listener i adds to its logit its own vote e_i times the weighted activity of the other residents j. It can learn inhibitory and excitatory effects. Sum those contributions plus the 49 calibration features with the frozen packet's first log odds. Use the [same 289 columns](../interaction/SCREEN.md), initial weights zero, binary32 and box [−4,4]. The base network receives only its own original feedback. This isolates readout interactions. It does not change the speakers themselves. The 64-step delay ring stays private to each world. Predict before revealing any bit, compute updates on the unquantized logistic likelihood and quantize the forecasts once for judging.

Train three policies concurrently, in this registered order. Let r be the revealed bit minus probability, f the feature vector and D = 1 + f·f.

1. **ada** adds 0.02 r f per coordinate divided by the square root of one plus its cumulative squared gradients, including the current gradient.
2. **norm** adds 0.5 r f / D. This bounds the immediate correction to the current log odds.
3. **shrink** adds r f / D and retains 0.99 of each previous cross coefficient, 0.999 of each own coefficient. This allows rapid forgetting of unsupported cross effects. Decay and addition use pre-update weights.

Apply clipping after each update. Compare against own-only (240 zeroed columns), 64-tick delay of partner activity only, reset of all 289 coefficients at recipient birth, and frozen inherited coefficients. All variants and controls execute on every paired tick, with shadow updates computed and discarded for frozen heads on targets and all heads on replay-only ticks where supervision can differ across banks. Never export optimizer or ring state. Only parameters of the learned policy transfer. No target updates may enter donors.

## Matched development test

Use the [fusion protocol](../fusion/PLAN.md), chronological donor trajectories and exact original packet digests. Four generations of nine homes each, 256 new bytes each visit, seeds 1–16. Evaluate isolated recipients on six fixed, previously exposed development kinds at 25, 100 and 200 bytes. Train on the original joint donor stream. Fork the pooled prior to test all new heads. Also fork the earlier joint predictor including A-only transfer and B-only cold. Reallocate the full historical step budget to a lone learner under the two previous replay controls, and repeat with local address generation and all new readouts. Preserve all original baseline packets. Probe familiar 200-byte prefixes from independent copies for retention. These repeated prefixes may be memorized.

At each 200-byte endpoint match 256 × (2,304 × generation + 200) neuron steps plus the same 15 readout passes and updates per paired tick. Original charges apply with 5,504 base plus 9,248 added policy bits for all heads including padded controls and 1/65,536 bit per neuron step. Report standalone costs, overhead of controls, CPU, physical steps, and replay allocation separately. The three prefixes have the same observations. Replay spends history gradually. Across generations the historical budget grows.

Use the [original decision rule](../lens/PLAN.md). Per seed average raw cumulative bits per byte equally across the three prefixes and six kinds. Require three strictly positive, nonshrinking successive reductions in the same 12 or more of 16 seeds and positive nonshrinking mean reductions, each with positive lower bound. At generation four require positive lower bounds for savings at 200 bytes against own-only, delayed, reset, pooled, joint, transfer, cold, solo, solo blend, solo local and the corresponding solo method with local addresses. Frozen is diagnostic. Report paired 95% Student intervals and require two-sided 98⅓% bounds across the three variants. Select the first qualifying variant in order. Retire this family if all three fail. Repeated development cannot authorize a leap claim. Independent confirmation and two separately sealed twelve-kind panels remain necessary.

Before scoring verify native invariants, sandbox, no-op rejection, suffix causality, replay, restoration and separation. Save every complete generation. Publish and verify a remote checkpoint after completion. Preserve all failures.
