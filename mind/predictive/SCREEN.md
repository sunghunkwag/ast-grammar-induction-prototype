# Does a compact model of voice changes help predict the next bit?

Start from 82354e9. The [reader](../coupled/README.md) with a fixed delay beat live activity but produced no sustained improvement. The [timing intervention](../lagcheck/README.md) changed its input at evaluation only. Test whether a dynamical relation estimated from **other homes** can capture predictive structure beyond local calibration and the trained delay. The experiment is an external opportunity calculation on frozen trajectories. No fitted coefficients enter a native learner.

## Fixed sample and checks

Recover each of the 16 published generation-four coupled donors. Use only the nine original home streams after checking their digests. Run independent, empty pooled recipients on a 200-byte support fragment at offset 2,624 and a separate 200-byte query at 2,824. The 144 queries form the sole decision sample. Repeat on another query of 1,600 consecutive bits beginning three bits after byte offset 3,024 as a diagnostic of starting phase. The latter uses different data. On the main query also examine 63, 64 and 65 tick delays with separately fitted readouts, so sensitivity to byte-aligned timing can be compared on identical data. Do not use the phase or adjacent-lag probes for selection. These are familiar kinds. No development newcomer or exam kind.

An observer records all normalized voices before disclosing the current bit. Check every original forecast packet and the final native state against the ordinary worker. Quantized native pool, self-only AdaGrad and delayed AdaGrad use their existing causal forecasts. All external fits use the pool's natural log odds as a fixed offset.

## Dynamics and comparison

At tick t average the eight normalized four-dimensional private voices within each bank. Concatenate the two means. Let d[t] be the first difference of this vector with the initial predecessor zero. For a given seed and held-out home, use the other eight supports only. Ridge regress d[t+1] on d[t] with identity penalty, no intercept and no cross-boundary pairs. Truncate the estimated 8 by 8 map A to its first two singular modes, capping singular values at 0.95. Use column-vector convention. Compute the compact state

    z[t] = d[t] + sum(A^j d[t-j], j = 1 to 64)

with zero prehistory. This is a truncated recurrence with a learned update over the entire history window. Also measure its one-step prediction of d[t+1] from d[t] against zero change. Report effective ranks. Two 8 by 2 factors and nine readout numbers require 41 float32 parameters or 1,312 bits. The rank-two matrix has at most 28 degrees of freedom before the readout.

Use an intercept and eight coordinates per model. Compare current d alone, a state-free spatial map d + A d, fixed d[t] + A d[t−64], and disrupted order replacing each d[t−j] by d[t−permutation(j)] in the recurrence. Use NumPy PCG64 seeded by the paired seed to permute 1 through 64 once, preserving the current tick and exposing only past times. Include simple intercept calibration. Match the spatial and delayed models to the same factors and readout width. All dynamical designs use exactly the same observation stream, with no feedback to its native learning.

## One decision

For each query and design, in the independent judge alone minimize continuous Bernoulli log loss in bits over a single coefficient vector in [−4,4]. Reuse the [bounded solver](../interaction/fit.py) and its supporting-plane lower bound. Use as reference the cheapest whole-query loss among pool, native self and delay, fitted intercept, direct difference, spatial and fixed 64. Give the candidate a free fallback to this reference. Sum the nonnegative whole-query savings. Divide by the summed original pool loss plus the common 5,504 program bits and 51,200 steps at 1/65,536 bit per step per visit. This favorable common tariff leaves all additional coefficients free. Report their standalone costs separately. Bound each saving using opposite sides of the fitted reference and candidate intervals. Refine if bounds straddle 2%. At or above 2% register and test a native causal learner on the matched 16-seed transfer protocol. Below 2% omit this family. The decision bounds apply only to this specified rank-two map and fixed readout class.

## Forward and restart checks

Before computing query fits, fit each model on its own earlier support with a penalty of half the squared coefficient norm in bits. Evaluate the frozen vectors on the main and phase-shifted queries without penalty. Report signed results against direct, spatial, native delay and disrupted order, paired 95% seed intervals and outcomes by home. Keep both hindsight and forward costs. Report total physical steps, solver evaluations, CPU and elapsed time. Reconstruct seed 16 from its original donor trajectory and verify its saved state. Independently reproduce the first home support from a mid-fragment restart and verify all subsequent forecasts and final state. No search output can cross into the donors.
