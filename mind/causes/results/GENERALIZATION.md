# Does a better historical objective improve transfer?

Mixture **missed the registered diagnostic criterion**. Relative to Stage it saved +0.019798 bits per byte on training, +0.024563 over the full query and +0.033681 over the last 100 query bytes. Against the matched local search it saved -0.002318 over the full query. The smallest gain over Stage after omitting any one destination was +0.009186.

The [diagnosis](../GENERALIZATION.md) requires positive historical savings, at least half that rate over 200 query bytes, positive late and matched local savings, and positive whole-query savings over Stage in all nine omissions. We apply these tests before rounding. This home analysis cannot change the primary opportunity decision, authorize native training or establish transfer to unseen domains.

All rates are in raw bits per byte. Lower loss is better. Positive savings favor the first method. Brackets show descriptive 95% Student intervals over eight paired panel means, each averaging nine destinations. Seeds 9–16 repeat the first eight panels. We count each panel once. Shared sources and reused evaluation fragments make these comparisons dependent.

## Historical objectives

Each destination excludes itself. The same eight foreign fragments train each method in a panel. Stage fits stop decisions backwards. Joint tries all 4,096 rules under the same objective. Mixture tries them under the actual online mixture objective. The width column averages losses across 32 individual widths. The mixture starts uniformly and updates its weights after each observation.

| Foreign fit | Individual widths | Online mixture |
| --- | ---: | ---: |
| Stage | 8.014632 | 5.397058 |
| Joint | 8.014606 | 5.396897 |
| Mixture | 8.019182 | 5.377261 |

| Historical savings | Individual widths | Online mixture |
| --- | ---: | ---: |
| Joint vs Stage | +0.000026 [-0.000022, +0.000075] | +0.000161 [-0.000270, +0.000592] |
| Mixture vs Stage | -0.004550 [-0.006583, -0.002516] | +0.019798 [+0.009874, +0.029722] |
| Mixture vs Joint | -0.004576 [-0.006600, -0.002553] | +0.019637 [+0.009807, +0.029467] |

## Evaluation with the online mixture

Each method predicts support and query separately from a fresh private state. Neither fragment chooses the rule. Never retains one cause. Threshold adds a cause at the first score of at least two. Local stage and Local mixture use eight historical fragments from the destination with the corresponding fitting method. The first 25 bytes also form the first disjoint window.

| Fragment | Method | First 25 | First 100 | All 200 | Bytes 26–100 | Bytes 101–200 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Support | Stage | 5.912945 | 5.355502 | 5.177631 | 5.169687 | 4.999760 |
| Support | Joint | 5.913348 | 5.355515 | 5.177631 | 5.169570 | 4.999747 |
| Support | Mixture | 5.922571 | 5.347830 | 5.159124 | 5.156249 | 4.970418 |
| Support | Local mixture | 5.937738 | 5.346231 | 5.161893 | 5.149062 | 4.977554 |
| Support | Never | 5.910954 | 5.353995 | 5.180901 | 5.168343 | 5.007807 |
| Support | Threshold | 5.932562 | 5.332375 | 5.140746 | 5.132313 | 4.949117 |
| Support | Local stage | 5.927606 | 5.347539 | 5.163433 | 5.154183 | 4.979327 |
| Query | Stage | 6.031413 | 5.600689 | 5.276128 | 5.457114 | 4.951567 |
| Query | Joint | 6.031512 | 5.600689 | 5.276128 | 5.457081 | 4.951567 |
| Query | Mixture | 6.030263 | 5.585244 | 5.251564 | 5.436904 | 4.917885 |
| Query | Local mixture | 6.031045 | 5.577933 | 5.249246 | 5.426896 | 4.920559 |
| Query | Never | 6.033451 | 5.605599 | 5.285126 | 5.462982 | 4.964652 |
| Query | Threshold | 6.026366 | 5.551551 | 5.220936 | 5.393280 | 4.890320 |
| Query | Local stage | 6.026638 | 5.578333 | 5.252228 | 5.428899 | 4.926123 |

