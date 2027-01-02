# Can a reversible representation transfer across domains?

**The transferred choice stopped changing by round two.** Every balanced subset containing at least four of eight historical panels picked the same final transformations, for every destination and width. A deterministic recipient getting only those choices, the same private starting state and the same inputs cannot improve three times. This held across all 2,520 training orders.

Lift saved **0% of the charged cost** across 144 paired visits. Even the best full-query choice among 135 foreign fits saved zero over the 364 earlier paths. Both [registered tests](SCREEN.md) required 2%. We omitted this family. This was an exploratory study on previously scored queries. Both fresh pairs and all development newcomers and sealed tests reserved for future work were left alone.

## What transferred

[Parse](../parse/README.md) could combine existing predictions at different lengths. Its best possible assignment of predictors every eight bits still left little room. Here the agent learned how to represent each raw block before estimating its probability.

The [external judge](../judge/lift.py) evaluated 36 reversible transformations at each of three symbol widths. Each transformation first separates two pairs of symbols into coarse values and details. A second operation can combine the two coarse values. Historical training selects one transformation per width by its prediction cost. Only these three choices travel. Each recipient keeps its own counts of coordinate values and changes.

A complete transformed block can contain information about bits still hidden. To forecast one bit the judge summed probability over all completions consistent with the disclosed prefix. Only completed blocks updated the counts. A [second implementation](direct.py) worked backward from the inverse transformations and received each bit after forecasting. Both matched, including partial blocks and a restart at byte 81.

## Adaptation and transfer

The [paired tables](results/RESULTS.md) include the 16 sandbox seeds, eight historical panels repeated twice and all nine destinations. Each panel draws one segment from each of eight other homes. Positive savings favor Lift. The descriptive Student intervals use nine paired home means, with overlapping donors and previously scored queries.

| Predictor | Bits per byte at 200 bytes | Lift savings | Home 95% interval |
|---|---:|---:|---:|
| Lift | 5.22729 | — | — |
| Original coordinates | 5.37301 | +0.14573 | [−0.08338, +0.37484] |
| Disrupt the second pairing | 5.26404 | +0.03675 | [−0.02980, +0.10330] |
| Remove the second stage | 5.25862 | +0.03134 | [−0.02073, +0.08340] |
| Remove coarse updates | 5.22729 | 0 | [0, 0] |
| Equal historical training on this home | 5.22771 | +0.00042 | [−0.02167, +0.02251] |
| Refit after each complete private block | 5.24148 | +0.01419 | [−0.03770, +0.06608] |
| Start with all 108 paths equally likely | 5.20812 | −0.01917 | [−0.05899, +0.02065] |
| Private blend | 5.20163 | −0.02566 | [−0.06091, +0.00959] |

Against refitting, Lift saved **0.10486 bits per byte in the first 25 bytes** in the mean, with gains in all nine homes and a descriptive interval of [+0.03636, +0.17335]. It saved 0.01039 in bytes 26–100 and cost 0.00562 more in bytes 101–200. The private blend was better by 0.03212 in the final window. Adding Lift to the support menu changed no choice. The best complete Base path cost 158.35 fewer bits per visit on average.

![Chronological loss stays flat while the average of all orders settles after two rounds. Early and late comparisons show the opening lead over private refitting disappears.](results/transfer.png)

The [second stage test](results/DIAGNOSTIC.md) passed. Relative to a single stage it reduced the sum of marginal entropies by 0.02160 bits per byte on training segments and 0.01389 on queries. The query loss reduction of 0.03134 survived every single-home omission, though the home interval includes zero. Refitting the shallow model gave the same aggregate differences. None of 216 paired width choices used the optional coarse update. All observed second-stage activity came from ordinary differencing. Removing coarse updates left every forecast unchanged.

## Why additional experience stopped helping

The chronological mean prefix loss stayed at 5.392935 bits per byte across four rounds. Only 270 of [2,520 orders](results/ORDER.md) improved that loss from first to last. Zero improved on all three transitions. The [retention comparisons](results/RETENTION.md) were exact ties. Accumulation failed both required improvements over the latest pair and satisfied only the weak requirement to match or beat the first pair.

The [post hoc stability test](results/STABILITY.md) checked all 255 nonempty subsets, including odd sizes. Each home had only one to three distinct mixed forecasts across the 135 registered foreign fits. Although the winner stopped changing, the runner-up still varied. Keeping two ranks would make four different joint descriptions possible in 1,660 orders. No forecast was made from those extra ranks. The prior bound below rules out solving this problem by using those ranks only as Bayesian starting weights.

## Where the 2% gate becomes unreachable

The judge optimistically allows free whole-query fallback and sees all answers in these diagnostics. Each limit applies to the specified information, updates and probability model.

| Class | Upper limit on charged savings |
|---|---:|
| [Fixed posterior mixture with arbitrary initial weights](results/DIAGNOSTIC.md) over 108 paths, nearest rounding | 0% |
| Change the weights every 16 ticks with continuous private histories | 0.26462% |
| Best static per-coordinate value or change histogram, chosen separately | 0.54068% |
| [Any static convex blend](ESTIMATION.md) of those coordinate distributions | 0.84790% |
| Empirical joint table knowing the exact blocks and their counts | 4.85814% |

The last three are ideal unrounded models with free incomplete tails. The convex bound uses exact integer certificates and allows a different fitted distribution on each query. It does not bound arbitrary temporal updates. Giving the judge a full joint histogram is particularly optimistic. **533 of 900** complete 16-bit blocks occurred only once within their query.

A separate [symmetry test](results/SYMMETRY.md) bounded models that treat permuted sequences equally. Ignoring both order and the names of raw blocks allowed **0%**. Ignoring order but allowing separate labels within each transformed prefix, with the same symmetry among siblings, allowed **0.67044%**. Keeping order observable left much looser bounds. This motivates testing whether temporal structure can help predict unseen values. None of the oracle results measures a learned gain.

[Reproduction and costs](REPRODUCE.md) · [Continuing research](../CONTINUE_RESEARCH.md)
