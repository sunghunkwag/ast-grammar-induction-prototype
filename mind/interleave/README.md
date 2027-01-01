# When should interleaved sequences share what they learn?

**Omit this switching rule.** Its [registered opportunity](SCREEN.md) was **0.025805%** of the original charge, with a descriptive 95% interval of 0.02431% to 0.02729% across eight donor panels. Even choosing the best eligible whole forecast after seeing the query saved only 248.10 bits across 144 visits. A 2% gain would have required about 19,229 bits.

## Where the improvement came from

The [previous spacing experiment](../roles/results/ALIGNMENT.md) suggested that order within a recurring channel matters. We used every spacing from 2 through 33. At a given spacing each recurring position has its own history. One predictor pools counts for identical recent histories across positions. Another counts separately within each position. A Bayesian filter learns whether to share counts. The recipient can learn the spacing, context depth and switching behavior from previously disclosed bits. Other homes supply only initial weights over 25 switching rules.

The table isolates successive changes in the standalone forecasts. Each entry is cumulative raw loss in bits per byte on the nine familiar queries. Lower is better.

| Information available | 25 bytes | 100 bytes | 200 bytes |
| --- | ---: | ---: | ---: |
| Counts for each recurring position | 6.09304 | 6.01924 | 6.00334 |
| Separate counts using ordered histories | 6.01617 | 5.56701 | 5.35552 |
| Add switching from equal initial weights | 6.00067 | 5.48903 | 5.31198 |
| Initialize the same switch from other homes | 5.97222 | 5.48173 | 5.30550 |
| Initialize from the same volume of local history | 5.96284 | 5.47063 | 5.30155 |

![Cumulative savings and the isolated effect of foreign experience](results/steps.png)

Relative to position counts, the foreign model saved 2.09039% of the original charge. Ordered private histories alone accounted for 1.94057 percentage points. Private switching added another 0.13042 points. The final change of prior saved only **0.01940 percentage points**. This sequence of comparisons depends on the chosen order. It explains why beating a simple reference can overstate the contribution of experience from other domains.

* In the first 25 bytes the foreign prior saved 0.02846 bits per byte over the private switch. In the next 75 it saved 0.00025 with a panel interval spanning zero. In the last 100 it saved 0.00566.
* Removing spacings 8, 16, 24 and 32 raised loss by 0.78128 bits per byte for separate counts and 0.29991 for pooled counts. Scrambling channel assignments increased standalone foreign loss to 6.84813. The regular layout matters. Other spacings can retain observations at some of the removed distances. This evidence cannot distinguish encoding from underlying dynamics.
* With a choice locked by the preceding 200 bytes, adding the foreign predictor changed 60 of 144 paths. It saved 0.003875% over the original menu including the private switch. The panel interval was −0.00254% to +0.01028%. The interval also crossed zero against a shuffled prior.
* As historical exposure increased, the three adjacent changes in mean prefix loss were savings of 0.001298, −0.000260 and 0.000214 bits per byte. Round two performed best. These repeated queries show no sustained growth.

## Why the answer-dependent score is misleading

Letting a selector see each actual bit before choosing between pooled and separate predictions gave **2.90945%** with the registered blend options and fallback. That selector has the answer. A [separate analysis](results/HINDSIGHT.md) tested how much benefit that information could create even if the private probability were correct at each observed history.

With standalone predictions, conditional expected savings were 1.06279 bits per byte and observed savings were 1.06315. That is **99.97%** of the observed advantage. The share stayed above 99% after every single-home omission. The calculation assumes the model gives the true probability at this step. It cannot establish calibration or show that every remaining feature is useless. This diagnostic has a different reference and no fallback, so its numbers cannot be subtracted from the 2.90945% bound.

A [second calculation](../carry/results/PRIOR.md) gives an upper bound for a different question. If the 25 standalone predictors and their Bayesian updates stay fixed, even the best initial distribution chosen for each entire query could save at most 0.05660% over equal starting weights on these histories, including final rounding.

## Evidence and limits

The [full report](results/RESULTS.md) includes all controls, seeds, omission ranges, timings, forecast changes and restart checks. See the [receipt](results/summary.json), [costs](results/paths.npz), [companion recurrence study](../carry/README.md) and [reproduction guide](REPRODUCE.md). The 16 seeds reuse eight donor panels on the same nine destinations. Intervals describe those panels. Search and fitting are free at this preliminary gate. Neither a new native learner nor a development trial qualified. No retention or unseen-family claim follows.