## Paired savings and changes

Each count is out of 72 destination and panel pairs. Different 12-bit masks can lead to the same sequence of wire forecasts. Query path changes compare digests of all 1,600 predictions.

| Comparison | Support 200 | Query 200 | Last 100 of query | Changed rules | Changed query paths |
| --- | ---: | ---: | ---: | ---: | ---: |
| Joint vs Stage | +0.000000 [-0.000000, +0.000000] | -0.000000 [-0.000000, +0.000000] | +0.000000 [-0.000000, +0.000000] | 12 | 5 |
| Mixture vs Stage | +0.018507 [-0.000371, +0.037384] | +0.024563 [-0.011512, +0.060639] | +0.033681 [-0.012557, +0.079920] | 63 | 61 |
| Mixture vs Joint | +0.018507 [-0.000371, +0.037384] | +0.024563 [-0.011512, +0.060639] | +0.033681 [-0.012557, +0.079920] | 64 | 62 |
| Stage vs Never | +0.003271 [-0.003264, +0.009805] | +0.008998 [-0.008070, +0.026066] | +0.013086 [-0.007397, +0.033568] | 21 | 21 |
| Stage vs Threshold | -0.036885 [-0.043419, -0.030350] | -0.055192 [-0.072259, -0.038124] | -0.061246 [-0.081729, -0.040764] | 72 | 70 |
| Stage vs Local stage | -0.014198 [-0.020732, -0.007663] | -0.023900 [-0.040967, -0.006832] | -0.025444 [-0.045926, -0.004962] | 52 | 52 |
| Stage vs Local mixture | -0.015738 [-0.022273, -0.009204] | -0.026882 [-0.043949, -0.009814] | -0.031008 [-0.051490, -0.010525] | 72 | 71 |
| Joint vs Never | +0.003271 [-0.003264, +0.009805] | +0.008998 [-0.008070, +0.026066] | +0.013086 [-0.007397, +0.033568] | 22 | 22 |
| Joint vs Threshold | -0.036885 [-0.043419, -0.030350] | -0.055192 [-0.072260, -0.038124] | -0.061246 [-0.081729, -0.040764] | 72 | 70 |
| Joint vs Local stage | -0.014198 [-0.020732, -0.007663] | -0.023900 [-0.040967, -0.006832] | -0.025444 [-0.045926, -0.004962] | 53 | 53 |
| Joint vs Local mixture | -0.015738 [-0.022273, -0.009204] | -0.026882 [-0.043949, -0.009814] | -0.031008 [-0.051490, -0.010525] | 72 | 71 |
| Mixture vs Never | +0.021777 [+0.006476, +0.037079] | +0.033561 [+0.010424, +0.056699] | +0.046767 [+0.016165, +0.077369] | 63 | 62 |
| Mixture vs Threshold | -0.018378 [-0.033679, -0.003077] | -0.030629 [-0.053766, -0.007491] | -0.027565 [-0.058167, +0.003037] | 72 | 59 |
| Mixture vs Local stage | +0.004309 [-0.010992, +0.019610] | +0.000664 [-0.022474, +0.023801] | +0.008238 [-0.022364, +0.038839] | 68 | 64 |
| Mixture vs Local mixture | +0.002769 [-0.012532, +0.018070] | -0.002318 [-0.025456, +0.020819] | +0.002674 [-0.027928, +0.033275] | 72 | 72 |
| Local mixture vs Local stage | +0.001541 [+0.001541, +0.001541] | +0.002982 [+0.002982, +0.002982] | +0.005564 [+0.005564, +0.005564] | 72 | 72 |

## Savings by destination

The first table compares Mixture with Stage under the online mixture objective. The last column drops that destination from the whole-query comparison.

