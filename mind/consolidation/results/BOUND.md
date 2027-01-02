# Do the delayed writes help on returns?

**0.996761%** is the ceiling on additional charged savings when the analyst can select a different mask trajectory for each group with the answers in hand. Even this relaxation stays below 2%. This diagnostic cannot qualify a learner. Only the [primary screen](RESULTS.md) governs eligibility.

## Where did the effect occur?

The fitted rule **missed** the registered return criterion. It requires at least 0.01 bit saved per observed return tick against each of immediate writes, unconditional delay and local fitting, with strictly positive savings after every omission of two homes. Return means either dormant identity won. Stay means the active profile won, including an initially empty active profile. Fresh means a new profile won. These labels use the completed group's outcome. They were unavailable to the forecasts.

Values are raw bits saved by the foreign rule per tick against the indicated control. Delay accepts every pending update, Positive accepts favorable credit, Never discards every pending update and Local fits the same rule on matched destination history. Sum losses before width mixing, pooling all corresponding observations over 32 widths once per seed and averaging over all 16 seeds. Tick counts show the inventory for one seed. The widths overlap on the same raw bits. The comparisons are descriptive. A dash means no observations.

| Assignment | Ticks | Immediate | Delay | Positive | Never | Local |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Stay | 201,278 | +0.006426 | +0.000490 | +0.002273 | +0.024890 | -0.000572 |
| Return | 130,039 | -0.012822 | -0.001506 | +0.003057 | +0.026212 | +0.001486 |
| Fresh | 122,769 | +0.049046 | +0.004661 | -0.006294 | -0.055919 | -0.017327 |
| Initial | 5,040 | +0.000000 | +0.000000 | +0.000000 | +0.000000 | +0.000000 |
| Partial | 1,674 | +0.010629 | +0.000090 | +0.002592 | +0.004813 | -0.008647 |

### Sensitivity to deleting two destinations

Each range spans the 36 possible pairs, without refitting the historical rules. Only omissions with observations are included in that row's range.

| Assignment | Pairs with ticks | Immediate | Delay | Positive | Never | Local |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Stay | 36 | [+0.005641, +0.007507] | [+0.000181, +0.000747] | [+0.001330, +0.003218] | [+0.016660, +0.031182] | [-0.001627, +0.000721] |
| Return | 36 | [-0.014229, -0.011185] | [-0.001825, -0.001059] | [+0.002454, +0.003835] | [+0.019926, +0.033122] | [-0.000954, +0.002921] |
| Fresh | 36 | [+0.047286, +0.051022] | [+0.003496, +0.005576] | [-0.007735, -0.004918] | [-0.060644, -0.049906] | [-0.024286, -0.004790] |
| Initial | 36 | [+0.000000, +0.000000] | [+0.000000, +0.000000] | [+0.000000, +0.000000] | [+0.000000, +0.000000] | [+0.000000, +0.000000] |
| Partial | 36 | [+0.005789, +0.014870] | [-0.002661, +0.001996] | [+0.000566, +0.005606] | [-0.009785, +0.012903] | [-0.013340, -0.001841] |

### Raw savings by destination

