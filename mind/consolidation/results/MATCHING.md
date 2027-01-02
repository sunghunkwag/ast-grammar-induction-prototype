# Does profile size explain the negative credit gap?

This [post hoc analysis](../MATCHING.md) follows the [third-group test](VALIDATION.md). The outcome is the saving in bits per tick from keeping the tested vector for one group. Positive favors keeping. Within each home, width and validation assignment (stay or return), compare the two states of one feature at a fixed value of the other. Credit compares positive with nonpositive verdicts. Size compares 4+ prior groups with 1–3. Neither is randomly assigned.

Give both sides of each pair the same weight, equal to the smaller observed tick count. Keep the full cell mean on each side. Coverage is twice the weight divided by all relevant ticks. Strata count pairs with overlap. All widths overlap on the same queries. Omission ranges recompute the weighted difference on all 9 and 36 subsets respectively. A dash indicates no overlap.

| Contrast | Strata | Ticks per side | Coverage | Low | High | High − low | Drop one | Drop two |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Credit | 929 | 103,296 | 63.94% | -0.0039062 | -0.0043076 | -0.0004014 | [-0.0013785, +0.0004150] | [-0.0023273, +0.0012033] |
| Credit, 1–3 | 511 | 39,923 | 55.35% | -0.0092390 | -0.0120720 | -0.0028330 | [-0.0044721, -0.0010172] | [-0.0057990, +0.0003499] |
| Credit, 4+ | 418 | 63,373 | 70.87% | -0.0005468 | +0.0005836 | +0.0011304 | [+0.0006748, +0.0015295] | [+0.0002403, +0.0019841] |
| Size | 875 | 63,925 | 39.57% | -0.0128803 | -0.0002679 | +0.0126124 | [+0.0116598, +0.0133124] | [+0.0104180, +0.0141297] |

### Within-destination differences

| Destination | Credit | Credit, 1–3 | Credit, 4+ | Size |
| --- | ---: | ---: | ---: | ---: |
| Speech | -0.0000666 | -0.0020495 | +0.0016004 | +0.0116241 |
| ECG | -0.0011127 | -0.0060593 | +0.0010454 | +0.0091198 |
| EEG | +0.0078136 | +0.0166713 | +0.0043368 | +0.0177767 |
| Weather | +0.0048500 | +0.0118544 | +0.0027954 | +0.0179325 |
| Microscopy | -0.0051668 | -0.0100709 | -0.0018725 | +0.0141544 |
| Astronomy | -0.0004915 | -0.0026271 | +0.0009104 | +0.0055586 |
| Seismogram | -0.0023122 | -0.0014423 | -0.0033095 | +0.0098339 |
| Satellite | -0.0001103 | -0.0040204 | +0.0030341 | +0.0075352 |
| Multilingual | -0.0074610 | -0.0160324 | -0.0004220 | +0.0146088 |

Matching addresses composition across recorded strata. It leaves exact history, assignment selection and unobserved heterogeneity uncontrolled. It provides no new transfer evidence and changes no thresholds.

## Magnitude of the primary result

The frozen [report](RESULTS.md) rounds both descriptive intervals to zero. The saving was 0.0187056816 bits over 955916.710273 charged bits (0.00000195683%). Paired 95% t intervals in percent were [0.00000143949, 0.00000247416] across 16 seeds and [0.00000143572, 0.00000247793] across eight historical panels. All reused the same nine queries. The interval measures variation under repeated fits on those queries.

The transferred rule itself strictly beat the cheapest of the first 107 paths on 0 of 144 visits. The following destinations account for all strict improvements when a mask can be chosen after seeing the full query.

| Destination | Winning visits | First best mask | Bits saved |
| --- | ---: | ---: | ---: |
| Seismogram | 13 | 174 | 0.0187056816 |

[Code](../matching.py) · [Prices](validation.npz) · [Primary evidence](paths.npz)
