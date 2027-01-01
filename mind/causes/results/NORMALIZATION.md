# What does a valid probability distribution cost?

The answer-aware path choice saved **3.705187%**. After normalization, the ideal full envelope can save **at most 0.248659%**, below 2% of the original charge. The nine single-home omissions give upper bounds from 0.000000% to 0.280983%. All comparisons retain free whole-query fallback and average the same 16 visits to each of nine homes. Each home supplies just one component bank.

## Lower bounds on cost in bits per byte

| Home | Best previous | Answer-aware | Minimum normalization cost | Minimum normalized loss |
| --- | ---: | ---: | ---: | ---: |
| Speech | 4.40423 | 3.00258 | 1.92000 | 4.92257 |
| ECG | 2.95808 | 2.28059 | 2.29500 | 4.57559 |
| EEG | 4.03765 | 2.79068 | 1.98000 | 4.77067 |
| Weather | 4.21719 | 2.74629 | 2.37000 | 5.11628 |
| Microscopy | 2.35217 | 2.01797 | 2.00500 | 4.02296 |
| Astronomy | 5.56246 | 4.46769 | 1.96500 | 6.43269 |
| Seismogram | 7.74201 | 5.64796 | 1.35000 | 6.99795 |
| Satellite | 5.95112 | 4.53111 | 1.70000 | 6.23110 |
| Multilingual | 6.66604 | 5.31913 | 1.58000 | 6.89913 |

## Why the price of an answer matters

At a given history let M(x) be the greatest probability assigned to byte x by any of the 608 trajectories. Picking after seeing x uses M(x). Those maxima across possible bytes need not sum to one. Their sum Z gives a valid conditional forecast M(x)/Z, at an extra cost of log₂ Z bits for every outcome. This achieves minimax regret on that block. A code guaranteeing less regret would have to exceed M(x)/Z for every x, impossible for a probability distribution.

We bounded Z from below by summing maxima over just 26 members. Each is an independent count of changes at a width of at least eight. A position occurs at most once in the block, so all eight probabilities are available before the first outcome. We issued them together, verified each price against the archive and multiplied assigned integer wire codes over every possible byte. Every member summed exactly to 2¹²⁸ in these units. The observed byte played no role in the sum.

The table rounds the log of the product of 200 lower normalizers down once per query. The loss floor deducts 0.001 bit per query for judge error, using the [tariff check](TIMESCALE.md). The receipt stores lower endpoints in units of 2⁻ᵇ with b given by bits. The upper endpoints are one unit larger, except at 128 bits where the stored values are exact. Integer products of both endpoints certify the floor publicly. Verifying the endpoints themselves needs the home data.

The calculation took 11.34 CPU and 11.36 elapsed seconds including private audit. It used 374,400 wire forecasts and grid prices, 46,800 binary probability trees, 11,980,800 leaf probabilities and 460,800 maxima. No learner was trained. The [registration](../NORMALIZATION.md) followed the clock results. This bound applies to the ideal normalized envelope. A causal model that exploits informative history can do better on average by accepting greater worst-case regret. The calculation gives no general impossibility result for transfer.

[Certificate](normalization.json) · [Code](../normalization.py) · [Tests](../../tests/test_causes_normalization.py)
