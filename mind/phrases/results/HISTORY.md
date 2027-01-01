# Separating additional observations from prior confidence

The [registered intervention](../HISTORY.md) replays the same nine queries as the [primary study](RESULTS.md). Each row g adds historical segments from the other homes. Each column h sets the strength of their prior evidence. The diagonal of the original grid reproduces all 36 original paths and 108 prefix costs exactly. Positive changes here mean **higher cost**, reversing the sign of the primary savings.

Scores give equal weight to raw loss per byte at 25, 100 and 200 bytes. On each diagonal step the observation effect averages both changes in g at fixed h. The confidence effect averages both changes in h at fixed g. Together they reconstruct the cost change at every destination. Omission ranges remove each destination in turn. There is one deterministic trajectory per condition and home, with no seed-level inference.

## Distinct historical profiles

Profiles match only when all eligible historical segment losses agree exactly. The sensitivity grid assigns each profile one unit of initial mass split evenly across its members before applying historical evidence. Identical historical prices need not imply identical future forecasts.

| Destination | g1 | g2 | g3 | g4 |
| --- | ---: | ---: | ---: | ---: |
| Speech | 13 | 13 | 13 | 13 |
| ECG | 13 | 13 | 13 | 13 |
| EEG | 13 | 13 | 13 | 13 |
| Weather | 13 | 13 | 13 | 13 |
| Microscopy | 13 | 13 | 13 | 13 |
| Astronomy | 13 | 13 | 13 | 13 |
| Seismogram | 13 | 13 | 13 | 13 |
| Satellite | 13 | 13 | 13 | 13 |
| Multilingual | 13 | 13 | 13 | 13 |

## Original mass per mask

Across three steps the mean cost changed by +0.0321672 bits per byte. Additional observations contributed +0.0044626 and confidence contributed +0.0277046. The dominance criterion was **met**. It requires a positive total increase, a confidence contribution greater than half the increase and a positive confidence effect after every single omission.

Mean loss in bits per byte, with the mean effective number of masks in parentheses. The effective count is the reciprocal of the sum of squared prior weights.

| Sample | h1 | h2 | h3 | h4 |
| --- | ---: | ---: | ---: | ---: |
| g1 | 7.0332863 (25.65) | 7.0323736 (5.28) | 7.0441452 (3.05) | 7.0562710 (2.59) |
| g2 | 7.0344987 (23.57) | 7.0352182 (4.36) | 7.0479078 (2.72) | 7.0601843 (2.41) |
| g3 | 7.0340997 (19.83) | 7.0371709 (3.53) | 7.0519618 (2.42) | 7.0659556 (2.24) |
| g4 | 7.0331421 (19.08) | 7.0361627 (3.40) | 7.0513254 (2.37) | 7.0654535 (2.19) |

### Means and leave-one-home ranges

| Step | Observations | Confidence | Total change |
| --- | ---: | ---: | ---: |
| 1 → 2 | +0.0020285 [+0.0008544, +0.0026576] | -0.0000966 [-0.0036733, +0.0028490] | +0.0019320 [-0.0023789, +0.0054115] |
| 2 → 3 | +0.0030034 [+0.0013737, +0.0035800] | +0.0137402 [+0.0097219, +0.0160816] | +0.0167436 [+0.0126226, +0.0196616] |
| 3 → 4 | -0.0005693 [-0.0007364, -0.0001328] | +0.0140609 [+0.0101517, +0.0158773] | +0.0134916 [+0.0094731, +0.0152367] |
| Sum | +0.0044626 [+0.0030666, +0.0055480] | +0.0277046 [+0.0162002, +0.0347075] | +0.0321672 [+0.0203634, +0.0402024] |

### Changes by destination

