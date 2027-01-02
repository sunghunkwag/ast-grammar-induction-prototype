# Can donors teach how often familiar values will return?

**Short-term changes in frequency helped late in a query. Adding longer history hurt.** Neither effect established transfer across generations. On nine familiar homes the historical foreign rule added **0%** savings across 144 paired visits. Even choosing a different fixed table after seeing each query gave a [conservative ceiling of 1.152%](results/CAPACITY.md) under the stated rounding assumptions. The [2% gate](SCREEN.md) excludes this family from native development. No newcomer or sealed test was opened.

![Learning over four historical rounds and paired adaptation by window](results/curve.png)

## What can transfer?

The [previous graph experiment](../links/results/FACTORS.md) traced much of the deficit against local training to predicting the number of times a value had appeared. Here a recipient keeps its own dictionary of completed bit groups at each width from 2 to 17. For example, when a value appears for the third time, the population of values seen twice falls by one and the population seen three times rises by one. A rule can use this movement without knowing any individual value.

The [external judge](../judge/spectrum.py) estimates how often each class is hit relative to its expected probability under a private model of bit changes, frequencies and transitions. The only shared quantities are corrections to this model. They depend on the earlier count, the number of values with that count and whether that population rose, fell or stayed level over the preceding 8 and 32 completed groups. Every bit is priced before disclosure. No recipient sees formats, class labels from the future or another recipient's values.

Each foreign fit learns from one earlier 128-byte segment per donor, with the recipient excluded. Local receives the same 1,024 historical bytes by volume from the destination. Online starts empty. The [primary comparison](results/RESULTS.md) retains 179 previous paths and adds 12. Base contains the earlier paths, empirical frequency, Online, Local and the private model without correction. Even with free fallback to the cheapest Base path on each query, adding Spectrum never lowered loss. Selection on preceding support also chose it zero times.

## Adaptation

Positive values mean the historical foreign fit saved raw bits per byte. The descriptive paired 95% intervals use eight historical panels. Seeds eight apart reuse a panel, and every panel uses the same nine queries.

| Alternative | First 25 | Next 75 | Last 100 | Last 100 interval |
| --- | ---: | ---: | ---: | ---: |
| Private online fitting | +0.008231 | −0.024664 | −0.090636 | [−0.10568, −0.07559] |
| Historical local fitting | −0.032144 | −0.077928 | −0.077037 | [−0.09208, −0.06199] |
| Private model without correction | +0.065593 | +0.068986 | +0.093325 | [+0.07828, +0.10837] |
| No movement features | −0.005533 | −0.021232 | +0.044059 | [+0.03410, +0.05402] |
| Only the short movement feature | −0.001228 | −0.023935 | −0.025705 | [−0.03211, −0.01930] |
| Shuffled movement codes | +0.048686 | +0.060697 | +0.078683 | [+0.05066, +0.10670] |

The small early advantage over online fitting had an interval of [−0.00010, +0.01656]. Online won both later windows in all 16 seed means. Local won every window.

An [independent replay](results/FACTORS.md) compared all rules at each foreign fit's support-selected width. Over 12,400 complete words the correction saved 0.075157 bits per byte on predicting counts against the uncorrected model. It lost 0.055522 to Online and 0.058203 to Local. The loss against Online after byte 25 reached 0.066897. A common multiplier cancels among values of equal frequency. Removing the bit tree cost 1.164188 bits per byte on identifying a value given its count, showing how much the private representation contributes.

## Why did the shorter window win?

Splitting a rate into three movement signs triples the total smoothing prior. A [post hoc control](results/SHRINKAGE.md) first increased the prior on the pooled rate, then separated the signs at the same total prior. In the last 100 bytes, splitting by the eight-group sign saved **0.071976** bits per byte with interval [+0.062525, +0.081427]. Further splitting by the 32-group sign cost **0.021674** with savings interval [−0.029018, −0.014330]. These directions survived every single destination omission. The short signal had no clear benefit in either earlier window. The decomposition depends on the order of interventions and reuses the same questions.

## Did learning accelerate?

The chronological gains in the mean of three prefix rates were −0.003705, +0.002661 and +0.001157 bits per byte. Of [2,520 acquisition orders](results/ORDER.md), 2,160 improved the endpoint and only 38 sustained three positive, nonshrinking gains. Retaining all historical observations saved 0.004903 on average over retaining only the latest pair. The final fit still lost 0.070391 to Online and 0.056792 to Local in the last 100 bytes despite having eight times the historical volume of Local.

This tests retention of evidence on fixed questions. It cannot establish retention of earlier abilities. Native schedules were matched, while the screen waived additional fitting, inference, search, selection and storage. No new learner qualified for the equal-compute development comparison.

## Why does perfect count information look so valuable?

The [width analysis](results/RESOLUTION.md) found that the ideal count ceiling of 12.469043% came entirely within reach of a two-bit alphabet. When all four values have different counts, disclosing the correct count discloses the next value. Choosing widths on support lowered the estimate to 4.262664%, still with access to the answer. Knowing only whether a value was unseen gave at most 1.318932% with rounding and the private mass within each side unchanged.

The [fixed correction bound](BOUND.md) covers every multiplier table in the registered range at the original population cells. It permits hindsight fits and free width selection. The ideal upper bound was 0.480834%. Allowing one wire unit at each rounding stage gave 1.151533%, at most 1.296804% to six decimals after one omission. Changing the private word masses or refitting inside the query would require a different analysis.

[Prices and controls](results/RESULTS.md) · [Compute and reproduction](REPRODUCE.md) · [Research ledger](../CONTINUE_RESEARCH.md)
