# Conditional effects between learned representations

The [pooled baseline](../fusion/FINDINGS.md) produced a good starting representation and then plateaued. Does a neuron's private activation tell us when another neuron should matter? Test a directed multiplicative interaction on frozen base trajectories before building any new learner. Start at f7717f1. Use only the nine home streams and all 16 matched seeds. Keep both independent panels and all newcomers out of this screen.

## Frozen evidence

For every seed and home restore the full generation 4 checkpoint. Use two independent, empty recipients with the pooled prior. Score two disjoint 200-byte fragments in original order, offsets 1,224 and 1,424. These come after both the training prefix and the previous protection diagnostic. They are familiar kinds and may have been used in calibration. No previous private state follows a recipient. Require every packet to match a separate run of the original full learner. Score predictions and record resident states before disclosing each bit. The first fragment is support. The second is the query. No learner sees the observations of another recipient.

## One opportunity decision

At each bit use the frozen pool log odds as an offset. For each of the 16 residents let e be twice its learned vote minus one and h be the squared norm of its normalized private voice. Neither uses the current answer.

* The additive readout has an intercept and features e, h and e times h for each resident. It can calibrate any neuron using its own activity.
* The conditional readout adds all 240 directed products e_i times h_j with i different from j. This lets the activity of a second neuron modulate the contribution of the first. The capacities are 49 and 289 coefficients. Both include the unchanged pool predictor at zero.

In the external judge only, fit one fixed vector per query over the whole 1,600-bit trajectory with hindsight. Minimize continuous Bernoulli log loss in bits, each coefficient bounded to [−4,4]. Use bounded convex optimization and a supporting hyperplane bound on the unknown optimum. Never select per bit. Count against the interaction **only** its incremental savings over the fitted additive model, divided by the sum of original pool raw losses plus the original charge of 5,504 program bits and 51,200 neuron steps at 1/65,536 per step per query. Pool the 144 visits. The charge is common and grants the extra parameters for free in the ideal screen. Report the extra 7,680 bits for 240 float32 terms separately. Continuous query corrections are judged before probability quantization. Do not mistake hindsight fit or capacity for a causal effect.

At 2% or above, implement the causal interaction and run the full equal-budget 16-seed test. Below 2% omit this particular readout. Bound the decision from both sides using the fit gaps. If the bounds straddle 2%, refine the optimization before deciding. Report total improvement over pool, the incremental decision, raw changes, seed intervals and per-home outcomes. No fitted test coefficient or diagnostic choice may reach a deployed learner.

## Non-authorizing checks

Fit each model separately on the earlier support and freeze it before applying to the query. Report the same forward comparison both without a penalty and with a fixed squared-weight penalty of 0.5 bits times the sum of squared weights. In a size-matched control replace every off-diagonal partner with its own private activation from 64 ticks earlier in the same recipient, zero before a full history. Its weights and inputs never transfer to a learner. This controls for fitting extra terms but can retain actual temporal effects. Record solver calls, physical neuron steps, scoring, CPU and elapsed time. If this mechanism fails, change the interaction mechanism instead of changing the cutoff or the seeds.
