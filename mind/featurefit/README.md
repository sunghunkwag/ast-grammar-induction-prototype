# Learning features through private adaptation

**The transferred map improved average prediction loss in all nine domains, yet the deployed mixture improved in only three.** Those counts compare with an untrained map on later data. Against the full baseline, even a judge allowed to choose the cheaper complete prediction path after seeing each query found **zero additional savings in 144 visits**. The [registered 2% gate](SCREEN.md) failed. This ends the test of the averaged feature map. The native learner, development newcomers and sealed exams remain unchanged.

![Difference between average width loss and deployed loss in all nine domains](results/reversal.png)

## What the learner did

A recipient considers 16 possible word widths from 2 through 17 bits. For each width it predicts the next bit from disclosed parts of this word and four earlier words. A small nonlinear map turns those inputs into features. A private readout at each position learns from its own errors. At each step a Bayesian mixture gives more weight to widths that predicted previous bits well.

The [external judge](../judge/featurefit.py) trained the map through the readout updates. It fitted eight segments of 128 bytes per home, using eight Adam steps per segment. Each transfer averaged eight quantized maps, one per other home. The resulting 288 bytes carried no recipient readouts. The local comparison used the same amount of training from one home. Each later fragment started with empty readouts. No query outcome could affect its own prediction.

The prior [regression study](../ridge/README.md) had found that both previous words and the current prefix mattered. This experiment changed the features used for each private update. It preserved all 242 earlier paths and added raw inputs, the untrained map, local training and repeated local fitting before comparing the transferred map. A separate control blocked differentiation through the readout updates while preserving their forward behavior.

## What transferred

[Historical loss](results/LEARNING.md) fell on all 72 segments from a mean of 0.589525 to 0.557785 nats per scored bit. Differentiating through updates helped on every training segment compared with blocking that derivative. On later data the derivative still saved 0.01206 bits per byte on the full query. Its late advantage was uncertain across the eight historical panels.

The table shows savings by the transferred map in raw bits per byte. Negative values mean the control predicted better. All controls here use the same disclosed data at prediction time. The scratch replay control spends extra compute rebuilding its readouts.

| Control | Bytes 1–25 | 26–100 | 101–200 | Full 200 | Full 95% by home |
| --- | ---: | ---: | ---: | ---: | ---: |
| Untrained map | −0.14587 | −0.07278 | −0.00031 | −0.04568 | [−0.12943, +0.03808] |
| Same-volume local training | −0.20636 | −0.11674 | −0.05905 | −0.09910 | [−0.27956, +0.08137] |
| Scratch replay | −0.14587 | −0.13414 | −0.08546 | −0.11127 | [−0.29378, +0.07125] |
| Blocked derivative | −0.00391 | +0.02311 | +0.00776 | +0.01206 | [+0.00241, +0.02171] |

The [full study](results/RESULTS.md) gives the online control, all removals, each seed and omissions. Removing the disclosed prefix cost 0.28576 bits per byte in the final 100. Removing prior words cost 0.18928. Moving the historical alignment by one position instead saved 0.03167. The 16 native seeds used eight historical panels twice. The nine destinations each supplied a single later query and shared donors. Intervals are descriptive. In particular, the home interval for the difference from the untrained map includes zero.

## Where the gain disappeared

The training objective rewards the mean log loss over widths. The deployed system places most weight on a much smaller set. We examined that distinction [after the primary result](OBJECTIVE.md) using only the spent queries.

* On the [same 200 bytes](results/OBJECTIVE.md), training saved 0.12480 bits per byte on the average across widths and lost 0.04568 on the deployed mixture relative to the untrained map. Both signs held under all single-home omissions and on bytes 33–128 matching historical scoring times.
* The [best fixed width](results/DECOMPOSITION.md) stayed the same in 68 of 72 comparisons. Using the untrained map's best width throughout, training lost 0.04906. Rechoosing the best width recovered 0.00336. The difference in mixing costs contributed only +0.00002. Even perfect fixed-width selection for the trained map lost 0.02570 to the untrained mixture. Choosing each width causally on the first 25 bytes gave inconclusive later results.
* [Keeping eight maps separate](results/CONSENSUS.md) and combining their predictions by past accuracy saved 0.15676 over averaging foreign weights. A local ensemble still won by 0.04478 and the blocked-derivative ensemble by 0.01450. The ensemble used eight times the private readout work and added zero charged savings. It failed the [specialization test](CONSENSUS.md).
* Across [135 transferred maps](results/ENVELOPE.md), choosing a different map with hindsight in each of three windows still added zero. Even selecting the most favorable forecast after seeing every bit yielded just 0.21852% charged savings. Normalizing the two outcome maxima reduced this to zero. This bound covers only those fixed histories.

The strongest evidence points to a mismatch between what training improves and the forecasts that matter to the recipient. Local history helped even on the training proxy. The analysis cannot establish that changing the objective alone would solve transfer.

## Did more experience help?

![History rounds and paired savings in each disjoint window](results/curve.png)

Chronological prefix loss rose from 5.74909 to 5.76952 bits per byte. The three successive savings were −0.01815, +0.00030 and −0.00258. Only [15 of 2,520 orders](results/ORDER.md) produced three positive, nonshrinking gains. Dropping one destination gave 8–20 such orders. Removing weather gave 15. These schedules share data.

All three [retention checks](results/RETENTION.md) failed. At the final round accumulation lost 0.00341 bits per byte against the latest pair on donors' first segments and 0.00184 on an excluded home's first segments. It lost 0.02282 on the excluded last pair versus freezing the first fit. The latter home interval was [−0.03627, −0.00938]. Retention on these historical probes cannot establish generalization to new kinds.

## Decision and reproduction

The full baseline cost 129,917.38 raw bits. Support never selected the transferred map. The optimistic decision denominator was 959,383.37 charged bits. The five production receipts total 1,221.456 CPU seconds. [Accounting, checks, artifacts and rerun instructions](REPRODUCE.md) describe the extra verification and waived costs. This home experiment did not qualify for an equal-compute development trial. It provides no evidence of a general breakthrough.

The [next question](../CONTINUE_RESEARCH.md#next-mechanism-to-investigate) is whether an error-driven recurrent update can improve the strongest private forecasts by learning directly from the loss of the deployed mixture.
