# Does a close second history help?

The local cue **missed** its registered criterion. Mixing saved **+0.0075064** bit per tick against the leader for close immature decisions and **+0.0210923** for close mature decisions. The immature saving must reach 0.001, exceed the mature saving and stay positive after every single omission.

The ceiling on charged savings from switching among the fixed paths was **0.7504075%**, below 2%. Neither diagnostic can establish transfer or change eligibility under the [primary screen](RESULTS.md).

## What changed on the very next group?

Of 44,100 complete updates to the greedy history, 43,812 had a distinct runner. We scored the 43,524 with a complete next group, covering 444,006 ticks. The other 288 had no complete follow-up. Each probe reused the same prefix for the leader, runner and posterior mixture, then discarded both alternatives. No probe changed a later decision.

Close means the runner had at least half the leader’s mass. Mature means the winning profile held at least five groups after the update. Positive rates favor the first named choice in bits saved per eligible tick. The foreign and local rules chose between the leader and the mixture at each greedy decision. Prices pool ticks across widths before mixing. Paired choices are averaged across 16 seeds. Counts include each width once, so observations overlap. A dash means no ticks.

| Decision | Groups | Ticks | Runner vs leader | Mix vs leader | Foreign vs leader | Foreign vs mix | Foreign vs local |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Far, immature | 11,232 | 197,185 | +0.0035884 | +0.0054913 | +0.0036576 | -0.0018337 | -0.0003601 |
| Far, mature | 25,174 | 152,216 | -0.0073076 | +0.0053502 | +0.0038479 | -0.0015023 | +0.0026904 |
| Close, immature | 4,977 | 75,585 | -0.0032290 | +0.0075064 | +0.0041647 | -0.0033417 | -0.0007670 |
| Close, mature | 2,141 | 19,020 | +0.0169389 | +0.0210923 | +0.0196602 | -0.0014321 | -0.0006660 |
| All | 43,524 | 444,006 | -0.0007357 | +0.0064543 | +0.0044947 | -0.0019596 | +0.0006033 |

### Prices in raw bits

Changed counts ticks whose wire code differed from the leader. Prices sum in integer units of 2⁻⁴⁹ bit before conversion.

| Decision | Leader | Runner | Mix | Runner changed | Mix changed |
| --- | ---: | ---: | ---: | ---: | ---: |
| Far, immature | 204,242.168 | 203,534.596 | 203,159.370 | 195,846 | 192,516 |
| Far, mature | 138,244.430 | 139,356.765 | 137,430.047 | 151,917 | 141,401 |
| Close, immature | 78,893.657 | 79,137.721 | 78,326.286 | 75,015 | 74,954 |
| Close, mature | 19,101.088 | 18,778.909 | 18,699.913 | 18,986 | 18,979 |
| All | 440,481.344 | 440,807.990 | 437,615.616 | 441,764 | 427,850 |

### Sensitivity to omitting destinations

Ranges span defined subsets after removing one or two queries without refitting. The count gives subsets with ticks. Weather uses the 2016–2025 continuation. Its historical segments remain available to other homes when weather is omitted.

