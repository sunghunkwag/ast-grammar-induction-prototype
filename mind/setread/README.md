# What transferred when a network learned from private examples?

**An early advantage over replay disappeared.** On the first 25 bytes a transferred network saved 0.61232 bits per byte over refitting from scratch. It won in all nine familiar domains. On the final 100 bytes it cost 0.26001 more and won in only one domain. A simple distance kernel beat the network over the full query in every domain.

The [registered screen](SCREEN.md) found **0% incremental charged savings in 144 visits**. The transferred network never improved on the best of 291 complete baseline paths, even with free fallback. Selecting on the preceding support fragment never chose it either. The 2% gate required an average saving of 133.28 bits per 200-byte visit. The best baseline already cost 224.15 fewer bits than the transferred model on average. All single-destination omissions, including the weather continuation, gave the same decision.

This family stops at the exploratory home screen. The [native development wall](../lens/PLAN.md) remains unchanged. No new native learner, development evaluation or sealed examination qualified.

![Acquisition over four rounds and early and late effects against six controls](results/transfer.png)

## What the network learned

The judge trained a small neural network to interpret a changing collection of context and outcome pairs. It sees how earlier contexts match the current one, the signs of the earlier outcomes and the private frequency estimate. It combines examples without using their enumeration order. The model evaluates 16 word widths in parallel and weights them by loss on previously disclosed bits. Only 120 fitted coefficients can travel. A recipient reconstructs its own memory from raw bits after each prediction. No examples cross domains.

The full network and its separately trained additive control each improved on initialization in all 72 historical segments. The full model cut in-sample loss from 6.11557 to 5.12495 bits per byte. On the fresh fragments the ranking changed. The paired foreign fit averaged one 128-byte fit from each of eight other homes. Local averaged eight such fits from the destination. Both used the same historical data volume and optimization steps. Replay began empty and refitted every 256 disclosed bits. Kernel used the same contexts and example budget with distance-based weights.

| Query comparison | First 25 | Next 75 | Last 100 | Full 200 | Full 95% across domains |
|---|---:|---:|---:|---:|---:|
| Set vs Local | −0.24473 | −0.16301 | −0.31265 | −0.24805 | [−0.48083, −0.01526] |
| Set vs Replay | +0.61232 | +0.25150 | −0.26001 | +0.04085 | [−0.17072, +0.25242] |
| Set vs Kernel | +0.15702 | −0.20447 | −0.29951 | −0.20680 | [−0.31495, −0.09866] |
| Set vs Shuffle | +0.29079 | +0.96424 | +1.08684 | +0.94136 | [+0.42285, +1.45987] |

Positive numbers mean Set saved raw bits per byte. The 95% domain intervals against Replay were [+0.18574, +1.03890] early and [−0.44913, −0.07089] late. Replay had no refit opportunity until bit 257. The first 25 bytes therefore measure the benefit of a trained initialization. Full-query savings alone would conceal the reversal.

The 16 seeds repeat eight historical training panels twice. Set lost to Local on all eight panel means. The descriptive panel interval for this difference was [−0.29660, −0.19949]. All panels reuse the same queries and different destinations share training data. These comparisons explore a mechanism on familiar domains. Each domain contributes one fresh query. [All prices, accuracy, comparisons, omissions and costs](results/RESULTS.md) include the seven additional ablations and 284 inherited trajectories.

## What accumulated?

The [chronological experiment](results/ORDER.md) added 256 original bytes from each donor per round. Mean prefix savings were +0.011927, +0.000041 and −0.010562 bits per byte. The final regression remained after dropping any one destination. Full-query performance peaked in round two. Across 2,520 possible orders, 1,350 improved the mean prefix endpoint but only 27 sustained three positive nonshrinking gains. Averaging across orders gave diminishing gains. The rounds reuse the same trained segments. They measure sensitivity to accumulation and order without independent replications.

[Two retention checks](results/RETENTION.md) passed. Accumulation saved 0.06274 bits per byte over keeping only the latest pair on early donor data, and 0.05466 on early data of excluded destinations. On later excluded data the gain over freezing the first pair was 0.00264, with an omission range of [−0.00420, +0.01299]. The final check failed. This is evidence of incomplete retention under the registered rule. It does not establish catastrophic forgetting.

## What could explain the failure?

Choosing among the existing predictors leaves little room for improvement. In a post hoc comparison, selecting one of the 291 baseline paths on earlier support cost 4.46597 bits per byte. Giving the selector the entire query in advance lowered this to 4.43552. Even that perfect single choice would save only 877.00 bits across 144 visits, or 0.09139% of the charge. The primary screen already compares against the cheaper value. This explains why a new search strategy must be able to produce genuinely different forecasts.

Keeping the right outcome with each earlier context mattered. Rotation cost 0.94136 bits per byte over the full query. Removing the private frequency term cost 1.39821. Removing just the gate from the trained network cost 0.04048, with a domain interval crossing zero. Training a fresh model without the gate saved 0.04867 over the full network. The advantage of using private examples does not establish an advantage from transferring the learned interaction.

[Perfect selection among 135 histories](results/ENVELOPE.md) could save nothing over Base on whole queries or when choosing anew for each of the three windows. Even selecting after seeing each individual answer gave at most 0.73829% charged savings. Normalizing those answer-dependent maxima to a proper forecast erased the gain. This rules out selection alone among these trajectories under the registered comparison.

The [factorial intervention](results/BINDING.md) crossed four ways of using past examples with four histories of width weights. Holding the original width history fixed preserved 0.84285 of the 0.94136 bits per byte gained by keeping the correct pairings. The difference between binding benefits with and without the gate was +0.69289 in the final 100 bytes. Yet on correctly paired examples, the gate itself saved only 0.00747 in that window. The difference could reverse with one domain omitted, both with weights updating normally and with the original weight history fixed. The gate makes the network more sensitive to corrupted memory. The study found little reliable late benefit from the gate on intact memory. Two of 12 required comparisons failed.

We then asked [how much perfect confidence correction could recover](results/CALIBRATION.md). This post hoc oracle used every answer to fit a separate map per destination and path, subject to preserving the order of forecast probabilities and keeping ties together. Free choice among all eight corrected Set panels could save at most **0.002412%** of the charge. All of that opportunity disappeared when weather was omitted. Even correcting both sides left Kernel ahead of Set by 0.07562 bits per byte, with a descriptive 95% domain interval of [0.01382, 0.13742] in Kernel’s favor. This in-sample bound covers a fixed monotone remapping of each existing trajectory. It leaves changes to the representation or private learning process open.

A useful next question is whether earlier experience can guide the construction of new private predictors where existing ones make repeated errors. A direct test should track the resulting predictors on later observations, compare them with equally expensive local search and remove the ability to compose new predictors. Beating replay only before its first update is insufficient.

[Reproduction and cost accounting](REPRODUCE.md) · [Registered decision](SCREEN.md) · [Primary evidence](results/summary.json) · [Research ledger](../CONTINUE_RESEARCH.md)
