# Can other coordinates predict an unfamiliar block?

Pulse missed the [registered test](../SCREEN.md) for lower first-appearance loss against Local, Replay and Shuffled with every home omission. The judge assigns each 16-bit raw block to a partition only after scoring all its mixed predictions. First appearances are relative to the current query. No membership signal or answer goes to the filter.

| Home | First blocks | Repeats | First vs Local | First vs Replay | First vs Shuffled |
| --- | ---: | ---: | ---: | ---: | ---: |
| Speech | 100 | 0 | +0.508411 | -0.919428 | +0.003552 |
| ECG | 79 | 21 | +0.555858 | -1.572846 | +0.013663 |
| EEG | 66 | 34 | +0.365676 | -1.163349 | +0.010146 |
| Weather | 52 | 48 | -0.961630 | -0.020783 | +0.008549 |
| Microscopy | 53 | 47 | -1.642821 | -1.043161 | +0.228961 |
| Astronomy | 87 | 13 | -1.285449 | -0.967527 | +0.004308 |
| Seismogram | 99 | 1 | -0.072390 | -0.091516 | +0.005384 |
| Satellite | 68 | 32 | -0.116822 | -0.082730 | -0.006850 |
| Multilingual | 49 | 51 | +0.337028 | +0.042797 | +0.002264 |

The nine queries contain 653 first appearances and 247 repeats. Positive savings favor Pulse in bits per byte. Rows below pool all bytes in each partition over eight distinct panels. The omission range drops one destination at a time. Descriptive 95% Student intervals use the eight panel means. Histories and destinations overlap and the other eight seeds repeat these forecasts. The primary [adaptation report](RESULTS.md) also gives home intervals.

| Control | Partition | Saved | Panel 95% | Omit one | Changed tables | Changed forecasts |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Local | First | -0.1969616 | [-0.2247049, -0.1692182] | [-0.3245154, -0.0296499] | — | 72 |
| Local | Repeat | -0.3933232 | [-0.4347356, -0.3519107] | [-0.7028688, -0.1636320] | — | 72 |
| Replay | First | -0.6831707 | [-0.7109140, -0.6554273] | [-0.7888996, -0.5607240] | — | 72 |
| Replay | Repeat | -0.7985330 | [-0.8399454, -0.7571205] | [-0.9310432, -0.7035381] | — | 72 |
| Fixed | First | +0.0517669 | [+0.0240236, +0.0795103] | [-0.0128663, +0.1173365] | — | 72 |
| Fixed | Repeat | +0.5924285 | [+0.5510160, +0.6338409] | [+0.3852492, +0.7430466] | — | 72 |
| Scratch | First | -0.7023341 | [-0.7300774, -0.6745907] | [-0.8130124, -0.5765958] | — | 72 |
| Scratch | Repeat | -0.4468897 | [-0.4883021, -0.4054773] | [-0.7510196, -0.3138777] | — | 72 |
| Tied | First | -0.1634989 | [-0.1912423, -0.1357556] | [-0.2259274, -0.0433304] | — | 72 |
| Tied | Repeat | -0.0194684 | [-0.0608809, +0.0219440] | [-0.2157827, +0.1162516] | — | 72 |
| Level | First | -0.1613961 | [-0.1891395, -0.1336528] | [-0.3937122, +0.0307519] | — | 72 |
| Level | Repeat | -0.3278735 | [-0.3692859, -0.2864610] | [-0.7281007, -0.0729535] | — | 72 |
| Blend | First | -0.8533188 | [-0.8810622, -0.8255754] | [-0.9444878, -0.7551994] | — | 72 |
| Blend | Repeat | -0.9751009 | [-1.0165134, -0.9336885] | [-1.1788558, -0.8861297] | — | 72 |
| Shuffled | First | +0.0233332 | [+0.0188017, +0.0278647] | [+0.0051694, +0.0269103] | 72 | 72 |
| Shuffled | Repeat | +0.0558567 | [+0.0420892, +0.0696241] | [+0.0150998, +0.0673450] | 72 | 72 |
| Independent | First | -0.0726139 | [-0.1014321, -0.0437957] | [-0.1560471, -0.0136798] | 0 | 72 |
| Independent | Repeat | +0.4266682 | [+0.3958280, +0.4575085] | [+0.2620448, +0.5610046] | 0 | 72 |
| Reset | First | +0.1110013 | [+0.1005703, +0.1214323] | [+0.0542435, +0.1289912] | 72 | 72 |
| Reset | Repeat | +0.3245438 | [+0.2991030, +0.3499846] | [+0.2032707, +0.3730257] | 72 | 72 |
| Pooled | First | +0.1199404 | [+0.0951659, +0.1447148] | [+0.0406479, +0.1669254] | 72 | 72 |
| Pooled | Repeat | +0.6902904 | [+0.6695410, +0.7110397] | [+0.5415281, +0.8404970] | 72 | 72 |
| Shared | First | -0.0421722 | [-0.0667320, -0.0176124] | [-0.0926969, +0.0527931] | 72 | 72 |
| Shared | Repeat | +0.0423933 | [+0.0198867, +0.0648998] | [-0.0611034, +0.1548759] | 72 | 72 |