| Omitted | Decision | Subsets | Runner vs leader | Mix vs leader | Foreign vs leader | Foreign vs mix | Foreign vs local |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | Far, immature | 9/9 | [+0.0028753, +0.0049916] | [+0.0049222, +0.0059146] | [+0.0033302, +0.0039562] | [-0.0020193, -0.0015920] | [-0.0009059, +0.0000665] |
| 1 | Far, mature | 9/9 | [-0.0110947, -0.0057138] | [+0.0043638, +0.0058451] | [+0.0030687, +0.0042305] | [-0.0016146, -0.0012951] | [+0.0016348, +0.0031880] |
| 1 | Close, immature | 9/9 | [-0.0041680, -0.0015323] | [+0.0071098, +0.0080297] | [+0.0036696, +0.0045215] | [-0.0036309, -0.0031052] | [-0.0014330, -0.0002910] |
| 1 | Close, mature | 9/9 | [+0.0108348, +0.0202433] | [+0.0170730, +0.0227590] | [+0.0153160, +0.0212545] | [-0.0017570, -0.0009291] | [-0.0015529, -0.0000785] |
| 1 | All | 9/9 | [-0.0013801, -0.0003140] | [+0.0059550, +0.0068552] | [+0.0040316, +0.0048014] | [-0.0020850, -0.0018634] | [-0.0000003, +0.0010199] |
| 2 | Far, immature | 36/36 | [+0.0023167, +0.0055038] | [+0.0045968, +0.0062212] | [+0.0030333, +0.0041556] | [-0.0021971, -0.0015043] | [-0.0015180, +0.0003793] |
| 2 | Far, mature | 36/36 | [-0.0146018, -0.0041969] | [+0.0035878, +0.0061879] | [+0.0024445, +0.0045209] | [-0.0017069, -0.0011433] | [+0.0007141, +0.0037692] |
| 2 | Close, immature | 36/36 | [-0.0051337, -0.0003682] | [+0.0066313, +0.0086483] | [+0.0034300, +0.0050023] | [-0.0039106, -0.0028392] | [-0.0023219, +0.0002884] |
| 2 | Close, mature | 36/36 | [+0.0079922, +0.0226212] | [+0.0148703, +0.0240622] | [+0.0127078, +0.0225796] | [-0.0021625, -0.0006298] | [-0.0019423, +0.0003354] |
| 2 | All | 36/36 | [-0.0017447, -0.0000008] | [+0.0055408, +0.0071805] | [+0.0036956, +0.0049775] | [-0.0022105, -0.0017767] | [-0.0004925, +0.0014484] |

### By destination