| Destination | Step | Observations | Confidence | Total change |
| --- | --- | ---: | ---: | ---: |
| Speech | 1 → 2 | -0.0016966 | -0.0236612 | -0.0253578 |
| Speech | 2 → 3 | -0.0008604 | -0.0042614 | -0.0051218 |
| Speech | 3 → 4 | +0.0000450 | -0.0003959 | -0.0003509 |
| Speech | Sum | -0.0025120 | -0.0283184 | -0.0308304 |
| ECG | 1 → 2 | +0.0044385 | +0.0121296 | +0.0165681 |
| ECG | 2 → 3 | -0.0005182 | +0.0172659 | +0.0167477 |
| ECG | 3 → 4 | -0.0040607 | +0.0170542 | +0.0129935 |
| ECG | Sum | -0.0001404 | +0.0464497 | +0.0463092 |
| EEG | 1 → 2 | -0.0030043 | -0.0228998 | -0.0259041 |
| EEG | 2 → 3 | -0.0012107 | -0.0045889 | -0.0057996 |
| EEG | 3 → 4 | -0.0000056 | -0.0004052 | -0.0004108 |
| EEG | Sum | -0.0042207 | -0.0278938 | -0.0321144 |
| Weather | 1 → 2 | -0.0010056 | -0.0228038 | -0.0238094 |
| Weather | 2 → 3 | -0.0016095 | -0.0049909 | -0.0066004 |
| Weather | 3 → 4 | +0.0000012 | -0.0004702 | -0.0004690 |
| Weather | Sum | -0.0026140 | -0.0282648 | -0.0308788 |
| Microscopy | 1 → 2 | +0.0027290 | +0.0285175 | +0.0312464 |
| Microscopy | 2 → 3 | +0.0038241 | +0.0458871 | +0.0497112 |
| Microscopy | 3 → 4 | +0.0003050 | +0.0453348 | +0.0456398 |
| Microscopy | Sum | +0.0068580 | +0.1197394 | +0.1265974 |
| Astronomy | 1 → 2 | -0.0029874 | -0.0165398 | -0.0195272 |
| Astronomy | 2 → 3 | +0.0002806 | +0.0028455 | +0.0031261 |
| Astronomy | 3 → 4 | +0.0007677 | +0.0068481 | +0.0076158 |
| Astronomy | Sum | -0.0019391 | -0.0068461 | -0.0087852 |
| Seismogram | 1 → 2 | -0.0012903 | -0.0004050 | -0.0016953 |
| Seismogram | 2 → 3 | +0.0160405 | +0.0252030 | +0.0412435 |
| Seismogram | 3 → 4 | +0.0007052 | +0.0355291 | +0.0362343 |
| Seismogram | Sum | +0.0154554 | +0.0603271 | +0.0757825 |
| Satellite | 1 → 2 | +0.0096523 | +0.0197955 | +0.0294479 |
| Satellite | 2 → 3 | +0.0038174 | +0.0121535 | +0.0159709 |
| Satellite | 3 → 4 | +0.0001762 | +0.0020836 | +0.0022599 |
| Satellite | Sum | +0.0136459 | +0.0340327 | +0.0476786 |
| Multilingual | 1 → 2 | +0.0114211 | +0.0249980 | +0.0364190 |
| Multilingual | 2 → 3 | +0.0072665 | +0.0341482 | +0.0414147 |
| Multilingual | 3 → 4 | -0.0030573 | +0.0209693 | +0.0179121 |
| Multilingual | Sum | +0.0156303 | +0.0801155 | +0.0957458 |

## Equal starting mass per profile

Across three steps the mean cost changed by +0.0408364 bits per byte. Additional observations contributed +0.0038472 and confidence contributed +0.0369893. The dominance criterion was **met**. It requires a positive total increase, a confidence contribution greater than half the increase and a positive confidence effect after every single omission.

Mean loss in bits per byte, with the mean effective number of masks in parentheses. The effective count is the reciprocal of the sum of squared prior weights.

| Sample | h1 | h2 | h3 | h4 |
| --- | ---: | ---: | ---: | ---: |
| g1 | 7.0260194 (12.09) | 7.0330603 (4.35) | 7.0464264 (2.97) | 7.0582243 (2.58) |
| g2 | 7.0262630 (10.54) | 7.0354668 (3.66) | 7.0497314 (2.67) | 7.0616157 (2.40) |
| g3 | 7.0262618 (9.05) | 7.0376990 (3.08) | 7.0537016 (2.39) | 7.0673815 (2.23) |
| g4 | 7.0255551 (8.84) | 7.0367979 (3.00) | 7.0530691 (2.34) | 7.0668558 (2.19) |

### Means and leave-one-home ranges

| Step | Observations | Confidence | Total change |
| --- | ---: | ---: | ---: |
| 1 → 2 | +0.0013251 [+0.0000614, +0.0018902] | +0.0081224 [+0.0044550, +0.0109408] | +0.0094475 [+0.0049489, +0.0126864] |
| 2 → 3 | +0.0031012 [+0.0014311, +0.0036284] | +0.0151336 [+0.0112524, +0.0173720] | +0.0182347 [+0.0144103, +0.0210004] |
| 3 → 4 | -0.0005791 [-0.0007491, -0.0001258] | +0.0137333 [+0.0102483, +0.0154864] | +0.0131542 [+0.0095542, +0.0148341] |
| Sum | +0.0038472 [+0.0023444, +0.0048291] | +0.0369893 [+0.0259557, +0.0437574] | +0.0408364 [+0.0299121, +0.0484287] |

