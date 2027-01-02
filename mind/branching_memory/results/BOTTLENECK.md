# Was the wrong rule chosen?

This [post hoc diagnosis](../BOTTLENECK.md) reuses the same nine familiar queries. Perfect selection of a complete pruning rule would remove **11.803%** of the total loss gap between transfer and the strongest previous path on each visit. Selection loss compares the foreign choice with the cheapest of all 16 rules. Remaining gap compares that member with the cheapest earlier whole path in columns 0–113. All figures in this section use bits per 200-byte visit. Positive means excess loss.

| Quantity | Mean | Seed 95% | Panel 95% | Drop one home |
| --- | ---: | ---: | ---: | ---: |
| Transfer gap | +107.278369 | [+104.898583, +109.658154] | [+103.523075, +111.033662] | [+95.339599, +115.050449] |
| Selection loss | +12.662585 | [+10.293653, +15.031517] | [+8.815460, +16.509710] | [+10.040671, +14.231578] |
| Remaining gap | +94.615783 | [+93.615526, +95.616041] | [+93.272418, +95.959148] | [+82.554978, +102.361278] |

The paired t intervals summarize variation across seeds and eight historical panels. No query is independent of other visits to the same home. Ties retain the first column. The final column below lists winners with their visit counts.

| Home | Transfer gap | Selection loss | Remaining gap | Best previous |
| --- | ---: | ---: | ---: | --- |
| Speech | +81.915592 | +4.936067 | +76.979524 | reverse (16) |
| ECG | +103.109685 | +25.929754 | +77.179931 | memory6 (16) |
| EEG | +120.074040 | +0.110646 | +119.963394 | memory6 (16) |
| Weather | +95.678736 | +9.383132 | +86.295604 | merge (2), local merge (14) |
| Microscopy | +202.788523 | +11.686296 | +191.102227 | nearest (16) |
| Astronomy | +103.057019 | +9.975484 | +93.081535 | uniform (16) |
| Seismogram | +45.101722 | +0.557266 | +44.544456 | never commit (12), no credit (2), invert credit (2) |
| Satellite | +66.289731 | +33.637903 | +32.651828 | delayed (2), reverse (14) |
| Multilingual | +147.490269 | +17.746718 | +129.743551 | delayed (16) |

| Seed | Transfer gap | Selection loss | Remaining gap |
| --- | ---: | ---: | ---: |
| 1 | +100.234093 | +5.099560 | +95.134533 |
| 2 | +110.847747 | +16.988537 | +93.859210 |
| 3 | +109.110771 | +17.389353 | +91.721418 |
| 4 | +111.251069 | +15.721907 | +95.529161 |
| 5 | +112.027668 | +16.025964 | +96.001704 |
| 6 | +104.185973 | +12.392906 | +91.793067 |
| 7 | +102.147202 | +8.730578 | +93.416624 |
| 8 | +103.389468 | +8.951878 | +94.437590 |
| 9 | +101.376866 | +5.099560 | +96.277306 |
| 10 | +110.190121 | +16.988537 | +93.201585 |
| 11 | +109.787065 | +17.389353 | +92.397712 |
| 12 | +112.509912 | +15.721907 | +96.788004 |
| 13 | +112.880623 | +16.025964 | +96.854659 |
| 14 | +108.886179 | +12.392906 | +96.493273 |
| 15 | +101.672758 | +8.730578 | +92.942180 |
| 16 | +105.956384 | +8.951878 | +97.004505 |

## Could switching at the two evaluation boundaries suffice?

The all-path saving is **below 2%** before rounding. Allow the best unchanged trajectory for each of three windows after disclosure. All paths includes columns 0–124 and all 16 branch paths. No switched history feeds back into later states. Changes count switches of full forecast digests at two boundaries per visit. Window rates are bits per byte before fallback.

The best complete Base cost 141,395.34646 bits over 144 visits. All savings use the unchanged 959,760.65488 bit denominator and free fallback to Base. The first loss column excludes fallback.

| Paths | Loss | Loss with fallback | First 25 | Next 75 | Last 100 | Changes / 288 | Charged saving | Drop one home, % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Pruning paths | 154,588.58949 | 141,395.34646 | 6.016987 | 5.424665 | 5.162573 | 288 | 0.000000% | [+0.000000, +0.000000] |
| All paths | 138,642.51935 | 138,642.51935 | 5.265437 | 4.946869 | 4.601442 | 264 | 0.286824% | [+0.249643, +0.305255] |

This bounds hard switches on these two boundaries alone. It leaves open new predictions based on interactions or evidence inside each window. Choices use future information and never enter training. The analysis compares 157 path entries per window and visit across two banks, including aliases. No new observations, native steps or fitting.

[Code](../bottleneck.py) · [Aggregate prices](paths.npz) · [Original result](RESULTS.md)
