# Can another domain teach which observations deserve a permanent place in memory?

**The transferred rule lost to immediate writes and to private online learning in the last 100 bytes in all 16 paired seed means.** It never beat the cheapest reference trajectory on a complete query. Even allowing a choice among 256 rules after seeing each query saved just **0.01871 bits across 144 visits**, or **0.00000196%** of the charged cost. This [registered screen](SCREEN.md) missed the 2% threshold. Retire this family of delayed writes with fixed assignments.

![Learning curves by amount of donor history and paired differences in three query windows](results/curve.png)

## How the rule learns

Previous [memory experiments](../regimes/README.md) found that earlier counts helped when patterns returned. Here the learner can reject observations that seem unlikely to help again. For each group width from 2 to 33, it tracks which positions changed relative to the preceding group. It holds one active profile and up to two dormant ones. Each profile keeps its latest observation provisional. If a later group joins that profile, the judge checks whether the provisional observation improved its forecast. Only after scoring the group can the earlier observation enter permanent counts.

A rule decides whether to keep the observation using that credit signal, the return of a dormant profile and the amount of evidence already available. Training compares all 256 rules on one 128-byte segment from each of eight other homes. Only the eight decisions transfer. A common writer assigns every group independently of those decisions. The competing predictors keep separate counts. Training, support and query start with empty private memory.

## What transferred?

The [paired study](results/RESULTS.md) compares the trained rule against earlier causal predictors, equal-volume local training, a private mixture of the new rules, feature removals and a shuffle. Positive values below favor transfer in raw bits per byte. The descriptive intervals use eight historical panels, each repeated under two sandbox seeds. Every fit uses the same nine familiar destinations for evaluation.

| Alternative | First 25 | Next 75 | Last 100 | Final window 95% interval |
| --- | ---: | ---: | ---: | ---: |
| Immediate writes | +0.00325 | −0.03645 | −0.03880 | [−0.06248, −0.01512] |
| Private online mixture | +0.00261 | −0.04241 | −0.02459 | [−0.04827, −0.00091] |
| Historical local fit | +0.12784 | −0.10881 | −0.00917 | [−0.03286, +0.01451] |
| Shuffled rule | +0.00704 | +0.02557 | +0.00716 | [−0.01484, +0.02915] |
| Credit suppressed | +0.03399 | +0.02505 | +0.03310 | [−0.00744, +0.07364] |
| Return suppressed | −0.00276 | −0.00010 | −0.00644 | [−0.02032, +0.00744] |
| Size suppressed | +0.02512 | +0.08375 | +0.06887 | [−0.06280, +0.20054] |

**Selection and concentration.** The support selector chose the foreign addition zero times. All 13 strict hindsight improvements came from one seismogram query and one mask. The original table rounds its intervals to zero. [Higher precision](results/MATCHING.md#magnitude-of-the-primary-result) gives [0.00000144%, 0.00000248%] across panels. Omitting seismogram eliminated the effect. Omitting weather, which used a later period, left 0.00000219%. Repetition across seeds gives no evidence of independent domain generalization.

**Learning curve.** Four chronological fits added 256 bytes per donor at each round. Adjacent savings in mean prefix loss were −0.001000, +0.001096 and −0.001541 bits per byte. In the [order study](results/ORDER.md), 810 of 2,520 schedules improved the endpoint, 43 improved every round and zero sustained three nonshrinking gains. Against retaining only the newest pair of segments, accumulation saved 0.003058 in mean prefix loss averaged across schedules but cost 0.002463 more in the last window. These are history comparisons on fixed queries. Retention of old tasks remains untested.

**Scope of the search.** The [group replay](results/BOUND.md) let an analyst choose anew among 256 saved trajectories after seeing every group. Even with free fallback and arbitrary initial Bayesian width weights, the ceiling was 0.996761% additional charged savings. The largest ceiling when dropping one home was 1.125338%. This covers switching among frozen histories. New assignments can change those histories. On actual returns to dormant profiles the transferred rule cost 0.012822 more bits per tick than immediate writes before width mixing.

## Was the credit signal informative?

The group used to validate an observation also helps determine which profile wins. A [separately registered probe](VALIDATION.md) checked whether that verdict predicted the observation's value on the next complete chronological group, regardless of the next winner. An independent replay removed only the earlier observation for that one group, leaving the newest evidence intact.

* **36,987 probes.** Following the verdict saved 0.001329 bits per eligible tick against keeping every tested observation, but cost 0.004975 more than erasing every tested observation. The [test](results/VALIDATION.md) required at least 0.001 saved against both. On positive verdicts, keeping the observation hurt on average in every destination. This does not show that permanently clearing memory helps.
* **How much prior evidence matters.** In a [post hoc comparison](results/MATCHING.md), matching on destination, width, validation assignment and profile size reduced the credit gap from −0.004031 to −0.000401 bits per tick. The matched gap changed sign under some omissions. For 1–3 previous groups it was −0.002833. For 4+ groups it was +0.001130 and positive under all two-home omissions. This is a difference between two conditional effects. The corresponding saving from keeping a positively rated observation in larger profiles was only +0.000584. Widths overlap, matching excludes unpaired evidence, and the size itself was never randomized.

The result suggests checking uncertainty about **which profile owns an observation** before using that profile to judge the observation's value. Changing read or write permissions on an already chosen history has yielded little remaining opportunity. The [ledger](../CONTINUE_RESEARCH.md#next-mechanism-to-investigate) describes a separate falsifiable test.

This exploratory study used the external judge and existing sandboxed checkpoints. No new native learner, equal-compute newcomer evaluation, independent confirmation or sealed exam qualified. The original development and replication requirements remain in force.

[Costs, versions and replay instructions](REPRODUCE.md) · [All primary results](results/RESULTS.md) · [Research ledger](../CONTINUE_RESEARCH.md)
