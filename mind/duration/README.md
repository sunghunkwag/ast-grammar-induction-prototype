# Why an apparent duration effect failed to transfer

**No extra charged savings in 144 paired comparisons.** A transferred rule decides which ages of a run should share evidence when predicting a change. Across the nine familiar destinations, more historical evidence quickly led it to discard age altogether. Even perfect selection of the best of 256 rules for each full query failed to beat the strongest reference with free fallback. The [registered threshold](SCREEN.md) is 2%. We omitted this family from native development.

![Four historical fits and the losses relative to two local controls](results/curve.png)

## What actually improved?

The first chronological transition saved 0.075992 bits per byte averaged over the 25, 100 and 200-byte prefix rates. At round two every destination chose the rule with **zero age boundaries**. The next two rounds changed none of 14,400 forecasts each. Every possible six-segment subset already picked the same rule. Of [2,520 acquisition orders](results/ORDER.md), 630 ended below their starting loss and **zero** improved at all three transitions. These orders reuse observations.

The [paired comparison](results/RESULTS.md) trains on one 128-byte segment from each other home per seed. The recipient learns counts from its own past and starts empty for each fragment. Compared with a private mixture of all partitions, transfer cost an extra 0.01926, 0.02856 and 0.05573 bits per byte across the first 25, next 75 and last 100 query bytes. The final excess was 0.05782 against training on the same volume of local history. The descriptive 95% intervals over eight historical panels were [0.04506, 0.06641] and [0.04714, 0.06849] respectively. All 16 seed means lost both late comparisons. Seeds eight apart share a panel. Every visit to a given home shares its query.

The transferred path matched age-independent predictions on 106 of 144 visits. When the analyst selected by earlier support alone, adding transfer to the full menu changed zero choices. Gains over weaker controls cannot be attributed to the transferred rule.

## Two explanations tested

1. **Was the initial grid too coarse?** The [predeclared relaxation](PARTITION.md) allowed all 2⁶⁴ partitions of ages through 65. The best common partition still offered zero extra savings. Choosing different partitions for each position after seeing each query and granting arbitrary initial Bayesian weights gave a [ceiling of 0.112697%](results/PARTITION.md). The maximum under any single omission was 0.127080%. This bound assumes fixed partitions, private half-count estimates, the specified spacings and a one-unit output tolerance.
2. **Why does the observed change rate fall with age?** A [secondary analysis](results/RATES.md) after inspection of the primary results found a 33.917 percentage point fall between age one and age nine or more. Randomizing change order within each position retained 26.535 points in expectation. Redistributing changes across positions while preserving each width total retained 12.485. The difference of 14.050 points was below the required half of the observed contrast. Excluding microscopy also reduced the fraction reproduced to 73.62%, below 75%. Unequal rates plausibly account for part of the pattern. Their sufficiency remains open. The controls use completed counts and cannot forecast.

## Scope and decision

This was the first registered use of the [separate weather continuation](../worlds/CONTINUATION.md), a period change in a familiar domain. Its first 400 bytes supplied weather support and query. The first 1,024 original bytes still supplied historical training. Omitting weather left zero primary opportunity and a 0.102586% upper bound for separate partitions.

The experiment trained and priced bounded candidate rules in the independent Python judge against the existing sandboxed C workers. It did not qualify a new C learner, a compute-matched newcomer study or a sealed exam. The four fits diagnose dependence on the training history. They cannot measure lifelong retention, forgetting or improvement across independent kinds. No unseen domain or exam was accessed. See [reproduction, checks and costs](REPRODUCE.md) and the [research ledger](../CONTINUE_RESEARCH.md).
