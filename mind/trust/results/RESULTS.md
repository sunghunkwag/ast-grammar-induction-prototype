# Learning when to trust transfer

**The development test failed.** 1 of 16 seeds met the three consecutive, positive, nonshrinking gain requirement. The minimum was 12. The six target streams are exposed development data. No independent exam claim follows.

The [registered decision](../PLAN.md) uses the average raw bits per byte at 25, 100 and 200 fresh bytes, averaged over six targets per seed. Lower is better. Positive savings favor the later generation. Intervals are paired 95% Student intervals conditional on these streams. The per-kind estimates are descriptive.

| Transition | Joint savings | Wins | Transfer alone | Additional progress |
| --- | ---: | ---: | ---: | ---: |
| 1->2 | +0.02939 [-0.00154, +0.06033] | 13/16 | +0.02885 [-0.00438, +0.06207] | +0.00054 [-0.00523, +0.00632] |
| 2->3 | +0.02554 [-0.01494, +0.06601] | 12/16 | +0.03010 [-0.01129, +0.07149] | -0.00456 [-0.01278, +0.00365] |
| 3->4 | +0.01482 [-0.01901, +0.04865] | 7/16 | +0.01816 [-0.01755, +0.05388] | -0.00334 [-0.01012, +0.00343] |
| 1->4 | +0.06975 [+0.01721, +0.12228] | 14/16 | +0.07711 [+0.02233, +0.13189] | -0.00736 [-0.01729, +0.00257] |

## Joint adaptation

| Generation | 25 bytes | 100 bytes | 200 bytes | Learning cost | Mean weight on transfer | Steps per birth |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 7.41823 | 7.07233 | 7.02453 | 7.17170 | 0.497 | 641,024 |
| 2 | 7.40771 | 7.03274 | 6.98646 | 7.14230 | 0.509 | 1,230,848 |
| 3 | 7.39665 | 6.99827 | 6.95538 | 7.11676 | 0.535 | 1,820,672 |
| 4 | 7.39517 | 6.97892 | 6.93175 | 7.10195 | 0.539 | 2,410,496 |

## Matched comparison at 200 bytes

Positive differences favor the joint rule. The matched charge includes two predictors, 12 weights and all allocated steps. The last column estimates each head in isolation using its own required paths and coefficient count, with donor charges split among six targets. A cold deployment discards all donor work. Replay spends all prior steps on disclosed target data.

| Generation | Arm | Raw | Matched | Control minus joint | Standalone |
| --- | --- | ---: | ---: | ---: | ---: |
| 1 | joint | 7.02453 | 24.35343 | — | 50.23593 |
| 1 | errors | 7.02507 | 24.35398 | +0.00055 [-0.00043, +0.00152] | 47.03648 |
| 1 | disagreement | 7.03489 | 24.36379 | +0.01036 [+0.00403, +0.01669] | 46.64629 |
| 1 | intercept | 7.03612 | 24.36502 | +0.01159 [+0.00496, +0.01822] | 45.84752 |
| 1 | fresh | 7.02933 | 24.35824 | +0.00480 [+0.00185, +0.00776] | 35.83699 |
| 1 | frozen | 7.02820 | 24.35710 | +0.00367 [-0.00004, +0.00738] | 50.23960 |
| 1 | half | 7.04701 | 24.37591 | +0.02248 [+0.00784, +0.03711] | 33.93466 |
| 1 | transfer | 7.10422 | 24.43313 | +0.07969 [+0.05933, +0.10005] | 26.30992 |
| 1 | cold | 7.15109 | 24.47999 | +0.12656 [+0.06755, +0.18557] | 14.83304 |
| 1 | solo | 7.14899 | 24.47790 | +0.12447 [+0.02882, +0.22011] | 14.85345 |
| 1 | solo_blend | 6.92453 | 24.25343 | -0.10000 [-0.17994, -0.02006] | 24.25343 |
| 2 | joint | 6.98646 | 24.36037 | — | 76.12537 |
| 2 | errors | 6.98639 | 24.36030 | -0.00007 [-0.00122, +0.00108] | 71.00530 |
| 2 | disagreement | 7.00027 | 24.37418 | +0.01381 [+0.00724, +0.02038] | 70.37918 |
| 2 | intercept | 7.00165 | 24.37556 | +0.01519 [+0.00818, +0.02221] | 69.10056 |
| 2 | fresh | 6.99091 | 24.36482 | +0.00445 [+0.00150, +0.00740] | 47.32232 |
| 2 | frozen | 6.99140 | 24.36531 | +0.00494 [+0.00139, +0.00849] | 76.13031 |
| 2 | half | 7.01462 | 24.38852 | +0.02816 [+0.01157, +0.04475] | 45.42602 |
| 2 | transfer | 7.06516 | 24.43907 | +0.07870 [+0.05643, +0.10097] | 37.79461 |
| 2 | cold | 7.15109 | 24.52499 | +0.16463 [+0.09806, +0.23120] | 14.83304 |
| 2 | solo | 7.11512 | 24.48902 | +0.12866 [+0.03498, +0.22233] | 14.84207 |
| 2 | solo_blend | 6.89967 | 24.27358 | -0.08679 [-0.16025, -0.01332] | 24.27358 |
| 3 | joint | 6.95538 | 24.37428 | — | 102.02178 |
| 3 | errors | 6.95558 | 24.37449 | +0.00020 [-0.00060, +0.00101] | 94.98199 |
| 3 | disagreement | 6.97108 | 24.38999 | +0.01570 [+0.00824, +0.02317] | 94.11749 |
| 3 | intercept | 6.97292 | 24.39182 | +0.01754 [+0.00987, +0.02521] | 92.35932 |
| 3 | fresh | 6.95962 | 24.37853 | +0.00424 [+0.00135, +0.00713] | 58.81478 |
| 3 | frozen | 6.96016 | 24.37906 | +0.00478 [+0.00138, +0.00819] | 102.02656 |
| 3 | half | 6.98684 | 24.40574 | +0.03146 [+0.01343, +0.04949] | 56.92199 |
| 3 | transfer | 7.02809 | 24.44700 | +0.07272 [+0.05155, +0.09388] | 49.28130 |
| 3 | cold | 7.15109 | 24.56999 | +0.19571 [+0.12412, +0.26730] | 14.83304 |
| 3 | solo | 7.08423 | 24.50314 | +0.12886 [+0.02835, +0.22936] | 14.83368 |
| 3 | solo_blend | 6.87856 | 24.29747 | -0.07681 [-0.16459, +0.01096] | 24.29747 |
| 4 | joint | 6.93175 | 24.39566 | — | 127.92566 |
| 4 | errors | 6.93207 | 24.39598 | +0.00032 [-0.00050, +0.00114] | 118.96598 |
| 4 | disagreement | 6.94806 | 24.41197 | +0.01631 [+0.00938, +0.02324] | 117.86197 |
| 4 | intercept | 6.94956 | 24.41347 | +0.01780 [+0.01083, +0.02478] | 115.62347 |
| 4 | fresh | 6.93530 | 24.39921 | +0.00355 [+0.00015, +0.00694] | 70.31421 |
| 4 | frozen | 6.93802 | 24.40192 | +0.00626 [+0.00260, +0.00992] | 127.93192 |
| 4 | half | 6.96710 | 24.43101 | +0.03534 [+0.01586, +0.05483] | 68.42601 |
| 4 | transfer | 6.99708 | 24.46098 | +0.06532 [+0.04797, +0.08268] | 60.77403 |
| 4 | cold | 7.15109 | 24.61499 | +0.21933 [+0.14179, +0.29687] | 14.83304 |
| 4 | solo | 7.04597 | 24.50988 | +0.11422 [+0.01845, +0.20999] | 14.81793 |
| 4 | solo_blend | 6.86013 | 24.32403 | -0.07163 [-0.16349, +0.02024] | 24.32403 |

