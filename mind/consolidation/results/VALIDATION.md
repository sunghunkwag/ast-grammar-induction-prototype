# Does a delayed credit verdict predict the next group?

The verdict **missed** the [registered local criterion](../VALIDATION.md). Following it saved **+0.0013290** bit per eligible tick against always keeping and **-0.0049754** against always erasing. The criterion requires at least 0.001 against both, positive savings after every single omission and a positive gap between credit strata. The [primary gate](RESULTS.md) is unchanged.

After a group validated a pending observation, the probe scored the next complete chronological group regardless of its eventual assignment. One path kept the observation. The other removed only that observation while preserving the validation group. Both conditioned on the disclosed prefix. Removal lasted one group and never changed assignments.

There were 36,987 eligible probes among 44,388 complete groups including the initial group at each width (83.327%). Of 37,194 decisions with pending evidence, 99.443% had a complete next group. The remaining 207 ended without one. Positive verdicts accounted for 207,532 of 323,109 paired ticks (64.230%). Each of 32 widths counts once per query. Their observations overlap.

## Savings in bits per tick

Positive and Nonpositive give the benefit of keeping within each credit stratum. Nonpositive includes ties. Gap subtracts Nonpositive from Positive. The two final columns measure the verdict policy against a fixed action over all eligible ticks. Stay and Return describe the validation group's winning profile. A dash indicates an empty denominator.

| Sample | Probes | Ticks | Positive ticks | Positive | Nonpositive | Gap | vs Keep | vs Erase |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All | 36,987 | 323,109 | 207,532 | -0.0077462 | -0.0037154 | -0.0040308 | +0.0013290 | -0.0049754 |
| Stay | 21,481 | 194,242 | 131,654 | -0.0109465 | -0.0057386 | -0.0052078 | +0.0018491 | -0.0074193 |
| Return | 15,506 | 128,867 | 75,878 | -0.0021935 | -0.0013258 | -0.0008678 | +0.0005452 | -0.0012916 |
| Speech | 4,011 | 33,749 | 20,900 | -0.0071090 | -0.0045309 | -0.0025781 | +0.0017250 | -0.0044025 |
| ECG | 4,246 | 38,806 | 25,504 | -0.0098966 | -0.0032055 | -0.0066911 | +0.0010988 | -0.0065042 |
| EEG | 4,346 | 40,746 | 28,274 | -0.0062663 | -0.0073931 | +0.0011269 | +0.0022630 | -0.0043482 |
| Weather | 4,407 | 42,739 | 29,656 | -0.0099516 | -0.0068520 | -0.0030997 | +0.0020975 | -0.0069053 |
| Microscopy | 4,124 | 36,243 | 22,798 | -0.0055741 | +0.0001520 | -0.0057260 | -0.0000564 | -0.0035063 |
| Astronomy | 4,078 | 34,679 | 20,835 | -0.0076166 | -0.0034691 | -0.0041475 | +0.0013849 | -0.0045760 |
| Seismogram | 3,790 | 29,382 | 16,449 | -0.0047457 | -0.0008020 | -0.0039438 | +0.0003530 | -0.0026568 |
| Satellite | 3,996 | 33,637 | 21,816 | -0.0047582 | -0.0030010 | -0.0017572 | +0.0010546 | -0.0030860 |
| Multilingual | 3,989 | 33,128 | 21,300 | -0.0125197 | -0.0046401 | -0.0078796 | +0.0016567 | -0.0080497 |

### Omission ranges

These are descriptive ranges over the same queries. The two-home ranges are sensitivity checks. Each interval uses only defined comparisons.

| Omitted | Subsets | Positive | Nonpositive | Gap | vs Keep | vs Erase |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| One home | 9 | [-0.0080972, -0.0072002] | [-0.0042246, -0.0032706] | [-0.0047091, -0.0035902] | [+0.0011943, +0.0015041] | [-0.0052073, -0.0046242] |
| Two homes | 36 | [-0.0084503, -0.0066791] | [-0.0047208, -0.0027501] | [-0.0051205, -0.0031029] | [+0.0010332, +0.0016354] | [-0.0054816, -0.0042298] |

## Wire prices before width mixing

Each cell identifies the sign of credit, the validation assignment and the number of groups already in the profile, including the pending observation. Changed counts individual ticks with different forecast codes. Prices sum in integer tariff units before conversion to bits.

| Credit | Assignment | Prior groups | Probes | Ticks | Changed | Keep bits | Erase bits |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| Nonpositive | Stay | 1–3 | 1,574 | 23,622 | 23,555 | 24,523.307 | 24,210.647 |
| Nonpositive | Stay | 4+ | 6,178 | 38,966 | 38,043 | 34,236.928 | 34,190.421 |
| Nonpositive | Return | 1–3 | 1,353 | 19,999 | 19,818 | 20,665.801 | 20,583.793 |
| Nonpositive | Return | 4+ | 5,419 | 32,990 | 32,337 | 32,081.179 | 32,092.935 |
| Positive | Stay | 1–3 | 3,549 | 58,128 | 57,906 | 58,519.963 | 57,049.001 |
| Positive | Stay | 4+ | 10,180 | 73,526 | 71,513 | 63,514.668 | 63,544.486 |
| Positive | Return | 1–3 | 2,756 | 42,519 | 42,093 | 43,994.585 | 43,773.214 |
| Positive | Return | 4+ | 5,978 | 33,359 | 32,472 | 32,542.151 | 32,597.081 |

Total loss was 310,078.584 bits keeping every vector, 308,041.578 erasing every tested vector and 309,649.164 following credit. Erasure changed 317,737 codes (98.337% of paired ticks).

## Checks and work

The [independent replay](../probe.py) rebuilt the assignment history, checked the credit histogram and reproduced query digests and prefix prices after width mixing. The five paths per query were immediate writes, masks 0, 240 and 255, and the fourth chronological fit. The paired intervention measures one marginal effect with the original writer held fixed. It cannot establish the long-term value of changing a sequence of writes.

The diagnostic used 43.81 CPU seconds and 22.50 elapsed seconds with 0 of nine checkpoints reused. For nine queries the replay covered 460,800 width ticks with six code paths per tick, 646,218 paired prices, 2,304,000 width mixture terms and 45 mixed traces. No new native training steps. Separate rendering and verification are outside the receipt.

[Registration](../VALIDATION.md) · [Analysis](../validation.py) · [Receipt](validation.json) · [Evidence](validation.npz)
