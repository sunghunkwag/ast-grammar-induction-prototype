# Pool old observations or keep the historical fits separate?

The pooled advantage **failed** the [registered sensitivity test](../POOL.md). This explanatory control was specified after the original results and uses the same queries.

Each pair of historical segments supplies a separate frozen event predictor. At each round a fresh recipient starts with equal weight on every acquired pair. It updates these weights using previous wire losses and rounds the mixture at each tick. The original rule combines historical counts before estimating a single law. Both receive exactly the same training observations. The ensemble can use four times the inference and table storage at round four.

## Round-four savings from merging counts

Positive values favor pooling, in raw bits per byte. Ranges omit each destination once. Wins are strict over all 2,520 orders. The criterion requires positive savings for every objective on the original order and the order average including all omissions.

| Objective | Original | Omission range | Average | Omission range | Wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | -0.011015 | [-0.013250, -0.007438] | -0.009165 | [-0.010311, -0.007749] | 48 |
| 200 bytes | -0.009881 | [-0.014429, -0.002652] | -0.014419 | [-0.016364, -0.010555] | 24 |
| Last 100 | -0.008349 | [-0.013579, +0.000378] | -0.021349 | [-0.024542, -0.014560] | 48 |

## Growth of the separate ensemble

Savings compare adjacent rounds. Positive counts three strict gains. Sustained also requires each to be at least as large as its predecessor. Endpoint counts orders with lower final than initial loss. See [pooled growth](ORDER.md) for the matched comparison.

| Objective | Order | R1 → R2 | R2 → R3 | R3 → R4 | Positive | Sustained | Endpoint |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix mean | Original | +0.014920 | -0.000638 | -0.000297 | — | — | — |
| Prefix mean | Average | +0.018418 | +0.007460 | +0.004241 | 1,756 | 71 | 2,520 |
| 200 bytes | Original | +0.014276 | -0.001077 | -0.001655 | — | — | — |
| 200 bytes | Average | +0.023906 | +0.010086 | +0.006032 | 1,543 | 109 | 2,520 |
| Last 100 | Original | +0.012227 | +0.000527 | -0.000592 | — | — | — |
| Last 100 | Average | +0.028623 | +0.012590 | +0.007937 | 1,327 | 77 | 2,490 |

All 252 pair paths reproduced their digests and costs. Across 763 partial partitions per destination the largest absolute prefix difference between ideal likelihood averaging and the actual rounded mixture was 0.02647730 bits. The counts use exact integer comparisons of the saved rounded-path prices. The schedules share observations and have no interpretation as independent trials.

Production used 23.16 CPU seconds in 23.22 elapsed seconds, including input verification, 6,451,200 individual width predictions and 10,987,200 ensemble predictions, with repeated partial partitions computed once. [Receipt and omissions](pool.json) · [Prices](pool.npz) · [Code](../pool.py)
