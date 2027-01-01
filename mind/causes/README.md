# Can another domain teach a learner when to add a second cause?

**The rule did not clear the 2% gate.** The best retrospective expansion improved 0 of 144 visits. Earlier support also selected the transferred rule zero times. The experiments identified two separate limitations. How the training loss weights candidate widths matters. Even perfect timing among the existing forecasts leaves little room once we require a valid probability distribution.

## What crossed domains

The [previous experiment](../span/README.md) placed changes in a single order. Here two latent switches can act independently or together. For each candidate group width, a private model estimates which positions each switch tends to change. A transferred twelve-bit rule can introduce a second switch after 8, 16, 32 or 64 complete groups. The recipient infers the new pattern from its own unexplained correlations. Every bit is scored before disclosure. The switches, positions and observations stay local.

We used nine familiar streams, the same 16 paired G4 seeds, and eight distinct historical donor panels. The destination was absent from each foreign fit. Local fits used as many historical bytes as foreign fits. Support and query started with fresh local state. These are exploratory measurements by an independent Python judge with sandboxed C controls. Search and fitting were measured separately. No new native learner qualified.

## What failed

The foreign rule introduced a second cause in 950 of 4,608 query width decisions. A private residual threshold did so in 3,824. Growth reproduced a prediction already in the baseline menu on 106 of 144 queries. Against the private threshold it **cost** 0.00505, 0.06383 and 0.06125 additional bits per byte in the first 25, next 75 and last 100 bytes respectively. Its modest advantage against never adding a cause was uncertain across panels.

When we increased donor history from two to four to six to eight earlier fragments per donor, births fell from 103 of 288 widths to zero and stayed there. The equally weighted mean across prefixes worsened by 0.000674 bits per byte and then stayed fixed through the last two transitions. No sustained gains occurred. Each round reuses the same nine queries. This does not measure forgetting after native retraining.

### Is the training objective responsible?

All three methods below have the same 4,096 available rules. Stage fits stop decisions backwards. Joint searches them exhaustively under the same average of individual width losses. Mixture searches the actual loss after online width averaging. Positive savings favor the first named method.

| Comparison | Query savings in bits per byte | Descriptive 95% interval across eight panels |
| --- | ---: | ---: |
| Joint over Stage | ≈0.00000 | [≈0, ≈0] |
| Mixture over Stage | +0.02456 | [−0.01151, +0.06064] |
| Mixture over matched local search | −0.00232 | [−0.02546, +0.02082] |
| Mixture over private threshold | −0.03063 | [−0.05377, −0.00749] |

Matching the training objective to the actual prediction reduced historical loss by 0.01980 bits per byte relative to Stage. Its mean saving against Stage on the last 100 query bytes was 0.03368. All nine single-home omissions preserved the sign of the whole-query mean. The criterion also required beating a local search, which it missed. The paired intervals reflect variation across shared panels on fixed recipients. They cannot measure uncertainty across genuinely new kinds.

![Panel estimates of changes in cost from timing and fitting](results/transfer.png)

### Why did the apparent 3.71% gain disappear?

We allowed a selector to see the answers and choose among all 608 paths, resetting Bayesian weights at fixed boundaries. It could not improve on the previous whole-query menu at any tested block length of 25 bytes or more. Even with an allowance for rounding, five-byte blocks offered at most 0.46750%. Selecting afresh on every byte saved **3.70519% in hindsight**.

The catch is that the path giving the highest probability to one byte need not be the winner for another. Those 256 maximum probabilities can sum to much more than one. The [normalization calculation](results/NORMALIZATION.md) used a subset of 26 members whose probabilities were already fixed at the start of each byte. Even that partial sum implies an upper limit of **0.24866%** on charged savings for the ideal normalized maximum over all 608. Only the seismogram left any possible saving. The bound applies to that distribution. An effective model could instead learn which histories predict a particular change, accepting worse performance on other possible outcomes.

## Evidence

| Question | Registered before the corresponding calculation | Results |
| --- | --- | --- |
| Is there room for learned growth? | [Primary plan](SCREEN.md) | [All controls, gates, restart and cost](results/RESULTS.md) |
| Does exhaustive fitting help? | [Historical objectives](GENERALIZATION.md) | [Matched fitting and all omissions](results/GENERALIZATION.md) |
| How fast must a selector adapt? | [Fixed block sizes](TIMESCALE.md) | [Selection and rounding bounds](results/TIMESCALE.md) |
| Can the byte maximum serve as a code? | [Normalization](NORMALIZATION.md) | [Integer certificate and scope](results/NORMALIZATION.md) |

The objective comparison was registered during the primary run. The final two questions arose from inspecting prior outcomes. None of the secondary tests can change the primary gate. The four measurements used 758.01 CPU seconds in total. The original wall and exam protocol remain intact. There was no new development training, independent confirmation or sealed examination.

[Reproduce and audit](REPRODUCE.md) · [Research ledger](../CONTINUE_RESEARCH.md)