| Destination | History | Support | Query | Last 100 of query | Query omitting destination |
| --- | ---: | ---: | ---: | ---: | ---: |
| Speech | +0.020075 | +0.010362 | -0.004655 | -0.003913 | +0.028216 |
| ECG | +0.022275 | +0.028847 | +0.055883 | +0.063940 | +0.020648 |
| EEG | +0.024355 | +0.087231 | +0.025550 | +0.024101 | +0.024440 |
| Weather | +0.020412 | -0.002245 | -0.002687 | +0.000465 | +0.027970 |
| Microscopy | +0.024033 | -0.002747 | +0.147583 | +0.216100 | +0.009186 |
| Astronomy | +0.013508 | +0.011021 | +0.016205 | +0.027836 | +0.025608 |
| Seismogram | +0.017767 | -0.015805 | -0.022085 | -0.012939 | +0.030394 |
| Satellite | +0.017171 | +0.054178 | +0.004797 | -0.016560 | +0.027034 |
| Multilingual | +0.018585 | -0.004282 | +0.000480 | +0.004103 | +0.027574 |

Other whole-query savings separate joint optimization from the change of objective and compare Mixture with all four controls.

| Destination | Joint vs Stage | Mixture vs Joint | vs Never | vs Threshold | vs Local stage | vs Local mixture |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | +0.000000 | -0.004655 | -0.006781 | -0.001112 | -0.006781 | +0.009270 |
| ECG | +0.000000 | +0.055883 | +0.076015 | -0.085043 | +0.090429 | +0.076016 |
| EEG | +0.000000 | +0.025550 | +0.025753 | -0.049169 | -0.007070 | +0.025753 |
| Weather | +0.000000 | -0.002687 | -0.005275 | +0.004214 | -0.005275 | -0.005275 |
| Microscopy | +0.000000 | +0.147583 | +0.183613 | -0.098967 | -0.098967 | -0.098967 |
| Astronomy | +0.000000 | +0.016205 | +0.029807 | -0.006462 | +0.029807 | -0.006462 |
| Seismogram | +0.000000 | -0.022085 | -0.022085 | -0.022086 | +0.006251 | -0.002583 |
| Satellite | +0.000000 | +0.004797 | +0.007725 | -0.014115 | -0.015702 | -0.015701 |
| Multilingual | -0.000000 | +0.000480 | +0.013281 | -0.002917 | +0.013281 | -0.002914 |

The [primary growth rounds](RESULTS.md) gave adjacent savings of -0.000674, +0.000000, +0.000000 bits per byte in the equally weighted mean of three prefix rates. They used progressively more history. The fits here all use eight fragments and cannot establish improvement over generations.

## Additional computation

The secondary calculation took 211.36 CPU seconds and 64.35 elapsed seconds. The compressed archive uses 78,065 bytes. The final invocation reused 0 fragment checkpoints. CPU includes reused measurements and elapsed time covers the final invocation. The [primary study](RESULTS.md) accounts separately for native training, restart checks, original searches and growth rounds. No native steps are added here. Reporting and offline verification are separate.

Each fragment uses five schedules at 32 widths. Each forecast has four latent configurations and one grid price. Each distinct vector of schedules incurs 32 terms and one price per bit for the mask search. Counts sum distinct vectors within each fragment.

| Data | Bits | Forecasts and grid prices each | Configurations | Masks | Vectors | Search terms | Search prices |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Training | 73,728 | 11,796,480 | 47,185,920 | 294,912 | 38,934 | 1,275,789,312 | 39,868,416 |
| Evaluation | 28,800 | 4,608,000 | 18,432,000 | 73,728 | 9,712 | 497,254,400 | 15,539,200 |

Separate from search, repricing four fitted rules on eight panels and 18 evaluation fragments generated 576 paths, 29,491,200 mixture terms and 921,600 wire prices. All 90 sets of residual bins and all five schedules per width were checked against the primary archive. The retrospective winners on all 18 fragments only check the primary search. Each transferred rule carries twelve bits.

[Receipt](objectives.json) · [Price certificate](objectives.npz) · [Generator](../contrast.py)
