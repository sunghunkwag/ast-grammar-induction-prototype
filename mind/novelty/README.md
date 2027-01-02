# Can experience elsewhere teach the timing of new and returning values?

**Returns caused 84.6% of the loss gap against private online learning** when both methods used the same width chosen on earlier observations. In the [primary test](results/RESULTS.md), letting the recipient combine all widths still produced zero additional savings across 144 visits. Earlier observations never selected the foreign rule over the existing alternatives. The [registered decision](SCREEN.md) is to omit this family at the 2% threshold. This was an exploratory home experiment. No new native learner, newcomer trial, confirmation or sealed test qualified.

![Prediction loss over four historical rounds and paired differences in three windows](results/curve.png)

## A private dictionary with a shared rule

The recipient reads groups of two through 17 bits in parallel. At the start of each group it asks whether a value is new, an immediate repeat, another recent return, an older repeated value or an older value seen just once. It assigns probability only to events that are possible. The [fitted tables](../judge/novelty.py) use a short history of first appearances, the last event and how often distinct values recur. Within each event the recipient allocates probability using its own history of bit changes. Every earlier bit constrains the possible completions. A group can update the dictionary only after its last bit has been scored.

Only the four branch probabilities in each of 32 contexts per width cross domains. Each foreign fit trained on one historical 128-byte segment from each of eight other domains. The local control trained on eight segments of that size from the same domain. Every recipient began each fragment with empty private memory. The 16 paired seeds reuse eight historical panels. The intervals below are descriptive paired 95% t intervals over those panels, which share nine familiar queries.

## Did a learned event law help?

Positive numbers give raw bits per byte saved by the foreign rule against each alternative. Private online learning and historical local training beat it in every window in all 16 seed means.

| Alternative | First 25 | Next 75 | Last 100 | Last 100 interval |
| --- | ---: | ---: | ---: | ---: |
| Private bit model without event conditioning | −0.07722 | +0.26621 | +0.29399 | [+0.25047, +0.33750] |
| Online events from scratch | −0.11799 | −0.12900 | −0.34086 | [−0.38437, −0.29734] |
| Historical local events | −0.21513 | −0.26535 | −0.33681 | [−0.38032, −0.29330] |
| Foreign table with contexts shuffled | +0.11855 | +0.25171 | +0.12237 | [+0.08616, +0.15857] |
| First-appearance branch learned privately | −0.01468 | +0.01048 | −0.09514 | [−0.11724, −0.07303] |
| Return branches learned privately | −0.11259 | −0.10074 | −0.22524 | [−0.24954, −0.20093] |

[Independent replay](results/EVENTS.md) held width fixed using the preceding support and priced 4,070 first appearances and 7,482 returns over 72 distinct home and panel pairs. These covered 99.9861% of query bits. First appearances cost an extra 0.032084 bits per complete byte against Online. Returns cost an extra 0.176082, or 84.6% of the combined deficit. Each contribution uses all complete bytes as its denominator. This diagnostic differs from the primary mixture, which updates its width weights throughout each query.

The [conditional timing test](results/TIMING.md) removed the effect of predicting the wrong number of events. Foreign probabilities saved 0.036965 bits per complete byte over assigning first appearances uniformly, with interval [+0.029064, +0.044865]. The corresponding saving on return decisions was 0.003066 [−0.004920, +0.011052]. Against Local the return branches lost 0.143493 from count prediction and 0.087060 from assignment. Holding the observed decision contexts fixed makes this a retrospective diagnostic. Reordering actual values could change later contexts.

## What accumulated over four rounds?

The original sequence saved +0.004317, +0.000664 and −0.002012 bits per byte on the mean of the three prefix rates. The fourth fit retained eight times as much history as Local, with a proportional smoothing adjustment. It still cost 0.277381 more in the final 100 bytes. Across [all 2,520 schedules](results/ORDER.md), keeping the full history saved 0.020954 on average against retaining only the latest pair. Just 29 schedules produced three positive, nonshrinking gains.

A [separate ensemble](results/POOL.md) kept the historical pairs apart and combined predictions online. Its mean prefix loss improved from first to fourth round in every schedule. Only 71 sustained three gains. Its final loss averaged 0.009165 lower than pooling counts. The ensemble can use four times the prediction work and table storage. These comparisons assess retention of evidence on the same questions. They cannot establish equal-compute transfer or retention of earlier capabilities.

## Why an apparent 7.83% opportunity is misleading

The [capacity analysis](results/CAPACITY.md) allowed hindsight choices and free fallback. Knowing the correct event for each group gave a conservative 7.828262% ceiling including rounding. On narrow groups that can disclose much of the answer. Knowing just whether a value is new, retaining the foreign return law, gave at most 0.777582%.

Allowing any fixed probabilities for every combination of context and occupied leaves, with a separate fit and width per query, gave an ideal ceiling of 0.355822%. Allowing one unit of error for member and mixture outputs raised that bound to **0.969625%**, at most 1.090771% to six decimals after a single omission. This excludes improving only the fixed event table at this horizon under those tolerances. A different private representation or a law changing within a query would require new evidence.

[Protocol](SCREEN.md) · [All 167 trajectories](results/RESULTS.md) · [Costs and reproduction](REPRODUCE.md) · [Research ledger](../CONTINUE_RESEARCH.md)
