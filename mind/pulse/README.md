# Can a shared sense of movement transfer to another domain?

**Pulse added 0% charged savings in 144 visits.** Both [registered tests](SCREEN.md) required 2%. The best complete foreign fit failed to improve even one visit over the 377 previous alternatives. A native trial was ineligible. The two fresh home pairs, development newcomers and sealed tests remain reserved.

The important limitation was the set of predictions available in each state. Even if the judge knew which of the two states to use for every block, these fitted probabilities could save **0%**. Giving each coordinate its own perfect state choice raised that upper bound to **0.949%**. Improving state inference alone cannot close the gap for these tables on this sample.

## What moved between domains

[Lift](../lift/README.md) found little room in static frequency estimates for four separate coordinates. Pulse tested a source of dependence. When several coordinates change together, changes elsewhere in the block or the next block may also be large.

The [external judge](../judge/pulse.py) fitted two distributions of movement at each coordinate and transitions between low and high movement. A historical proxy labeled only completed blocks. Only the normalized tables transferred. Each recipient began with empty history and filtered its own hidden state. As raw bits arrived, their likelihoods changed the relative weights of the two states. A separate [bitwise implementation](direct.py) checked every path against an independent reading of the same prefixes.

All nine domains and the query fragments had been examined before. The original 16 seeds repeat eight historical panels twice for the new paths. Each paired foreign fit and the historical Local control use 1,024 training bytes. The screen grants fitting, extra predictions and hindsight fallback for free. It cannot establish an equal-compute advantage.

## Where the gains disappeared

[Full results](results/RESULTS.md) give every path and control. Positive values below mean fewer bits per byte for Pulse. The final column gives a descriptive 95% Student interval across nine home means, with overlapping training histories.

| Comparison | First 25 bytes | Last 100 bytes | Full 200 bytes | Full interval |
|---|---:|---:|---:|---:|
| Replay from scratch | +0.22227 | −0.99782 | −0.71483 | [−1.10020, −0.32946] |
| Local history | −0.18529 | −0.28313 | −0.25085 | [−0.89937, +0.39766] |
| Blend of five private forecasts | −0.07290 | −1.10617 | −0.88674 | [−1.24039, −0.53309] |
| Shuffled donor transitions | +0.03321 | +0.03279 | +0.03226 | [−0.02492, +0.08944] |
| Independent coordinate states | +0.16716 | +0.09893 | +0.06441 | [−0.26168, +0.39050] |
| Reset state between blocks | +0.19512 | +0.17783 | +0.16961 | [−0.01963, +0.35884] |

Pulse beat Reset in nine homes and Shuffled in eight. The early advantage over private refitting was uncertain and reversed in every home by the last 100 bytes. The private blend already had a lower mean loss in the first 25 bytes. No earlier-support selection changed.

![Chronological loss worsens for two rounds and recovers only partly. Private replay leads in the last 100 bytes.](results/transfer.png)

## Does more experience help?

* [Acquisition](results/ORDER.md) changed 14,315, 13,835 and 13,507 of the 14,400 forecasts on consecutive rounds. Mean prefix loss rose from 6.20946 to 6.24497 to 6.24875, then fell to 6.23821 bits per byte. Only 40 of 2,520 orders had three positive nonshrinking gains. The registered order failed. Reordering the observations after inspection cannot rescue it.
* [Retention](results/RETENTION.md) improved on the early training segments and the early segments of excluded domains by 0.02755 and 0.00980 bits per byte relative to the latest pair. On later excluded segments, accumulation saved 0.00885 against freezing the first fit, but one-home omissions ranged from −0.00309 to +0.02241. The joint requirement failed.

## Why a repeat advantage was misleading

In the [registered event breakdown](results/DIAGNOSTIC.md), sharing a state instead of maintaining four independent states saved 0.42667 bits per byte on 247 repeat blocks and lost 0.07261 on 653 first appearances. On first appearances Pulse also lost 0.68317 to Replay and 0.19696 to Local.

A [post hoc check](results/PAIRING.md) compared each of 120 returning block identities with itself, giving equal weight to each of eight eligible homes. The extra benefit of sharing on the second appearance was **−0.00180 bits per byte** with a descriptive 95% interval of [−0.10721, +0.10361]. Comparing first to all its returns gave −0.00429. The positive pooled contrast is sensitive to which blocks get repeated. The data give little reason to use repeat status as a switch.

## Why a larger hindsight number does not qualify

Even choosing the better of Pulse and Independent after each bit gave zero charged gain. Expanding that choice to all 13 paths every four bits gave at most 0.83961%. Choosing after every bit raised the figure to 3.49413%.

The [attribution check](results/ATTRIBUTION.md) found **2.15487%** with the six private paths alone under the same answer access. Local brought the total to 2.95789%. Adding Pulse contributed 0.27858 percentage points. The two outcome maxima can sum to more than one. Normalizing them cost 3.09609 raw bits per byte for the full menu and left zero charged savings in every menu. This tests one causal normalization. The unnormalized calculation uses the answer, so it cannot establish that any of the apparent gain transfers.

[Complete-policy bounds](results/CAPACITY.md) · [Reproduction and costs](REPRODUCE.md) · [Continuing research](../CONTINUE_RESEARCH.md)
