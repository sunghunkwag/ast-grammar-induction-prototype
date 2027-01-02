# Can uncertainty learned elsewhere help a new recipient adapt?

**The filter improved prediction, but transferring its settings failed.** On the same fresh fragments of nine familiar domains, Drift saved 0.26478 bits per byte against the [previous recurrent optimizer](../metastep/README.md) on average, with every domain improving. Training Drift on the recipient's own history saved a further 0.06445 bits per byte. A local mixture of 27 settings also beat transfer on average.

The [preregistered opportunity](SCREEN.md) was **0%** across 144 paired visits. The gate requires 2%. No new native learner, equal-compute development trial or sealed exam qualified. The 16 seeds use eight historical panels twice. These are exploratory home results.

![Mean early and late loss as the history grows, and final-window effects against individual alternatives](results/dynamics.png)

## What the system learned

Each recipient estimates the probability of the next bit from earlier bits. It keeps a private estimate of six regression coefficients and a covariance matrix describing how uncertain those estimates are. When a bit arrives, the filter updates its estimate and can increase uncertainty along the direction of the observed input. The next relevant observation can then carry more weight.

The judge trained three quantities on each historical segment, covering the initial uncertainty, the usual amount to add and the response to surprise. Only these six bytes of settings traveled. The recipient started with an empty history and received no domain labels. The [two engines](REPRODUCE.md) used different update orders and Gaussian arithmetic to check the forecasts.

Historical fitting reduced average loss from 5.36256 to 5.26746 bits per byte compared with the central fixed settings. It helped in 61 of 72 training segments. The same improvement did not carry over to later observations.

## What happened on fresh data?

Each row uses 200 new bytes per destination, with measurements after 25, 100 and 200 bytes. Lower loss is better. The final column gives the control's loss minus Drift's over the full query. The descriptive 95% intervals use nine paired destination means.

| Method | 25 bytes | 100 bytes | 200 bytes | Savings by Drift in bits per byte |
|---|---:|---:|---:|---:|
| Transferred Drift | 5.68284 | 5.41317 | 5.37761 | — |
| Equal historical work on the recipient | 5.59059 | 5.34397 | 5.31316 | −0.06445 [−0.12567, −0.00324] |
| Refit from the observed prefix every 256 bits | 5.64679 | 5.38272 | 5.35463 | −0.02298 [−0.05966, +0.01370] |
| Update settings online from scratch | 5.64578 | 5.41157 | 5.36531 | −0.01230 [−0.06900, +0.04441] |
| Mix all 27 settings locally | 5.52866 | 5.30031 | 5.30859 | −0.06901 [−0.14297, +0.00494] |
| Fixed central settings | 5.64679 | 5.41940 | 5.38253 | +0.00492 [−0.04882, +0.05865] |

The [full results](results/RESULTS.md) include the ten interventions, duplicate forecast counts, all seeds, weather omission and costs. Drift saved 0.31353 bits per byte over discarding accumulated covariance and scaling only from error. That shows why private uncertainty can be useful. It provides little support for transferring the three settings.

The strongest limitation is the size of the gap to the **complete baseline**. Drift cost 136.73 more bits per visit on average. Switching all three parameters to local values recovered just 12.89 bits. The gate required a saving of 133.76 bits per visit over the baseline. The preceding support never selected Drift. Even [answer-aware choice on each bit](results/ENVELOPE.md) among 135 foreign histories added zero savings with free fallback.

## Two experiments to explain the failure

### What did a single surprising observation change?

The [registered intervention](results/IMPULSE.md) changed a single uncertainty update while holding the past fixed. The support fragment selected the width. Each branch was discarded after the next two visits to that position. Of 113,632 overlapping triggers, 5,015 had received at most 25% probability.

After those surprising observations, putting extra uncertainty along the observed direction saved **0.000209 bits per event** against skipping the addition, with a 95% home interval of [0.000113, 0.000305]. The sign was positive in all nine destinations. Against spreading the same amount equally in every direction, the saving was 0.000097 [0.000022, 0.000172]. On the remaining triggers the corresponding averages were −0.000024 and −0.000044. The registered directional comparison passed. The separate test of learning the amount failed. These are tiny, dependent effects at selected widths. They cannot be added up to claim an improvement in deployed performance.

### Which local settings accounted for the advantage?

After inspecting the main result we [specified a diagnostic](ATTRIBUTION.md) using previously scored queries. We replaced each of the three foreign values with its local counterpart in all six orders. The [average marginal contributions](results/ATTRIBUTION.md) sum to the full local advantage.

| Local substitution | Bits saved per byte | Descriptive 95% interval across homes |
|---|---:|---:|
| Initial uncertainty | +0.050064 | [−0.007174, +0.107302] |
| Base amount of process noise | +0.016023 | [−0.016245, +0.048292] |
| Response to surprise | −0.001635 | [−0.005795, +0.002524] |

The initial scale accounted for **77.7% of the mean gap** between local and transferred fits. Its contribution remained the largest after omitting each destination, although the interval includes zero. An additional [archive calculation](REPRODUCE.md#archive-layout) allowed the best of all 64 panel and substitution combinations per destination in hindsight. The cheapest combination still cost at least 15.77 bits more than the best baseline in every visit. The result concerns these fitted values. It supplies no bound on a different representation.

## Did the ability to learn improve across rounds?

Every round added two 128-byte segments from each of eight donors. The original 25-byte loss rose from 5.66221 to 5.67769. Full-query loss improved from 5.37952 to 5.37657. An endpoint comparison alone hides the slower start.

| Savings in raw bits per byte | Round 1 → 2 | Round 2 → 3 | Round 3 → 4 |
|---|---:|---:|---:|
| Mean of 25, 100 and 200-byte rates, chronological | −0.001769 | −0.001277 | −0.000448 |
| Same measure averaged over orders | +0.000838 | +0.000274 | +0.000176 |
| Full query, chronological | +0.001205 | +0.001244 | +0.000501 |
| Final 100 bytes, chronological | +0.001315 | +0.001955 | +0.000584 |

Only [21 of 2,520 orders](results/ORDER.md) sustained three positive nonshrinking gains on the mean prefix measure. Both the paired and the final fit failed the joint test against six late controls. The orders share data and cannot serve as independent replications.

[Two of three retention checks](results/RETENTION.md) passed. Against the latest pair alone, accumulation saved 0.00178 bits per byte on early donor segments. The 0.00122 saving on early segments of the excluded domain reversed under an omission. On late excluded segments, accumulation saved 0.00338 against freezing the first pair, with a descriptive interval spanning zero. The full retention requirement failed.

## Decision

Retire this family. The contrast between the local and transferred settings motivates learning to construct a predictor from a recipient's own early observations. The larger deficit against existing paths also calls for a different representation. The [next question](../CONTINUE_RESEARCH.md#next-mechanism-to-investigate) keeps the original gate, untouched reservations and independent verification.

[Reproduction and costs](REPRODUCE.md) · [Primary decision](results/summary.json) · [External calculation](../judge/drift.py) · [Independent replay](replay.py)
