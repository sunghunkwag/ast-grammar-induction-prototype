# Can conditional interactions transfer across generations?

**The three causal rules failed.** AdaGrad, normalized updates and shrinkage each reached **0 of 16** qualifying seeds. The requirement was at least 12. All three methods have been retired as candidates. The prior [screen](../interaction/README.md) found enough hindsight opportunity to run the experiment, but the incremental effect did not survive the controls. No exam or replication kind was opened.

![Learning curves and adjusted paired intervals](results/learning.png)

## What improved and what failed

The [native interaction layer](net.c) lets one neuron's learned voice modulate another's vote. Every forecast is scored by the [separate judge](../judge/coupled.py) before it releases the next bit. Nothing fitted with hindsight reaches a trained policy. At each recipient birth the proposed layer inherits only the learned readout coefficients. Each recipient starts with an empty private delay history and optimizer. We kept the base trajectory unchanged to isolate the effect of the added coefficients. This tests a readout layer, leaving deeper changes to the private representation unresolved.

At 200 fresh bytes in generation four, **AdaGrad used 6.45008 bits per byte**, down from 6.55779 with the pooled representation. It saved 0.10771 [0.09434, 0.12108] bits per byte or 1.64% raw. Inheritance beat a reset by 0.01829 [0.01376, 0.02283]. Spending all historical work on local replay with the same rule cost an extra 0.23187 [0.19937, 0.26437]. Those comparisons alone do not establish the value of cross-neuron interaction.

* The own-only predictor cost 6.45203 bits per byte. Adding cross terms saved just 0.00195 [−0.00356, 0.00746]. The interval includes zero. Much of the improvement appears attainable by recalibrating individual neurons.
* Replacing the partner by its private activity 64 ticks earlier cost **6.40786**. All 16 seeds favored the delay, by 0.04222 [0.03747, 0.04697] on average. Normalized and shrinkage updates also lost to their delayed controls in all seeds. The delayed AdaGrad control reached 0 qualifying seeds. Its value as a control remains descriptive.
* The normalized method reduced mean learning cost by 0.04800 [0.00181, 0.09419] from first to fourth generation at adjusted confidence. The adjacent gains were 0.02896, 0.00922 and 0.00982. Every adjusted adjacent interval included zero and the second gain was smaller than the first. At 200 bytes this method also lost to pool by 0.10235 bits per byte.
* AdaGrad's cumulative rates at 25, 100 and 200 bytes were 7.02421, 6.45486 and 6.45008. Corresponding pooled rates were 7.16663, 6.56391 and 6.55779. Across all three prefixes AdaGrad's generation-four learning cost was slightly worse than generation one's. Mean performance on the familiar repeated prefix improved by 0.06805 bits per byte, but five of nine home means worsened. This is a retention probe on previously encountered data.

Unless labeled adjusted, brackets give 95% Student intervals over matched seeds on the same six development streams. The [prospective decision](PLAN.md) uses the wider 98⅓% intervals for the three candidates. Uncertainty about other kinds of data and the cumulative effects of repeated development are outside those intervals. Further diagnostics examined [memory formation](../writegate/README.md), [joint address recurrence](../recall/README.md) and [timing interventions](../lagcheck/README.md).

## Budgets and verification

The 9,600 rows cover 25 arms, 16 seeds, four generations and six fixed public newcomers. We matched 641,024, 1,230,848, 1,820,672 and 2,410,496 neuron steps per 200-byte recipient at generations one through four. Every paired tick computed all 15 readouts and updates. Replay-only updates of joint readouts were discarded because the two banks can see different replay labels. Early prefixes have equal fresh data and different accrued replay costs. Physical execution is shared among readouts. Neither the historical budget nor its reallocation implies identical machine instructions in separate recipient processes.

The matched program charge was 14,752 bits. Including 36.78125 bits for generation-four steps, the standalone AdaGrad policy cost 80.39399 bits per byte and standalone pool cost 34.26170. These figures charge a program per recipient and include historical neuron steps. They omit dynamic memory rent and historical program transmissions. The extra 9,248 policy bits overwhelm 21.54 saved prediction bits on a short task. The two equal-padded values are 80.39399 and 80.50170.

The comparison took **344.51 seconds** at 1,109.03 CPU seconds. We verified 4,558,848 original forecast packets by digest, 100 no-op rejections, 100 changed-suffix checks, eight replay schedules and independent [remote reconstruction](results/restore.json). The native single-core timing fixture reached 4.20 million neuron steps per CPU second for pool with the full set of readouts. This falls short of ten million. The timing fixture uses speech for workload only.

Including all four opportunity and intervention screens, calibration, the matched study, wake and timing fixture, this round used **1,878,146,816 physical neuron steps and 2,430.39 CPU seconds**. The [main report](results/RESULTS.md) accounts for 1,833,910,016 steps. The [recall](../recall/results/summary.json) and [timing](../lagcheck/results/summary.json) follow-ups add 29,491,200 and 14,745,600. These totals include scored search and validation, exclude compilation, unit tests and offline reporting, and exclude earlier work that created the frozen donor checkpoints.

[Registered protocol](PLAN.md) · [All comparisons and seed outcomes](results/RESULTS.md) · [Reproduction commands](REPRODUCE.md) · [Checkpoint](https://github.com/sunghunkwag/ast-grammar-induction-prototype/tree/mind/coupled-state)