| Home and decision | Groups | Ticks | Runner vs leader | Mix vs leader | Foreign vs leader | Foreign vs mix | Foreign vs local |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech, far, immature | 1,367 | 23,626 | +0.0055311 | +0.0048374 | +0.0030234 | -0.0018140 | -0.0018140 |
| Speech, far, mature | 2,657 | 14,095 | -0.0107447 | +0.0041076 | +0.0030807 | -0.0010269 | +0.0030807 |
| Speech, close, immature | 608 | 9,580 | -0.0090967 | +0.0045499 | +0.0017062 | -0.0028437 | +0.0017062 |
| Speech, close, mature | 204 | 2,033 | +0.0296689 | +0.0252133 | +0.0220617 | -0.0031517 | -0.0031517 |
| Speech, all | 4,836 | 49,334 | -0.0009648 | +0.0054127 | +0.0035685 | -0.0018442 | +0.0002129 |
| ECG, far, immature | 1,274 | 22,382 | +0.0066893 | +0.0071437 | +0.0053578 | -0.0017859 | -0.0017859 |
| ECG, far, mature | 2,657 | 15,489 | -0.0171784 | +0.0032469 | +0.0020293 | -0.0012176 | -0.0012176 |
| ECG, close, immature | 632 | 9,533 | +0.0032773 | +0.0078288 | +0.0039144 | -0.0039144 | -0.0039144 |
| ECG, close, mature | 273 | 1,930 | -0.0123212 | +0.0063338 | +0.0055421 | -0.0007917 | -0.0007917 |
| ECG, all | 4,836 | 49,334 | -0.0022073 | +0.0060210 | +0.0040411 | -0.0019799 | -0.0019799 |
| EEG, far, immature | 1,152 | 19,948 | +0.0045656 | +0.0060637 | +0.0037898 | -0.0022739 | +0.0037898 |
| EEG, far, mature | 2,991 | 21,057 | +0.0058621 | +0.0081157 | +0.0060868 | -0.0020289 | +0.0060868 |
| EEG, close, immature | 380 | 5,422 | -0.0104976 | +0.0124632 | +0.0062316 | -0.0062316 | -0.0062316 |
| EEG, close, mature | 313 | 2,907 | +0.0207904 | +0.0266172 | +0.0266172 | +0.0000000 | +0.0000000 |
| EEG, all | 4,836 | 49,334 | +0.0044196 | +0.0088540 | +0.0063837 | -0.0024703 | +0.0034455 |
| Weather, far, immature | 852 | 12,714 | -0.0167708 | +0.0056354 | +0.0035221 | -0.0021133 | +0.0035221 |
| Weather, far, mature | 3,313 | 29,347 | +0.0085482 | +0.0094799 | +0.0071099 | -0.0023700 | +0.0071099 |
| Weather, close, immature | 289 | 3,756 | -0.0356755 | +0.0077537 | +0.0038768 | -0.0038768 | +0.0038768 |
| Weather, close, mature | 382 | 3,517 | +0.0438460 | +0.0388095 | +0.0388095 | +0.0000000 | +0.0000000 |
| Weather, all | 4,836 | 49,334 | +0.0011726 | +0.0104486 | +0.0081990 | -0.0022496 | +0.0054323 |
| Microscopy, far, immature | 1,239 | 21,982 | +0.0092721 | +0.0100272 | +0.0062670 | -0.0037602 | -0.0037602 |
| Microscopy, far, mature | 2,972 | 19,329 | -0.0182653 | +0.0019476 | +0.0012173 | -0.0007304 | -0.0007304 |
| Microscopy, close, immature | 453 | 6,430 | +0.0046934 | +0.0117719 | +0.0058860 | -0.0058860 | -0.0058860 |
| Microscopy, close, mature | 172 | 1,593 | -0.0028889 | +0.0114688 | +0.0114688 | +0.0000000 | +0.0000000 |
| Microscopy, all | 4,836 | 49,334 | -0.0025065 | +0.0071356 | +0.0044068 | -0.0027288 | -0.0027288 |
| Astronomy, far, immature | 1,229 | 22,503 | +0.0062067 | +0.0054825 | +0.0034266 | -0.0020559 | -0.0020559 |
| Astronomy, far, mature | 2,799 | 15,274 | -0.0170031 | +0.0040181 | +0.0025113 | -0.0015068 | +0.0025113 |
| Astronomy, close, immature | 602 | 9,666 | +0.0014650 | +0.0100546 | +0.0075409 | -0.0025136 | -0.0025136 |
| Astronomy, close, mature | 206 | 1,891 | +0.0297697 | +0.0239520 | +0.0179640 | -0.0059880 | -0.0059880 |
| Astronomy, all | 4,836 | 49,334 | -0.0010050 | +0.0066329 | +0.0045066 | -0.0021263 | -0.0008823 |
| Seismogram, far, immature | 1,451 | 25,852 | +0.0018485 | +0.0026861 | +0.0016788 | -0.0010073 | -0.0010073 |
| Seismogram, far, mature | 2,394 | 9,895 | -0.0245678 | +0.0018707 | +0.0014030 | -0.0004677 | +0.0014030 |
| Seismogram, close, immature | 801 | 12,108 | -0.0008693 | +0.0047627 | +0.0023814 | -0.0023814 | -0.0023814 |
| Seismogram, close, mature | 190 | 1,479 | +0.0021006 | +0.0098523 | +0.0098523 | +0.0000000 | +0.0098523 |
| Seismogram, all | 4,836 | 49,334 | -0.0041093 | +0.0032470 | +0.0020409 | -0.0012061 | -0.0005355 |
| Satellite, far, immature | 1,324 | 23,986 | +0.0028196 | +0.0043698 | +0.0027311 | -0.0016387 | -0.0016387 |
| Satellite, far, mature | 2,725 | 14,051 | -0.0049428 | +0.0062804 | +0.0047103 | -0.0015701 | -0.0015701 |
| Satellite, close, immature | 613 | 9,697 | -0.0012813 | +0.0075175 | +0.0037588 | -0.0037588 | +0.0037588 |
| Satellite, close, mature | 174 | 1,600 | -0.0007520 | +0.0113450 | +0.0085087 | -0.0028362 | -0.0028362 |
| Satellite, all | 4,836 | 49,334 | -0.0003131 | +0.0057589 | +0.0036842 | -0.0020747 | -0.0005971 |
| Multilingual, far, immature | 1,344 | 24,192 | +0.0037376 | +0.0040495 | +0.0035433 | -0.0005062 | +0.0035433 |
| Multilingual, far, mature | 2,666 | 13,679 | -0.0105130 | +0.0037519 | +0.0023449 | -0.0014070 | +0.0023449 |
| Multilingual, close, immature | 599 | 9,393 | -0.0019838 | +0.0052174 | +0.0039131 | -0.0013044 | +0.0039131 |
| Multilingual, close, mature | 227 | 2,070 | +0.0084065 | +0.0133026 | +0.0116398 | -0.0016628 | -0.0016628 |
| Multilingual, all | 4,836 | 49,334 | -0.0011071 | +0.0045776 | +0.0036212 | -0.0009564 | +0.0030630 |

