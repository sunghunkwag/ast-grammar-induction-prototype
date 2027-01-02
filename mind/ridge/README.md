# Can other domains teach a learner how to fit a regression?

**The foreign prior saved nothing beyond the existing choices in 144 home visits.** It helped briefly compared with fitting a setting online. By the second window the private learner had overtaken it. Even an ideal fixed selection of the registered settings faces a ceiling below 1.508% under the rounding assumptions. The implementation threshold is 2%.

[Initial registration](SCREEN.md) · [Pre-data decision](REPLAY.md) · [All 242 forecasts](results/RESULTS.md) · [Reproduction and costs](REPRODUCE.md)

## What the learner received

The [previous study](../partial/README.md) found that choosing between two context estimates left little room for improvement. Here a private regression learns several coefficients together. For instance, a past bit can change the effect of a bit already revealed in the current word. Each coefficient can have a different sign in a different stream. After every answer the recipient revises its coefficients and their uncertainty.

Eight other domains supplied 128 historical bytes each. Their prediction errors determined how strongly to regularize four groups of coefficients at each position. Seventeen choices were available. A table of 152 indices covers all positions in widths from two through 17 bits. Only those 152 bytes cross domains. The recipient fits each regression from scratch. A same-domain fit uses eight historical segments of identical total size.

Before scoring, we found that the private Uniform control already mixes all 17 settings independently at every position. A fixed choice can recover at most the log price of its initial weight plus rounding. That gives [less than 83.002 bits per visit](REPLAY.md). On the replay, the threshold required 133.095 bits per visit on average. We closed this family and **kept the next unscored pair reserved**. The exploratory replay reused the immediately preceding Partial fragments. It reproduced all 229 earlier forecast digests and prices on every visit.

The judge allowed free fallback to the best whole query forecast among 233 alternatives. Ridge improved none. Its mean gap to that retrospective choice was 130.55 bits per 200-byte query. Even the smallest gap was 4.78 bits. Ridge duplicated no complete Base path on any query. A separate decision based on preceding support selected it zero times. Support-selected Base cost 4.592759 bits per byte over 200 bytes. Ridge alone cost 5.212501. The comparison used matched native schedules and the original optimistic charge. The screen did not qualify a native transfer trial, a new development evaluation or either sealed panel.

![Four rounds of donor history and the effect of transfer in three query windows](results/curve.png)

## Who benefits, and when?

Positive numbers favor Ridge in raw bits saved per byte. The last column gives descriptive paired 95% Student intervals across eight historical panels. Seed pairs eight apart share their historical panel. All 16 seeds see the same nine familiar destinations.

| Comparison | First 25 | Next 75 | Last 100 | Last 100 interval |
| --- | ---: | ---: | ---: | ---: |
| Online selection from scratch | +0.08956 | −0.07777 | −0.07069 | [−0.08558, −0.05580] |
| Local history | −0.05810 | −0.00848 | +0.03950 | [+0.02460, +0.05439] |
| Private mixture of all settings | +0.04541 | −0.07967 | −0.08933 | [−0.10423, −0.07444] |
| Donors pooled across positions | −0.09922 | −0.04732 | −0.03154 | [−0.04882, −0.01426] |
| Ignore covariance in the update | +0.41243 | +0.18709 | +0.03791 | [+0.03213, +0.04368] |
| Remove current prefix | +0.35135 | +0.40544 | +0.52571 | [+0.50610, +0.54532] |
| Remove previous words | +0.24318 | +0.31548 | +0.31415 | [+0.30654, +0.32175] |

The late loss to Online and the private mixture survived dropping any one home. The late advantage over local history could reverse. The largest ablation losses came from removing information available to the recipient itself. Keeping the private features helped even though the transferred settings failed the main test.

## History and retention

Adding 256 bytes per donor each round gave chronological savings of **−0.01616, −0.01289, +0.01326** bits per byte on the mean of the three prefix rates. For [2,250 of 2,520 orders](results/ORDER.md), the final round beat the first. Only 79 had three strictly positive gains that never shrank. Reordering the same history supplies sensitivity information. It gives no independent replications.

[Historical retention](results/RETENTION.md) met its directional criterion. Versus keeping only the newest pair, accumulation saved 0.00712 bits per byte on the earliest donor segments and 0.00651 on the excluded home's first pair. Versus keeping only the first pair, it saved 0.00629 on the excluded home's latest pair. Both excluded-home fold intervals included zero. The folds overlap. This measures retention of an estimated prior on historical segments. It cannot establish lifelong learning on unfamiliar domains.

## Why changing settings is unlikely to suffice

At the width selected on support, [first appearances](results/EVENTS.md) accounted for 0.01728 bits of savings per complete byte compared with equal initial precisions. Returns cost 0.02222 more than Online and 0.02447 more than Local. This event test failed. The [post hoc comparison](results/POOLING.md) asked whether pooling positions required experience from elsewhere. At those same widths, pooling improved foreign training by 0.04890 bits per byte and local training by 0.08731. Pooled foreign history cost 0.02486 more than pooled local history. The descriptive interval across homes was wide and included zero. Averaging all widths equally also gave no consistent transfer advantage.

We asked how much a better selector could possibly recover from the same 17 regression histories. The [upper bounds](results/CAPACITY.md) grant the answers, best width and free fallback. They allow a code unit of final rounding error. Fixed settings gave at most 0.01519% charged savings on this replay. Replacing every setting after bytes 25 and 100 raised the limit to 0.02965%. A new setting after seeing every answer reached a ceiling of 2.35044%.

![Charged savings ceiling versus the number of changes allowed at each width](results/switches.png)

The [switching calculation](results/SWITCHES.md) allows changes anywhere. Restricting each query and width to 488 switches still leaves the ceiling below 2%. **At least one query would require at least 489 switches within a width** to keep the target possible. With one domain omitted, the necessary count ranged from 371 to 612. These are changes since the previous prediction at the same position. Charging the registered description of the hindsight choices left zero incremental savings. That extra coding test does not charge a causal learner for deriving choices privately.

The bound applies only to selection among unchanged regression histories. It leaves room to learn a representation that alters the updates themselves. All measurements here are exploratory. [Independent checks](REPRODUCE.md) included 72 historical segments, all 18 recipient fragments, exact likelihood products and native checkpoint recovery.
