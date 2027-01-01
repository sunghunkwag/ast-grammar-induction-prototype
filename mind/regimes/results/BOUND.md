# Could perfect timing make these dormant profiles useful?

**0.453644%** is the upper bound on additional charged savings for the registered archive with a choice at every group. Even this relaxation stays below 2%. The analyst can see the answers. These schedules cannot qualify a learner. The [primary screen](RESULTS.md) alone determines eligibility.

## Savings with free fallback

Each comparison retains the least costly full-query forecast among columns 0–95 on every visit. Savings use the original pooled charge. The first row selects one of 256 masks and one width per query. The next rows grant separate permissions for each group at each width. They select the best single width or use a Bayesian mixture with equal initial weights on the 32 optimized width trajectories. The final row allows arbitrary starting weights over all fixed trajectories of these schedules. Every row waives the cost of search and specifying the choices.

| Analyst choice | Savings | Drop one destination | Without weather |
| --- | ---: | ---: | ---: |
| Best mask and width | 0.000000% | [0.000000%, 0.000000%] | 0.000000% |
| Group choices, best width | 0.448630% | [0.131257%, 0.506743%] | 0.502512% |
| Group choices, uniform mixture | 0.423583% | [0.112319%, 0.478452%] | 0.474457% |
| Arbitrary starting weights, ceiling | 0.453644% | [0.135048%, 0.512407%] | 0.508129% |

## Prices before fallback

Loss in bits per 200-byte query. Parentheses give the first minimizing width. The allowance bounds the likelihood advantage in bits at a one-unit wire tolerance. Excluding a destination leaves the other fits unchanged.

| Destination | Best mask | Best schedule | Uniform mixture | Allowance | Ceiling if omitted |
| --- | ---: | ---: | ---: | ---: | ---: |
| Speech | 1184.550 (16) | 1176.299 (16) | 1181.299 | 1 | 0.512407% |
| ECG | 659.522 (16) | 659.522 (16) | 664.522 | 1 | 0.507162% |
| EEG | 968.876 (16) | 939.265 (16) | 944.265 | 1 | 0.510249% |
| Weather | 879.665 (32) | 879.665 (32) | 884.665 | 1 | 0.508129% |
| Microscopy | 581.596 (8) | 490.743 (8) | 495.744 | 1 | 0.506982% |
| Astronomy | 1175.823 (8) | 1071.236 (8) | 1076.237 | 1 | 0.482459% |
| Seismogram | 1588.782 (32) | 1368.524 (3) | 1373.525 | 1 | 0.135048% |
| Satellite | 1290.373 (8) | 1198.076 (4) | 1203.076 | 1 | 0.406030% |
| Multilingual | 1445.325 (4) | 1279.702 (4) | 1284.702 | 1 | 0.511049% |

## Which permission won at the best schedule width?

One decision covers a whole group. The first group and a possible partial final group both count. Ties favor neither, then recent, older and both. Every positive read count therefore represents a strict improvement over denying both for that group. The last column sums those savings against denial at the same width.

| Destination | Width | Neither | Recent | Older | Both | Bits saved |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | 16 | 93 | 7 | 0 | 0 | 38.260 |
| ECG | 16 | 100 | 0 | 0 | 0 | 0.000 |
| EEG | 16 | 73 | 27 | 0 | 0 | 198.105 |
| Weather | 32 | 50 | 0 | 0 | 0 | 0.000 |
| Microscopy | 8 | 126 | 65 | 8 | 1 | 371.592 |
| Astronomy | 8 | 117 | 63 | 16 | 4 | 296.016 |
| Seismogram | 3 | 208 | 184 | 140 | 2 | 711.414 |
| Satellite | 4 | 263 | 81 | 55 | 1 | 286.677 |
| Multilingual | 4 | 210 | 98 | 87 | 5 | 319.864 |

## What the bound covers

Permissions affect only the forecast. The unrestricted archive still determines every write, so the sum of the least costly complete group paths is the lowest possible loss at a fixed width. Each path includes conditioning on earlier observations within the group. Granting different permissions at individual bits or changing which profiles are written or evicted would change the question.

A Bayesian mixture has likelihood equal to a weighted average of its fixed members’ likelihoods. The largest member likelihood is an upper bound even if the analyst chooses the initial distribution after seeing the query. At each bit let m be the minimum assigned code over the four permissions and 32 widths. An output within one wire unit of the exact posterior forecast can increase likelihood by at most (m+1)/m on that bit. Integer cross multiplication gives a ceiling in bits on the product across time. A further 0.001 bit covers the verified tariff precision. This does not cover arbitrary changes to the width weights during a query.

## Checks and cost

The [replay](../bound.py) decodes each permission from the recorded rule definition and the freshly reconstructed archive. All 2,304 mask trajectories matched the published full prices, prefix prices and forecast hashes. Exact integer posterior products checked the optimized mixture and the mask-zero and mask-255 mixtures at every bit. Public checks cover the aggregate archive, prices, fallback, inventory and receipt digests. Rebuilding forecasts requires the private streams.

The diagnostic took 33.79 CPU seconds and 16.72 elapsed seconds with 0 of nine query checkpoints reused. The receipt covers input verification, the primary audit, reconstruction, search and internal checks. Separate reporting and verification runs are outside this timing.

| Work | Count |
| --- | ---: |
| Archive width ticks | 460,800 |
| Generated permission and control codes | 2,764,800 |
| Mask mixture terms and individual width prices each | 117,964,800 |
| Mask output prices per full-grid pass | 3,686,400 |
| Mask output prices across three prefixes | 5,990,400 |
| Group decisions including initial and partial groups | 44,595 |
| Four-head prices | 1,843,200 |
| Selected group replay prices | 460,800 |
| Optimized mixture terms | 460,800 |
| Exact posterior checks | 43,200 |
| Wire tariffs verified | 65,535 |

[Registration](../SCREEN.md) · [Receipt](bound.json) · [Aggregate prices and counts](bound.npz)
