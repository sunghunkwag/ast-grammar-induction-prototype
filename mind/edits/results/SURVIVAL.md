# Did an accepted edit still help one block later?

Every proposal counted here has time for both validation and a subsequent test on the query. A proposed child normally has to beat its parent over the next 128 disclosed bits. Compare every accepted child with the same parent on the following 128 bits or the final 64 bits. The two paths retain all earlier observations. Positive values mean the child cost less. Ties count as neither wins nor losses.

Validation bits sum the gains of all proposed actions including losses. Next bits sum gains only after adoption. The percentage divides wins by acceptances. The last column divides next bits by the number of tested width ticks and multiplies by eight. These totals include overlapping views of the same bits, with prices rounded to 2⁻²⁰ bits. They measure the edit locally. The [primary comparisons](RESULTS.md) price the actual Bayesian mixture.

## Proposals across methods

The first seven methods use one copy per home. The six panel-dependent methods use one copy of each of eight panels per home. For Exhaustive the proposal column counts the best action from each eight-way competition in the same validation block. Its performance on the subsequent block measures selection optimism. Unchecked accepts every proposal, even after losses.

| Group | Proposed | Validated | Positive | Accepted | Won again | Tied | Won % | Validation bits | Next bits | Next b/B |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Local | 717 | 717 | 430 | 430 | 302 | 0 | 70.23% | +991.698 | +1052.106 | +0.153279 |
| Replay | 782 | 782 | 428 | 428 | 279 | 0 | 65.19% | +956.005 | +1108.331 | +0.163182 |
| Greedy | 758 | 758 | 429 | 429 | 277 | 0 | 64.57% | +974.668 | +1185.625 | +0.173134 |
| Fixed | 859 | 859 | 418 | 418 | 278 | 0 | 66.51% | +805.788 | +1040.612 | +0.157478 |
| Random | 824 | 824 | 423 | 423 | 273 | 0 | 64.54% | +730.663 | +992.742 | +0.147729 |
| Root | 0 | 0 | 0 | 0 | 0 | 0 | — | +0.000 | +0.000 | — |
| Exhaustive | 511 | 511 | 432 | 432 | 255 | 0 | 59.03% | +2152.936 | +846.785 | +0.122509 |
| Edit | 6,114 | 6,114 | 3,425 | 3,425 | 2,364 | 0 | 69.02% | +7184.873 | +8639.139 | +0.158481 |
| Shuffle | 6,205 | 6,205 | 3,415 | 3,415 | 2,382 | 0 | 69.75% | +6863.099 | +8746.233 | +0.160753 |
| Shallow | 1,845 | 1,845 | 1,152 | 1,152 | 801 | 0 | 69.53% | +4224.668 | +4441.415 | +0.240962 |
| Direct | 6,615 | 6,615 | 3,362 | 3,362 | 2,265 | 0 | 67.37% | +6667.756 | +8674.174 | +0.162901 |
| Unchecked | 3,456 | 3,456 | 2,058 | 3,456 | 2,108 | 0 | 61.00% | +6480.253 | +7243.656 | +0.130998 |
| No bin | 6,981 | 6,981 | 3,352 | 3,352 | 2,125 | 0 | 63.39% | +4730.019 | +6244.417 | +0.117412 |

## Paired Edit by operation and resulting depth

| Group | Proposed | Validated | Positive | Accepted | Won again | Tied | Won % | Validation bits | Next bits | Next b/B |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 · Refine | 1,231 | 1,231 | 865 | 865 | 623 | 0 | 72.02% | +4321.544 | +4252.909 | +0.307291 |
| 1 · Predict error | 614 | 614 | 287 | 287 | 178 | 0 | 62.02% | -96.875 | +188.506 | +0.041051 |
| 1 · Both | 1,845 | 1,845 | 1,152 | 1,152 | 801 | 0 | 69.53% | +4224.668 | +4441.415 | +0.240962 |
| 2 · Refine | 1,764 | 1,764 | 952 | 952 | 748 | 0 | 78.57% | +1909.864 | +2964.770 | +0.194743 |
| 2 · Predict error | 411 | 411 | 199 | 199 | 97 | 0 | 48.74% | -45.645 | -67.670 | -0.021253 |
| 2 · Both | 2,175 | 2,175 | 1,151 | 1,151 | 845 | 0 | 73.41% | +1864.219 | +2897.100 | +0.157383 |
| 3 · Refine | 1,790 | 1,790 | 980 | 980 | 650 | 0 | 66.33% | +1110.011 | +1319.327 | +0.085404 |
| 3 · Predict error | 304 | 304 | 142 | 142 | 68 | 0 | 47.89% | -14.025 | -18.702 | -0.008409 |
| 3 · Both | 2,094 | 2,094 | 1,122 | 1,122 | 718 | 0 | 63.99% | +1095.986 | +1300.625 | +0.073598 |

A deeper node follows earlier successes. Comparisons by depth therefore condition on different histories. Shallow removes further composition on the same streams and is the direct intervention.

## Paired Edit across destinations

| Group | Proposed | Validated | Positive | Accepted | Won again | Tied | Won % | Validation bits | Next bits | Next b/B |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | 863 | 863 | 384 | 384 | 197 | 0 | 51.30% | -35.202 | +171.898 | +0.028236 |
| ECG | 463 | 463 | 383 | 383 | 329 | 0 | 85.90% | +2396.392 | +1774.629 | +0.289972 |
| EEG | 413 | 413 | 384 | 384 | 381 | 0 | 99.22% | +2389.180 | +3734.324 | +0.607800 |
| Weather | 532 | 532 | 384 | 384 | 309 | 0 | 80.47% | +798.060 | +683.273 | +0.111355 |
| Microscopy | 686 | 686 | 382 | 382 | 237 | 0 | 62.04% | +1031.259 | +1228.159 | +0.200942 |
| Astronomy | 751 | 751 | 381 | 381 | 281 | 0 | 73.75% | +162.546 | +518.395 | +0.086055 |
| Seismogram | 1,004 | 1,004 | 359 | 359 | 161 | 0 | 44.85% | -523.469 | -67.336 | -0.011905 |
| Satellite | 728 | 728 | 384 | 384 | 215 | 0 | 55.99% | +82.057 | +255.039 | +0.041673 |
| Multilingual | 674 | 674 | 384 | 384 | 254 | 0 | 66.15% | +884.049 | +340.757 | +0.055752 |

## Chronological fits

One policy per home in each round. Every policy uses 256 additional historical bytes per donor relative to the preceding round.

| Group | Proposed | Validated | Positive | Accepted | Won again | Tied | Won % | Validation bits | Next bits | Next b/B |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 733 | 733 | 428 | 428 | 288 | 0 | 67.29% | +941.780 | +1028.394 | +0.151057 |
| 2 | 743 | 743 | 428 | 428 | 296 | 0 | 69.16% | +914.398 | +1064.443 | +0.156536 |
| 3 | 745 | 745 | 428 | 428 | 294 | 0 | 68.69% | +927.597 | +1060.129 | +0.155718 |
| 4 | 765 | 765 | 428 | 428 | 293 | 0 | 68.46% | +893.312 | +1029.024 | +0.150618 |

All figures come from the [primary archive](paths.npz). No additional raw observations or training. The [fixed comparison](../SCREEN.md) remains decisive.
