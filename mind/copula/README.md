# Can one domain teach another how values follow each other?

**The recipient benefited from its own history. The imported rule added zero charged savings across 144 visits.** The [home experiment](results/RESULTS.md) covered 16 paired seeds on nine familiar domains. Even allowing a free decision after each complete query, the foreign rule never improved the cheapest available path. A forward selector using only earlier support also never chose it. The [registered 2% gate](SCREEN.md) rules out native development for this family. No newcomer, confirmation or sealed panel was opened.

![Loss as historical evidence grows and paired differences during each query](results/curve.png)

## What transferred

A raw value can be large in one stream and typical in another. We tested whether the *relative* positions of successive values were more portable. The recipient reads groups of two to 17 bits in both significance orders. For each of these 32 representations it estimates the frequency of each value from past complete groups. A common value spans a wider interval of ranks than a rare one. Each completed group is assigned the interval it occupied under the distribution in force before its disclosure.

An eight-by-eight table describes how often a rank in one interval follows a rank in another. [Training](../judge/copula.py) balances the row and column totals so that knowing nothing about the previous rank leaves the private value distribution intact. Only the tables travel. At every tick, the predictor sums the mass of compatible completions and combines the 32 forecasts using evidence from earlier bits. The independent judge records the price before the new bit can update the prediction history.

For a historical panel the foreign fit saw one 128-byte segment from each of eight other homes. The local fit saw eight segments of that size from the recipient. Each paired seed used the same input and native controls across interventions. Seeds eight apart share a panel, so 16 seeds give eight different historical fits per home. None of the intervals measures uncertainty over unseen domains.

## What helped

The table shows raw bits saved per byte by the transferred rule in successive windows. Positive numbers favor transfer. The last column gives descriptive paired 95% intervals over eight panels for the final window.

| Comparator | First 25 | Next 75 | Last 100 | Last 100 interval |
| --- | ---: | ---: | ---: | ---: |
| Same foreign table with uniform recipient frequencies | +1.49570 | +1.57779 | +1.29493 | [+1.24832, +1.34154] |
| Private frequencies alone | −0.00586 | +0.00436 | −0.01212 | [−0.03283, +0.00860] |
| Foreign table with shuffled rows | −0.00964 | +0.00128 | −0.01078 | [−0.02384, +0.00228] |
| Dependence learned from scratch online | −0.17421 | −0.33720 | −0.42026 | [−0.44098, −0.39954] |
| Dependence trained on equal local history | −0.33181 | −0.33659 | −0.41167 | [−0.43238, −0.39095] |

The [private history intervention](results/WARM.md) carried over just the value histogram from the 200 earlier support bytes, keeping the preceding rank, group clock and mixture weights reset. This reduced the foreign rule’s loss by 0.321351 bits per byte. The control with no dependence table saved 0.313481. The difference was +0.075728 in the first 25 bytes, −0.013036 in the next 75 and +0.006584 in the last 100. Over the whole query it was **+0.007870** with panel interval [−0.000274, +0.016014]. Excluding microscopy reversed the sign to −0.014711. With support, the local fit still beat transfer by 0.354359 bits per byte. All four required contrasts failed the robustness test.

## Does more history teach a better rule?

The mean of the 25, 100 and 200-byte loss rates went from 6.088516 to 6.101386 to 6.098091 to 6.096408 bits per byte. Each round added 256 bytes per donor while the effective count used for smoothing stayed fixed. Allowing the effective count to grow changed each mean by less than 0.00009. The effect of confidence was much smaller here than in the [displacement experiment](../displacement/results/CONFIDENCE.md).

Of [2,520 possible orders](results/ORDER.md), 1,260 improved the endpoint, 312 improved at every transition and only 25 produced three positive nonshrinking gains. None can replace the original sequence. On average the final fit cost 0.003173 bits per byte more over the full query than retaining just the newest pair of fragments. This measures the value of keeping old evidence on the same queries. Forgetting of previously acquired capabilities remains untested.

## Can a better optimizer fix this representation?

The [hindsight calculation](results/DIAGNOSTIC.md) let each query choose its own fixed balanced tables, width and order. A feasible solution saved 0.121600% and an upper bound on ideal savings was 0.143605%. Both include free fallback. Without the multilingual query the upper bound fell to 0.022496%.

The [follow-up allowing rounding](results/WIRE.md) increased the conservative ceiling to **0.592496%**, at most 0.666594% after any single omission. It permits a one-unit error at both member and Bayesian mixture outputs. Exact integer products verified the mixture condition at 129,600 decisions. Even a perfect fit within those constraints could not reach 2% here. Changing the private state, the context used for dependence or the way a table changes within a query would require a new test.

[Protocol](SCREEN.md) · [All 157 paths and uncertainty](results/RESULTS.md) · [Costs and reproduction](REPRODUCE.md) · [Research ledger](../CONTINUE_RESEARCH.md)