| Destination and assignment | Ticks | Immediate | Delay | Positive | Never | Local |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech, stay | 20,983 | +0.008076 | +0.000622 | +0.002717 | +0.010831 | +0.000622 |
| Speech, return | 13,653 | -0.010902 | -0.001829 | +0.002684 | +0.015668 | -0.001829 |
| Speech, fresh | 15,818 | +0.049565 | +0.005668 | -0.005278 | -0.050354 | +0.005668 |
| Speech, initial | 560 | +0.000000 | +0.000000 | +0.000000 | +0.000000 | +0.000000 |
| Speech, partial | 186 | +0.020453 | -0.000169 | +0.000010 | -0.011558 | -0.000169 |
| ECG, stay | 24,592 | +0.004759 | +0.000873 | +0.003489 | +0.040045 | +0.000873 |
| ECG, return | 15,248 | -0.017573 | -0.003711 | -0.000449 | +0.045293 | -0.003711 |
| ECG, fresh | 10,614 | +0.053811 | +0.011559 | +0.000973 | -0.057897 | +0.011559 |
| ECG, initial | 560 | +0.000000 | +0.000000 | +0.000000 | +0.000000 | +0.000000 |
| ECG, partial | 186 | +0.005460 | -0.008352 | +0.007748 | +0.033204 | -0.008352 |
| EEG, stay | 28,041 | +0.006097 | +0.001794 | +0.003600 | +0.023868 | +0.001794 |
| EEG, return | 13,436 | -0.013635 | -0.002192 | +0.001218 | +0.043882 | -0.002192 |
| EEG, fresh | 8,977 | +0.042856 | +0.009897 | +0.001676 | -0.079730 | +0.009897 |
| EEG, initial | 560 | +0.000000 | +0.000000 | +0.000000 | +0.000000 | +0.000000 |
| EEG, partial | 186 | +0.029423 | +0.012656 | -0.001895 | -0.013411 | +0.012656 |
| Weather, stay | 29,734 | +0.002465 | +0.000020 | +0.000714 | +0.032771 | +0.000020 |
| Weather, return | 14,030 | -0.007823 | -0.000505 | +0.004802 | +0.050625 | -0.000505 |
| Weather, fresh | 6,690 | +0.025713 | +0.003029 | -0.006669 | -0.120223 | +0.003029 |
| Weather, initial | 560 | +0.000000 | +0.000000 | +0.000000 | +0.000000 | +0.000000 |
| Weather, partial | 186 | -0.001732 | -0.004547 | +0.011576 | -0.002440 | -0.004547 |
| Microscopy, stay | 20,313 | +0.004925 | -0.000730 | +0.007535 | +0.069901 | -0.000730 |
| Microscopy, return | 17,023 | -0.017968 | -0.002100 | +0.004917 | +0.038977 | -0.002100 |
| Microscopy, fresh | 13,118 | +0.052421 | +0.003857 | -0.007138 | -0.049802 | +0.003857 |
| Microscopy, initial | 560 | +0.000000 | +0.000000 | +0.000000 | +0.000000 | +0.000000 |
| Microscopy, partial | 186 | -0.006313 | -0.004808 | +0.006494 | +0.078604 | -0.004808 |
| Astronomy, stay | 22,399 | +0.007095 | +0.000632 | +0.002017 | +0.028948 | -0.002095 |
| Astronomy, return | 13,276 | -0.007216 | -0.001143 | +0.005194 | +0.003333 | +0.003866 |
| Astronomy, fresh | 14,779 | +0.047388 | +0.002705 | -0.006922 | -0.051954 | -0.011735 |
| Astronomy, initial | 560 | +0.000000 | +0.000000 | +0.000000 | +0.000000 | +0.000000 |
| Astronomy, partial | 186 | -0.002116 | -0.000475 | +0.007517 | -0.011994 | -0.031344 |
| Seismogram, stay | 14,812 | +0.012241 | -0.000068 | +0.003060 | +0.006233 | +0.006233 |
| Seismogram, return | 15,343 | -0.010788 | -0.001036 | +0.003038 | +0.000337 | +0.000337 |
| Seismogram, fresh | 20,299 | +0.054519 | +0.004504 | -0.009316 | -0.040523 | -0.040523 |
| Seismogram, initial | 560 | +0.000000 | +0.000000 | +0.000000 | +0.000000 | +0.000000 |
| Seismogram, partial | 186 | +0.025716 | +0.006786 | -0.013941 | -0.033593 | -0.033593 |
| Satellite, stay | 20,066 | +0.007350 | +0.000155 | -0.002550 | +0.002155 | -0.009036 |
| Satellite, return | 14,406 | -0.015228 | -0.000233 | +0.004745 | +0.021272 | +0.007337 |
| Satellite, fresh | 15,982 | +0.050546 | +0.001745 | -0.009907 | -0.049897 | -0.038197 |
| Satellite, initial | 560 | +0.000000 | +0.000000 | +0.000000 | +0.000000 | +0.000000 |
| Satellite, partial | 186 | +0.024279 | -0.001705 | +0.007791 | +0.001600 | -0.010570 |
| Multilingual, stay | 20,338 | +0.008605 | +0.000581 | +0.000005 | -0.002450 | -0.002450 |
| Multilingual, return | 13,624 | -0.012556 | -0.000559 | +0.001198 | +0.013568 | +0.013568 |
| Multilingual, fresh | 16,492 | +0.048928 | +0.002477 | -0.007679 | -0.054138 | -0.054138 |
| Multilingual, initial | 560 | +0.000000 | +0.000000 | +0.000000 | +0.000000 | +0.000000 |
| Multilingual, partial | 186 | +0.000491 | +0.001428 | -0.001971 | +0.002905 | +0.002905 |