Counts compare 72 paired visits. Changed tables count parameter edits in the five interventions. Independent changes filtering while retaining the same parameters. Changed forecasts count entire mixed paths differing at least once on the query. The two event rows use the same path counts. Shuffled replaces adjacent transitions by an even-then-odd reordering and can preserve some serial dependence. Reset removes all across-block state memory after the common first prior. Independent breaks cross-coordinate evidence sharing while retaining the state process per coordinate.

## How much could perfect state inference buy?

Each shared column grants the more favorable state after each block. The separate columns choose a state independently for each coordinate. Both use the full prefix mass for any final partial symbol. A weighted average cannot exceed its largest term. For each query the judge picks the best of 135 foreign fits and three widths and allows free fallback to the best of 377 previous paths. The percentages are upper bounds on charged savings. These comparisons use answers and cannot qualify a learner.

| Omitted | Shared ideal | Shared wire | Separate ideal | Separate wire |
| --- | ---: | ---: | ---: | ---: |
| None | 0.00000000% | 0.00000000% | 0.93863823% | 0.94864239% |
| Speech | 0.00000000% | 0.00000000% | 1.06270954% | 1.07403606% |
| ECG | 0.00000000% | 0.00000000% | 1.05269488% | 1.06391467% |
| EEG | 0.00000000% | 0.00000000% | 1.05447365% | 1.06571240% |
| Weather | 0.00000000% | 0.00000000% | 1.05223507% | 1.06344995% |
| Microscopy | 0.00000000% | 0.00000000% | 1.05008191% | 1.06127384% |
| Astronomy | 0.00000000% | 0.00000000% | 0.83478150% | 0.84228498% |
| Seismogram | 0.00000000% | 0.00000000% | 0.71031758% | 0.71788152% |
| Satellite | 0.00000000% | 0.00000000% | 0.57337806% | 0.58089150% |
| Multilingual | 0.00000000% | 0.00000000% | 1.05372408% | 1.06495484% |

The width mixture uses Bayesian updating over entire issued paths. Its unrounded likelihood cannot exceed the best component likelihood. At least one compatible symbol on each branch has probability at least 1/64 before prefix conditioning, so nearest rounding inflates the realized probability by at most 2049/2048 per stage. Wire grants that factor twice per bit. Both calculations use whole-bit price floors and another millionth of a bit per query. These bounds allow arbitrary state weights at block entry with the fixed emission tables. They exclude new emissions or arbitrary intra-block switches.

Two implementations each evaluated 3,645 width paths, including 527,310 started blocks. The event analysis rechecked 1,497,600 forecasts from private receipts. The [diagnostic receipt](diagnostic.json) records 2.976 CPU seconds and 3.057 elapsed seconds. Private observations are needed to reconstruct products and event labels. The public checks recombine losses, verify the bounds against observed prices and reconstruct the comparisons. Only the [primary screen](RESULTS.md) decides eligibility.
