# Where did the savings go?

Post hoc decomposition of the [full-query comparison](OBJECTIVE.md) to the untrained map. It reuses public totals only. Each destination has one 200-byte query, one untrained map and eight transferred fits.

1. Hold the untrained map's cheapest full-query width fixed. Measure its loss minus the trained map's loss at that same width.
2. Credit any further savings from allowing each trained map to pick its own best width.
3. Add the difference between the two costs of deploying a mixture instead of using the respective best widths. This last term includes rounding.

Steps 1–3 sum to the actual deployed savings before rounding. The mean across widths is separate. All amounts are raw bits per byte. The cheapest width is chosen in hindsight with ties to the smallest. It is never given to the learner. Widths count bits per hypothesized word.

| Destination | Initial best width | Unchanged / 8 | Mean over widths | 1. Fixed | 2. Reselect | 3. Mixing | Actual |
|---|---:|---:|---:|---:|---:|---:|---:|
| Speech | 16 | 8 | +0.1350507 | -0.0879331 | +0.0000000 | -0.0000026 | -0.0879357 |
| ECG | 16 | 8 | +0.1895026 | -0.1803603 | +0.0000000 | +0.0000016 | -0.1803587 |
| EEG | 16 | 4 | +0.0983262 | -0.0258806 | +0.0302062 | +0.0002118 | +0.0045375 |
| Weather | 16 | 8 | +0.1068612 | -0.0807578 | +0.0000000 | +0.0000040 | -0.0807538 |
| Microscopy | 8 | 8 | +0.1332790 | -0.2135493 | +0.0000000 | -0.0000001 | -0.2135494 |
| Astronomy | 8 | 8 | +0.1565693 | +0.0789240 | +0.0000000 | -0.0000010 | +0.0789231 |
| Seismogram | 16 | 8 | +0.0782823 | +0.1147531 | +0.0000000 | -0.0000033 | +0.1147498 |
| Satellite | 8 | 8 | +0.1318420 | -0.0025427 | +0.0000000 | -0.0000007 | -0.0025434 |
| Multilingual | 8 | 8 | +0.0935079 | -0.0441673 | +0.0000000 | -0.0000007 | -0.0441680 |
| All | — | 68 / 72 | +0.1248023 | -0.0490571 | +0.0033562 | +0.0000232 | -0.0456776 |

## Could perfect width selection fix this?

The trained map with its own best fixed width costs +0.0257003 bits per byte more than the deployed Random mixture. At a uniform prior over 16 widths, the ideal mixture costs at most four bits more per query than the best width. Recompute this ideal cost by summing the 16 complete likelihoods and dividing by 16. The largest absolute discrepancy from the actual rounded Feature mixture is 0.0014879 bits per query. This argument does not bound changing the predictors or switching widths within a query.

## Choosing a width from earlier bytes

For every map, select the cheapest width using only bytes 1–25. Keep the same width for the rest of the query while the readouts continue updating. Compare the two maps at Random's choice, at Feature's choice and at their respective choices. The last comparison uses the original mixtures for reference. All differences are Random minus Feature in bits per byte. The 33–128 interval overlaps the two disjoint later windows. Intervals and omissions follow the [training proxy analysis](OBJECTIVE.md). These checks use the same observations.

| Selection | Bytes | Mean | Home 95% | Drop-one range |
|---|---|---:|---:|---:|
| Both at Random | 26–100 | -0.0030824 | [-0.1022929, +0.0961281] | [-0.0319010, +0.0185085] |
| Both at Random | 101–200 | -0.0016408 | [-0.1035007, +0.1002191] | [-0.0214495, +0.0274684] |
| Both at Random | 33–128 | -0.0063872 | [-0.1081840, +0.0954095] | [-0.0289387, +0.0206891] |
| Both at Feature | 26–100 | -0.0364524 | [-0.1106814, +0.0377766] | [-0.0529870, -0.0190327] |
| Both at Feature | 101–200 | -0.0122624 | [-0.1091632, +0.0846385] | [-0.0321003, +0.0155192] |
| Both at Feature | 33–128 | -0.0314872 | [-0.1150002, +0.0520258] | [-0.0503161, -0.0075483] |
| Separate | 26–100 | -0.0370718 | [-0.1102357, +0.0360921] | [-0.0536838, -0.0197295] |
| Separate | 101–200 | +0.0230698 | [-0.1210668, +0.1672064] | [-0.0263086, +0.0552679] |
| Separate | 33–128 | -0.0137404 | [-0.1101920, +0.0827112] | [-0.0352923, +0.0124168] |
| Mixtures | 26–100 | -0.0727755 | [-0.1845000, +0.0389490] | [-0.0937872, -0.0370519] |
| Mixtures | 101–200 | -0.0003066 | [-0.1035763, +0.1029631] | [-0.0198857, +0.0289694] |
| Mixtures | 33–128 | -0.0484695 | [-0.1572738, +0.0603348] | [-0.0748232, -0.0260132] |

![Savings by destination and deployment criterion](reversal.png)

The paired means need not describe any specific home. Different private readouts at a fixed width can have different histories. This accounting does not identify which update caused the loss. See [costs and checks](../REPRODUCE.md).
