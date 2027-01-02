# Can a learned gap rule track a shifted repeat?

**The filter recognized controlled shifts. The transferred rule was less effective than a fixed rule.** Across nine familiar domains and 16 paired seeds, Align added **0% charged savings** over 319 alternatives. No visit improved. The [registered screen](SCREEN.md) required at least 2% before a prospective test on fresh observations. We omitted this family. Both remaining fresh pairs and the development and sealed panels stayed untouched.

The most informative failure came from separating two decisions. The rule learned which gap probabilities gave a cheap immediate forecast from a fixed starting state. When it also determined how the filter remembered the observation, it made later predictions worse.

## How the filter learned

Each recipient had to predict a stream of raw bits. It tracked matches at 48 possible distances into its own past. A new observation could continue a match, insert a bit, or skip one reference bit. The filter combined the probabilities of these alternatives and used the revealed outcome to update their weights. Every 16 bits it initialized a new alignment from the preceding observations.

For each of 72 historical segments the external judge compared 20 gap rules from the same pre-update state at every eligible tick. It recorded losses after each answer arrived, giving 1,382,400 action evaluations over 69,120 ticks. It learned which action minimized cumulative cost in each of 16 contexts describing recent matches and shifts. Only those action indices traveled. The reference bits, private match weights and observations stayed with each recipient.

## Natural sequences

These are [exploratory comparisons](results/RESULTS.md) on previously scored queries. The table gives raw rates over 200 bytes. Positive savings favor Align. The 95% Student intervals use nine paired home means. Eight historical panels each occur twice across the native seeds. Shared donors and repeated queries limit inference.

| Predictor | Bits per byte | Align savings | Home 95% interval |
|---|---:|---:|---:|
| Align | 6.61719 | — | — |
| Rigid copying with no gaps | 6.84379 | +0.22660 | [−0.10469, +0.55790] |
| One retained alignment state | 8.28226 | +1.66508 | [+1.17535, +2.15480] |
| Permuted reference positions | 6.61931 | +0.00212 | [−0.02432, +0.02857] |
| Fixed gap probabilities | 6.51526 | −0.10193 | [−0.17758, −0.02627] |
| Equal historical volume from the destination | 6.45159 | −0.16559 | [−0.34630, +0.01512] |
| Fit from scratch during replay | 6.49614 | −0.12104 | [−0.27436, +0.03228] |
| Private mixture of all 20 rules | 6.36948 | −0.24770 | [−0.40829, −0.08712] |
| Earlier distance kernel | 5.34946 | −1.26773 | [−1.58188, −0.95357] |

The private mixture beat Align over the full query in every home. Its mean advantage grew from 0.13548 bits per byte in the first 25 bytes to 0.26329 in the last 100. The unfavorable sign relative to both local fitting and scratch replay survived all single-home omissions, though their home intervals include zero. Permuting the reference positions left very little average difference. The gain over rigid copying alone gives weak evidence that the rule learned how to follow real shifts.

Selection on earlier support never chose Align. With [free selection using every answer](results/CAPACITY.md), changing policy among 135 foreign fits each 16-bit block gave **0%** extra savings over the original 312 paths. Choosing the highest probability of the observed outcome on every bit yielded only 0.28126%. Normalizing the two outcome maxima erased even this benefit. These limits concern the measured fits and observations.

![The original acquisition order, average over all orders and early and late comparisons against eight controls](results/transfer.png)

Aggregate prefix savings across four rounds were −0.02314, +0.02432 and −0.02416 bits per byte. Of [2,520 acquisition orders](results/ORDER.md), 1,350 improved their endpoints and only nine had three positive nonshrinking gains. The full 200-byte cost sustained gains in four orders and the last 100 in one. The paired and final fits missed the joint early and late requirement.

[Retention](results/RETENTION.md) passed on early donor and early excluded observations, saving 0.01740 and 0.04161 bits per byte respectively over keeping only the last pair. On late excluded observations, accumulation cost 0.01709 more than freezing the first fit. The loss remained under every omission. Both excluded-home intervals include zero.

## When a shift is guaranteed

The [controlled intervention](results/INTERVENTION.md) inserted or skipped one or three bits in constructed repetitions based on 1,152 historical prefixes. Against rigid copying, the final transferred fit saved **0.13228 bits per observed bit** on shifted continuations (home interval [+0.05902, +0.20554]). It lost 0.01652 on unchanged copies. Both insertions and skips benefited from allowing gaps under every single-home omission.

Fixed still beat the transferred fit by **0.31590 bits per observed bit** on shifted cases, with a home interval of [+0.23590, +0.39591] for its advantage. Additional experience failed the growth test. These transformations test a specific capability under favorable conditions. They provide no independent evidence of transfer.

## Which decision caused the loss?

After seeing the primary comparison, we [crossed the forecast and memory update rules](results/FEEDBACK.md) on the same natural queries. With fixed updates, using Align for the forecast saved 0.02350 bits per byte over Fixed. Using Align for the updates as well cost another 0.12543. Averaging each intervention under both settings of the other decision gave the following decomposition. Positive values here mean added cost.

| Contribution | Bits per byte | Home 95% interval |
|---|---:|---:|
| Changing the forecast | −0.00309 | [−0.04476, +0.03857] |
| Changing the update | +0.10502 | [+0.05827, +0.15177] |
| Total cost over Fixed | +0.10193 | [+0.02627, +0.17758] |

The update contribution was positive in every home and exceeded the absolute mean forecast contribution under each single-home omission. Replacing updates in opposite orders assigned different shares of the loss to later predictions. Beyond the next bit the two orders attributed 0.04982 and 0.10541 of the same 0.12543 bits per byte. The stronger claim that most damage persisted beyond the next bit failed. The analysis isolates effects within this computation. It cannot show that a different update would generalize.

[Reproduction and costs](REPRODUCE.md) include independent inference, bounded restart, exact prices, full search work and tests. The opportunity screen waived additional computation. No native equal-compute trial qualified.