### Changes by destination

| Destination | Step | Observations | Confidence | Total change |
| --- | --- | ---: | ---: | ---: |
| Speech | 1 → 2 | -0.0020391 | -0.0144252 | -0.0164643 |
| Speech | 2 → 3 | -0.0005583 | -0.0024645 | -0.0030228 |
| Speech | 3 → 4 | +0.0000324 | -0.0002656 | -0.0002332 |
| Speech | Sum | -0.0025650 | -0.0171553 | -0.0197203 |
| ECG | 1 → 2 | +0.0030179 | +0.0129753 | +0.0159933 |
| ECG | 2 → 3 | -0.0009837 | +0.0168130 | +0.0158293 |
| ECG | 3 → 4 | -0.0042052 | +0.0169986 | +0.0127934 |
| ECG | Sum | -0.0021709 | +0.0467869 | +0.0446160 |
| EEG | 1 → 2 | -0.0031959 | -0.0132261 | -0.0164220 |
| EEG | 2 → 3 | -0.0008023 | -0.0023931 | -0.0031953 |
| EEG | 3 → 4 | -0.0000101 | -0.0002741 | -0.0002842 |
| EEG | Sum | -0.0040082 | -0.0158932 | -0.0199015 |
| Weather | 1 → 2 | -0.0020350 | -0.0136397 | -0.0156747 |
| Weather | 2 → 3 | -0.0011168 | -0.0027738 | -0.0038906 |
| Weather | 3 → 4 | +0.0000144 | -0.0002912 | -0.0002768 |
| Weather | Sum | -0.0031374 | -0.0167047 | -0.0198421 |
| Microscopy | 1 → 2 | -0.0000150 | +0.0374612 | +0.0374463 |
| Microscopy | 2 → 3 | +0.0026474 | +0.0461831 | +0.0488306 |
| Microscopy | 3 → 4 | +0.0003408 | +0.0416135 | +0.0419544 |
| Microscopy | Sum | +0.0029733 | +0.1252579 | +0.1282312 |
| Astronomy | 1 → 2 | -0.0030352 | -0.0074910 | -0.0105262 |
| Astronomy | 2 → 3 | +0.0007011 | +0.0044164 | +0.0051176 |
| Astronomy | 3 → 4 | +0.0007812 | +0.0069256 | +0.0077069 |
| Astronomy | Sum | -0.0015528 | +0.0038510 | +0.0022982 |
| Seismogram | 1 → 2 | -0.0015059 | +0.0085577 | +0.0070517 |
| Seismogram | 2 → 3 | +0.0164615 | +0.0274902 | +0.0439517 |
| Seismogram | 3 → 4 | +0.0007090 | +0.0357075 | +0.0364165 |
| Seismogram | Sum | +0.0156646 | +0.0717554 | +0.0874200 |
| Satellite | 1 → 2 | +0.0092996 | +0.0288876 | +0.0381873 |
| Satellite | 2 → 3 | +0.0040723 | +0.0132692 | +0.0173415 |
| Satellite | 3 → 4 | +0.0001797 | +0.0021296 | +0.0023093 |
| Satellite | Sum | +0.0135516 | +0.0442865 | +0.0578381 |
| Multilingual | 1 → 2 | +0.0114344 | +0.0340014 | +0.0454358 |
| Multilingual | 2 → 3 | +0.0074890 | +0.0356617 | +0.0431506 |
| Multilingual | 3 → 4 | -0.0030541 | +0.0210560 | +0.0180019 |
| Multilingual | Sum | +0.0158693 | +0.0907190 | +0.1065883 |

## Verification and cost

The intervention reused 72 historical segment price vectors and recomputed 921,600 dictionary ticks and 14,400 suffix ticks. All 576 individual query paths matched the primary bank by digest and prefix costs. Repricing these used 921,600 wire forecasts. The two grids used 288 paths, 29,491,200 posterior entries and 460,800 mixture forecasts. No new native steps were used.

The run used 5.927 CPU seconds and 5.932 elapsed seconds including the primary archive check. The [receipt](history.json) records the files, prefix costs, digests and diagnostics in grid, destination, g, h order. Run `python3 -m phrases.history` from `mind` for an offline check. Fresh replay requires the original verified home streams and a separate checkout with both secondary result files absent. This exploratory decomposition does not change the implementation decision.
