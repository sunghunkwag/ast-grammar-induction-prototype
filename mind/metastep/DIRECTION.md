# Does a historical update point downhill on later observations?

Supplement to the [registered home study](SCREEN.md), specified while the primary job was running, before examining outcomes. The question is whether transfer fails already in the direction of the first infinitesimal change, or whether the complete update loses a useful initial direction. No new policy, step-size selection, fitting or qualification. Do not use retrospective derivatives in any learner.

Use only the same nine queries and frozen, quantized policies. Let F(θ) be the ideal unrounded, complete mixture loss in bits per byte on one query with the registered private update. For a transferred vector θ report the following three quantities.

* Initial predicted savings are −∇F(0)·θ, the derivative of savings at zero along the ray from Fixed to this fit. This is a tangent, with no guarantee it approximates a finite step.
* Realized ideal savings are F(0) − F(θ). The difference from the tangent includes every nonlinear interaction in state evolution and the posterior.
* Wire savings are the published Fixed minus fitted price on the same query. Their difference from ideal savings includes clipping and rounding.

Apply the same calculation to Step, Mean, the independently fitted Memoryless mixture, Local and the four chronological rounds of Step. For Memoryless keep memory disabled throughout. For every recurrent policy separate the tangent contribution of coordinates 0, 1 and 3 (instantaneous), 2 (earlier surprise), 4, 5 and 6 (gradient memory) and 7 (retention). Verify that the last has zero first-order effect at initialization. These are derivatives at the initial policy only. Do not infer finite-step causal contributions.

Report means, signs per fit, paired destination intervals and all omissions. Use each distinct panel index once. Count a conversion loss only if the mean initial savings are positive and the realized ideal savings negative, both overall and in every single-home omission. Report the reverse pattern and ambiguous cases. Separately report the sign of the paired Step minus Mean advantage at both stages and its omission sensitivity. The trial is exploratory even when signs are stable.

Require agreement within 1e−9 on initial gradients and ideal costs using reverse differentiation and independent forward sensitivities. Check the initial gradient along each Step vector with a centered difference at ±1e−5 within 1e−6 in bits per byte. Keep only totals, gradients of aggregate losses, coefficients already published, hashes and costs. All access to disclosed answers for this attribution is retrospective and separate from training and scoring.
