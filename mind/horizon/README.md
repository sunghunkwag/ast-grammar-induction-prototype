# Can predicting several changes ahead improve a private memory?

**The transferred projection captured more of the measured historical signal, but a simple local memory made better predictions.** Horizon improved **0 of 144** previously scored home visits, even when allowed to fall back to the best of 332 alternatives after seeing all the answers. Both [registered opportunity tests](SCREEN.md) returned **0%** against a 2% requirement. We omitted this family. The two remaining fresh pairs, development newcomers and sealed exams remain available.

## The experiment

The [previous study](../align/results/FEEDBACK.md) showed how an immediate prediction could leave memory in a worse state. We asked whether a recipient could benefit from grouping histories according to **several** future changes. The [external training calculation](../judge/horizon.py) learned a four-dimensional subspace from the association between the previous 16 changes and the next eight. Each example entered training only after all eight outcomes arrived. Fits excluded the destination. Only the projection traveled between homes.

A recipient used the signs of four reconstructed coordinates to address its own counts. For each of 16 possible widths it forecast the change from a prior bit and converted that forecast back to a probability for the next raw bit. Prior prediction quality determined the weight for each width. Support and query started with separate empty memories. The C sandbox controls ran under the original schedule. The external judge waived extra fitting and search costs to measure opportunity.

## Where the benefit disappeared

The [registered diagnostic](DIAGNOSTIC.md) measured projection quality before looking up counts and then tested private forecasts with a common eight-outcome disclosure delay. The table compares Horizon with a projection fitted only to the first target. Positive differences favor Horizon.

| Quantity | Horizon | One-step training | Difference in Horizon’s favor | Home 95% interval |
|---|---:|---:|---:|---:|
| Fraction of historical predictive covariance captured | 0.39110 | 0.31775 | +0.07335 | [−0.01200, +0.15871] |
| First change, bits per target | 0.98132 | 0.97421 | −0.00712 | [−0.01668, +0.00245] |
| Changes 2–8, bits per target | 0.98519 | 0.98702 | +0.00183 | [−0.00107, +0.00472] |

The [delayed-structure check](results/DIAGNOSTIC.md) passed its directional rule against one-step training and permuted pairings, including every single-home omission. The intervals across homes still include zero. A simpler predictor using only position cost **0.96189** bits on later changes, beating Horizon by 0.02330. Position alone did worse on the primary raw-bit task, which updates immediately and mixes widths by likelihood. The auxiliary scores cannot substitute for the primary result.

On the primary query, the four most recent changes gave a better address than the learned projection. Crossing the two ways of reading and writing let us split the additional **0.18710 bits per byte**. The learned read address added 0.21830 on average across both write settings. The learned write address saved 0.03121 across both read settings. Read and write effects interacted strongly. A mismatched pair can associate the same address with different histories, so these marginal effects depend on the chosen reference.

## Adaptation and retention

[All comparisons](results/RESULTS.md) use the same nine familiar queries and paired native seeds 1–16. Each of eight historical panels appears twice. Donors overlap across folds and the queries were used in earlier studies. The intervals are descriptive Student intervals across nine paired home means.

| Predictor | Raw bits per byte over 200 bytes | Horizon savings | Home 95% interval |
|---|---:|---:|---:|
| Horizon | 5.50128 | — | — |
| One-step training | 5.52668 | +0.02540 | [−0.04960, +0.10040] |
| Permuted temporal pairing | 5.57947 | +0.07819 | [−0.02686, +0.18325] |
| Fixed random projection | 5.59484 | +0.09356 | [+0.01355, +0.17357] |
| Equal historical volume from the destination | 5.43944 | −0.06184 | [−0.17001, +0.04632] |
| Replay from scratch every 128 bits | 5.49437 | −0.00691 | [−0.06579, +0.05197] |
| Four most recent changes | 5.31418 | −0.18710 | [−0.35697, −0.01722] |
| Mixture of five private controls | 5.16567 | −0.33561 | [−0.60455, −0.06666] |

Replay won the first 25 bytes in every home. Horizon gained 0.10262 bits per byte in bytes 26–100 and lost 0.03811 in the final 100. The private mixture beat Horizon over 200 bytes in all nine homes. Adding Horizon to the support menu never changed the chosen forecast.

![Historical loss over four rounds and early and late savings versus eight controls](results/transfer.png)

The original order worsened mean prefix loss twice and then improved it. Only [19 of 2,520 orders](results/ORDER.md) sustained three positive, nonshrinking gains. All [three retention checks](results/RETENTION.md) failed. On early donor segments, pooling four rounds cost 0.02730 bits per byte more than using only the latest pair. The corresponding excluded-home difference was 0.04982 with a home interval spanning zero. These are reset-segment probes of the learned rule. The experiment did not measure forgetting in a new native learner.

## Could a better switch recover the gap?

Even [perfect whole-query selection](results/CAPACITY.md) among 135 distinct foreign forecasts in every home added zero against 325 earlier choices. Choosing separately on every bit with the answer visible appeared to save 4.58440%. Normalizing the two outcome maxima to one probability erased that gain.

A [post hoc timing test](DWELL.md) let the judge choose both the expert and the switch times, keeping all private histories intact. Two independent calculations found the same [boundary](results/DWELL.md).

| Minimum distance between switches | Best possible charged savings with answers |
|---|---:|
| 5 bits | 2.07824% |
| 6 bits | 1.80409% |
| 8 bits | 1.42118% |
| 16 bits | 0.61709% |

A selector restricted to these forecasts with at least six ticks between changes cannot reach 2% on this sample. At five ticks the result dropped below 2% when speech or EEG was omitted. Timing decisions made with answers give no evidence of usable transfer. A new probability model or a different memory update lies outside this bound.

[Reproduce the study, restart checks and cost accounting](REPRODUCE.md) · [Research ledger](../CONTINUE_RESEARCH.md)