## Answer-aware savings with free fallback

Keep the lowest full-query cost among columns 0–106 on each visit. Savings use the original pooled charge. The first row chooses a whole trajectory and width per query. The next two choose the cheapest group at every width and take the best width or mix all 32 optimized paths with equal initial weights. The last row bounds Bayesian mixtures with arbitrary initial weights over fixed schedules. All four waive search, specification and additional evaluation costs.

| Analyst choice | Savings | Drop one destination | Without weather |
| --- | ---: | ---: | ---: |
| Best mask and width | 0.007303% | [0.000000%, 0.008245%] | 0.008183% |
| Group choices, best width | 0.990059% | [0.300349%, 1.117772%] | 1.109272% |
| Group choices, uniform mixture | 0.958084% | [0.273561%, 1.081672%] | 1.073446% |
| Arbitrary starting weights, ceiling | 0.996761% | [0.306052%, 1.125338%] | 1.116780% |

### Prices before fallback

Loss in bits per query with the first minimizing width in parentheses. Distinct counts the different mask indices used at the best schedule width, including the first group. A tie selects the smallest mask. The allowance is an integer number of bits for a one-unit output tolerance.

| Destination | Best mask | Best schedule | Distinct | Uniform mixture | Allowance | Ceiling if omitted |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | 1114.724 (16) | 1038.894 (16) | 54 | 1043.894 | 1 | 1.125338% |
| ECG | 724.937 (16) | 672.072 (16) | 30 | 677.072 | 1 | 1.115293% |
| EEG | 896.116 (16) | 809.875 (16) | 31 | 814.875 | 1 | 1.119730% |
| Weather | 858.386 (32) | 823.835 (32) | 8 | 828.835 | 1 | 1.116780% |
| Microscopy | 680.163 (8) | 601.069 (8) | 28 | 606.069 | 1 | 1.114597% |
| Astronomy | 1258.250 (8) | 1099.834 (8) | 53 | 1104.834 | 1 | 1.114468% |
| Seismogram | 1573.889 (32) | 1144.500 (2) | 14 | 1149.500 | 1 | 0.306052% |
| Satellite | 1184.670 (8) | 1025.649 (8) | 60 | 1030.649 | 1 | 1.010554% |
| Multilingual | 1402.147 (24) | 1104.100 (4) | 58 | 1109.100 | 1 | 0.940715% |

### Scope of the ceiling

The 256 trajectories each retain their own private counts and updates. Every group is taken intact from one trajectory, including the initial and any partial group. Choices never change later estimates. The sum of minimum group costs therefore attains the lowest possible single-width price under this relaxation. This leaves open changing the actual archive assignments or producing other count histories.

A Bayesian mixture likelihood is a weighted average of fixed trajectory likelihoods. At each tick let m be the lowest observed assigned code over all widths and masks. An output within one wire unit of the exact posterior prediction can increase the likelihood by at most (m+1)/m. Integer cross multiplication bounds the product over time. A further 0.001 bit covers tariff error. The bound assumes Bayesian updating after the initial choice of weights.

## Checks and cost

The [replay](../bound.py) recomputed each winning identity and credit cell from the chronological history of assignment vectors. All 2,304 mask paths and nine immediate paths matched the published prefix prices and hashes. Integer posterior products checked the immediate, never, delay, positive and optimized mixtures on every bit. The public audit checks aggregate prices, event counts, aliases, receipts and arithmetic. Rebuilding forecasts requires private streams.

The diagnostic took 66.84 CPU seconds and 31.91 elapsed seconds with 0 of nine query checkpoints reused. This includes input verification, primary audit, reconstruction, search and internal checks. Separate reporting and audit invocations are outside this timing.

| Work | Count |
| --- | ---: |
| Width ticks | 460,800 |
| Independent assignment checks | 44,100 |
| Mask width codes and schedule search prices each | 117,964,800 |
| Assignment prices including repeated masks | 9,676,800 |
| Mask, immediate and optimized mixture terms | 118,886,400 |
| Full-grid mask output prices | 3,686,400 |
| Mask and immediate output prices across prefixes | 6,013,800 |
| Group choices including initial and partial groups | 44,595 |
| Selected group replay prices | 460,800 |
| Exact posterior checks | 72,000 |
| Wire tariffs verified | 65,535 |

[Registration](../SCREEN.md) · [Receipt](bound.json) · [Aggregate prices and counts](bound.npz)
