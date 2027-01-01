# Learning which earlier changes predict the next one

**The foreign graph helped early, then lost its advantage.** The [registered screen](SCREEN.md) reached 0.287236% of the original charge with a descriptive 95% interval of 0.28186% to 0.29260% across eight donor panels. Even allowing 5⁴⁸ possible tables at each width saved only 2,746.9 bits against a threshold of 19,126.5 bits. Omit this family.

A recipient groups bits at each candidate width from 2 to 33. For each position it models change from the preceding group. It asks which earlier change is informative about the next one. Every candidate edge maintains private counts and a running comparison with the node's own frequency. A rule learned on the other homes uses support, disagreement, past advantage and whether the leading parent is adjacent. It can turn a link off, select one of three proposed links, or blend one with the node's own estimate. Only the 48 decisions travel. Both the private and foreign rules update all edge statistics after each prediction.

## Early advantage and later reversal

Each cell below is the reduction in raw bits per byte from using the transferred rule instead of the stated control. A negative value means transfer cost more.

| Control | First 25 bytes | Next 75 | Last 100 |
| --- | ---: | ---: | ---: |
| Same table fitted online from zero | +0.07270 | +0.04282 | −0.05050 |
| Always choose the nearest parent | −0.02251 | +0.03249 | −0.01857 |
| Same volume of destination history | +0.00086 | −0.04554 | −0.04056 |
| Same graph with active edges displaced | +0.24076 | +0.38530 | +0.44374 |

Versus private online learning, all 16 seed means improved initially and all 16 worsened in the last 100 bytes. The corresponding panel intervals were [0.05188, 0.09351] and [−0.07236, −0.02863]. The cumulative 200-byte difference was −0.000103 bits per byte, with interval [−0.01415, 0.01394]. Each panel feeds two seeds on the same destinations. The repeated evidence supports a timing effect on these observations. Its relevance to other domains remains unknown.

![Savings by window and contributions from support choices](results/transfer.png)

The displaced control lost substantially. So did removing widths 8, 16, 24 and 32, which raised the foreign rule's loss by 1.87026 bits per byte. Yet always using the nearest edge essentially tied it at 200 bytes. The rule made 1,665,396 edge changes across widths and paired query visits. Frequent structural changes alone gave little advantage over this simple control.

## How much survives selection?

The [full report](results/RESULTS.md) separates whole-query hindsight from selection on the preceding fragment. Adding the foreign option changed 16 of 144 choices and saved 0.05327% of the original charge, with panel interval [−0.01384%, 0.12044%]. [Tracing each change](results/CHOICES.md) showed that weather saved 644.49 bits and astronomy lost 135.02. The other seven homes kept their earlier choices. The graph never duplicated a complete Base trajectory on a query.

In a [separate fixed-width check](results/PERSISTENCE.md), fitting a table on preceding support saved 0.14883 bits per byte over that fragment's best constant. Freezing both choices and comparing on the next fragment retained only 0.00407 bits per byte, **2.73% of the fit saving**. Omission of one home at a time gave a range of −0.00777 to 0.01612. Even resolving every support tie with knowledge of the future left 0.13334 bits per byte of the gap to the query optimum. Most of the gap occurred in cells with a unique support winner. Averaging the forward effect equally across widths yielded a loss of 0.00591 bits per byte.

Over four growing histories the three successive savings in mean prefix loss were −0.005979, −0.000324 and +0.021587 bits per byte. The lowest final loss followed two regressions. This intervention reuses the same destinations and gives no evidence of three sustained gains. The gate did not qualify a new C learner or a retention trial.

[Analysis of joint changes](../span/README.md) · [Prices](results/paths.npz) · [Receipt](results/summary.json) · [Costs and replication](REPRODUCE.md)
