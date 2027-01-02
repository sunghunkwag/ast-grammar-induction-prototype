# Can donors teach when to keep a second explanation?

**A second explanation helped prediction. Learning when to keep it from other domains did worse than adapting privately.** Over the final 100 bytes the transferred rule beat a single greedy history in all 16 seed means. It lost to the private mixture in all 16. Even after seeing the answers, choosing the best of 16 complete rules saved **zero additional bits in 144 visits** over the full reference. The [registered screen](SCREEN.md) missed the 2% requirement. Retire these pruning rules.

![Paired prediction savings across three windows and the chronological loss minimum in the second round](results/curve.png)

## What changed in memory?

The [preceding experiment](../consolidation/README.md) delayed writes after choosing one winning profile. An erroneous assignment could then influence the entire future archive. Here each candidate considers two possible histories of which profile generated each group of changes. It updates each history's counts separately, merges identical successors and ranks them by probability. The current leader always survives. A four-bit rule decides whether to preserve a second history using the likelihood gap and how often the leading profile has already won. The next bits can move the second hypothesis into first place.

The external judge trained each rule on one 128-byte segment from each of eight other homes. All private memory reset per fragment. Each of eight training panels recurred under two sandbox seeds. A separate control used an equal number of earlier bytes from the destination. Only the four decisions traveled. No method saw an answer before predicting it.

**The intervention changed behavior.** Over the repeated query visits and overlapping widths, the fitted policy kept two histories on 484,140 of 705,600 updates. A successor from second place became the leader 39,056 times. Forcing the second slot to duplicate the first reproduced the original greedy predictions. The policies used the same two parent slots, with the number of proposals varying by profile occupancy. A change of leader alone gives no evidence that loss decreased.

## What transferred?

[Paired results](results/RESULTS.md) give the savings below in raw bits per byte. Positive favors the foreign fit. The 95% intervals summarize variation in the final window over the eight training panels. All panels used the same nine familiar destinations.

| Comparison | First 25 | Next 75 | Last 100 | Final 95% interval |
| --- | ---: | ---: | ---: | ---: |
| Greedy or padded duplicate | +0.052635 | +0.036337 | +0.069411 | [+0.03594, +0.10288] |
| Always preserve a distinct runner | −0.049741 | +0.012221 | −0.033508 | [−0.06698, −0.00004] |
| Private online mixture | −0.042339 | −0.021535 | −0.079837 | [−0.11331, −0.04637] |
| Matched local fit | +0.015573 | −0.016087 | −0.003807 | [−0.03728, +0.02966] |
| Shuffled decisions | −0.020148 | +0.001649 | −0.001122 | [−0.03439, +0.03215] |
| Ignore likelihood gap | −0.010229 | +0.010018 | −0.003209 | [−0.02763, +0.02122] |
| Ignore evidence count | +0.002412 | +0.014324 | +0.005989 | [−0.04095, +0.05293] |

The full query cost 5.44595 bits per byte with transfer, 5.42756 with unconditional branching and 5.39267 with the private mixture. Support never chose the foreign addition. Dropping weather, where the query came from a later period, left the gate at zero. This screen does not establish performance at matched native cost. The private mixture evaluates the entire bank.

## Can the system improve with experience?

[Four rounds](results/ORDER.md) added 256 bytes per donor each time. Mean prefix loss dropped 0.061785 bits per byte on the second round, then rose 0.020183 and 0.001102. Just one destination changed rules on the first transition. Of 2,520 acquisition orders, 1,530 improved the endpoint but only four sustained three positive nonshrinking gains. The final fit lost to all three local or fixed controls on the last 100 bytes, even after any one destination was omitted. Against keeping only the latest two segments per donor, cumulative training saved 0.017333 on mean prefix loss averaged over orders but cost 0.040454 more in the last window. This tests retained training evidence on fixed queries. Lifelong retention remains untested.

## Why did the test fail?

1. **The most useful uncertainty was in established profiles.** In [43,524 controlled comparisons](results/DIAGNOSTIC.md), preserving both explanations for just the next group saved 0.006454 bits per eligible tick overall compared with keeping only the leader. When the two explanations were close, the saving was 0.007506 with fewer than four prior groups and 0.021092 with at least four. The latter remained larger after any two destinations were omitted. The registered hypothesis predicted the opposite. These measurements precede width mixing and the observations overlap.
2. **The rule class has little room over private learning.** The [likelihood calculation](results/ENVELOPE.md) limits perfect selection to 4 bits per query over an ideal uniform Bayesian mixture of 16 trajectories. With verified wire rounding and tariff margins the limit on these queries is 5.001 bits each, or 0.075034% of the charge. Even an optimistic analyst switching between the saved trajectories at every group and optimizing initial width weights had a separate ceiling of 0.750408%. These arguments allow each policy to change its own history. They exclude new predictions outside the bank.
3. **Earlier methods also beat the entire family.** A [post hoc decomposition](results/BOTTLENECK.md) found 107.28 excess bits per visit relative to the best earlier whole path. Perfect choice of the pruning rule could remove only 12.66 bits, or 11.8%. The remaining 94.62-bit gap was positive on every destination. Even switching among all causal paths and branch members after seeing the answers at both evaluation boundaries saved only 0.286824% of charged cost. This leaves finer timescales and genuinely new predictions open.

The next question is whether foreign experience can shape the prediction itself, including how an unfamiliar observation changes nearby predictions. The [ledger](../CONTINUE_RESEARCH.md#next-mechanism-to-investigate) gives the proposal. This exploratory screen qualified no new C learner, newcomer test, independent confirmation or sealed exam.

[Experiment and costs](REPRODUCE.md) · [All comparisons](results/RESULTS.md) · [Research ledger](../CONTINUE_RESEARCH.md)