## How much could switching among complete trajectories save?

These choices use the answers. Each visit retains the cheapest whole query among columns 0–117 as a free fallback. The denominator is the original pooled price plus 5,504 + 51,200 / 65,536 bits per visit. Search and additional evaluation are free in this calculation.

| Analyst choice | Charged savings | Drop one home | Without weather |
| --- | ---: | ---: | ---: |
| Best mask and width | 0.0000000% | [0.0000000%, 0.0000000%] | 0.0000000% |
| Group choices, best width | 0.7454013% | [0.4077845%, 0.8410827%] | 0.8342362% |
| Group choices, uniform mixture | 0.7212659% | [0.3898714%, 0.8138493%] | 0.8072245% |
| Arbitrary starting weights, ceiling | 0.7504075% | [0.4115686%, 0.8467316%] | 0.8398391% |

### Query prices before fallback

Prices are bits with the first minimizing width in parentheses. Distinct counts mask indices used at the best schedule width. The smallest mask wins ties. Allowance gives the integer rounding allowance in bits.

| Home | Best fixed mask | Best schedule | Distinct | Uniform mix | Allowance | Ceiling if omitted |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | 1,111.781 (16) | 1,096.448 (16) | 8 | 1,101.448 | 1 | 0.8467316% |
| ECG | 634.163 (16) | 605.840 (16) | 8 | 610.841 | 1 | 0.8391304% |
| EEG | 913.247 (16) | 913.135 (16) | 3 | 918.135 | 1 | 0.8428721% |
| Weather | 817.936 (32) | 798.991 (32) | 5 | 803.991 | 1 | 0.8398391% |
| Microscopy | 635.562 (8) | 603.799 (8) | 7 | 608.799 | 1 | 0.8381804% |
| Astronomy | 1,230.234 (8) | 1,170.371 (8) | 15 | 1,175.372 | 1 | 0.8464346% |
| Seismogram | 1,585.345 (32) | 1,314.411 (3) | 8 | 1,319.411 | 1 | 0.4115686% |
| Satellite | 1,292.340 (8) | 1,122.514 (4) | 12 | 1,127.104 | 1 | 0.5773403% |
| Multilingual | 1,423.143 (8) | 1,224.836 (4) | 16 | 1,229.723 | 1 | 0.7070344% |

Each width can take every group intact from any of 16 trajectories, including the initial and partial groups. Each trajectory keeps its own history. An analyst can choose the cheapest group each time, then select a width or mix the optimized paths from equal initial weights. The bound excludes policies that change the subsequent histories.

The likelihood of an exact Bayesian mixture with arbitrary starting weights cannot exceed the best fixed schedule likelihood. If m is the smallest code assigned to the observed bit across masks and widths, a one-unit deviation from the exact posterior increases likelihood by at most (m+1)/m. The ceiling allows for the product of these factors and another 0.001 bit for tariff error.

## Verification and cost

The [independent replay](../shadow.py) used literal change histories and merged successors by their counts. It reproduced the decision histograms, transition statistics, mixed forecast hashes and prefix prices for all 16 masks on all nine queries. Integer posterior checks covered every mask and the optimized mixture. The archive includes forecast digests for the best schedule width and uniform mix.

The diagnostic took 72.08 CPU seconds and 29.91 elapsed seconds, reusing 0 of nine query checkpoints. Counts below describe the full reconstruction. The independent replay shares identical parent reads. Separate audit and rendering time is excluded.

| Work | Count |
| --- | ---: |
| Width ticks | 460,800 |
| Complete mask updates | 705,600 |
| Mask codes and group search prices each | 7,372,800 |
| Probe prices across three alternatives | 1,332,018 |
| Probe prices rechecked before partitioning | 1,332,018 |
| Group choices including boundaries | 44,595 |
| Selected schedule tick prices | 460,800 |
| Width mixture terms across 17 paths | 7,833,600 |
| Exact posterior checks | 244,800 |
| Mask mixture prices | 230,400 |
| Mask prices across three prefixes | 374,400 |
| Best schedule and uniform mixture prices | 28,800 |

[Registration](../SCREEN.md) · [Analysis](../diagnostic.py) · [Receipt](diagnostic.json) · [Evidence](diagnostic.npz)