## Generation 4 differences by kind

| Kind | Transfer minus joint | Solo minus joint | Solo blend minus joint |
| --- | ---: | ---: | ---: |
| source_code | +0.08847 [+0.05558, +0.12137] | +0.42346 [+0.31346, +0.53346] | +0.20473 [+0.10050, +0.30896] |
| machine_code | +0.17657 [+0.12167, +0.23147] | +0.04850 [-0.04089, +0.13788] | -0.00991 [-0.10095, +0.08113] |
| migration | +0.01357 [+0.00504, +0.02211] | +0.27257 [+0.08021, +0.46492] | -0.03678 [-0.21259, +0.13903] |
| employment | +0.01572 [-0.00503, +0.03647] | +0.15572 [+0.06524, +0.24619] | +0.06661 [-0.02095, +0.15417] |
| aviation | +0.06576 [+0.02735, +0.10417] | -0.68198 [-0.99354, -0.37042] | -1.01083 [-1.31167, -0.70998] |
| sonar | +0.03185 [+0.01299, +0.05071] | +0.46705 [+0.39081, +0.54329] | +0.35641 [+0.29059, +0.42224] |

## Home comparison with the perfect selector

Only the first home pass uses the observations in the [feasibility screen](screen.json). Use the same original common tariff here to isolate the forecast change. The real program costs in the target comparison remain separate.

| Generation | Transfer minus joint | Reduction at original tariff |
| --- | ---: | ---: |
| 1 | +0.10723 [+0.08262, +0.13184] | +0.86796% |
| 2 | +0.14827 [+0.12307, +0.17346] | +1.21975% |
| 3 | +0.14637 [+0.11886, +0.17389] | +1.20361% |
| 4 | +0.14853 [+0.11547, +0.18159] | +1.22370% |

## Measured work

| Shared execution | Neuron steps | Paired ticks | CPU seconds | Sum of job seconds |
| --- | ---: | ---: | ---: | ---: |
| home | 37,748,736 | 1,179,648 | 91.48 | 117.50 |
| target | 19,660,800 | 614,400 | 78.19 | 102.85 |
| solo | 585,891,840 | 18,309,120 | 170.23 | 199.50 |
| total | 643,301,376 | 20,103,168 | 339.89 | 419.85 |

Each tick includes both networks, their speculative updates, both hiring passes and six trust calculations including discarded updates. Shared donor training and common predictions are counted once. The solo comparison spends the entire historical budget per target. Timing includes native workers and scoring. Four jobs overlap. Calibration, reporting, benchmark, checkpoint I/O and restoration are separate. Earlier prefixes match sample counts, with less cumulative replay compute than at 200 bytes.

[Decisions and paired intervals](summary.json) · [All target observations](targets.csv) · [Forecast hashes](traces.csv) · [Donor visits](donors.csv) · [Checkpoints and weights](states.csv) · [Work receipts](work.csv)
