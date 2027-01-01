# How much can a better choice of merges buy?

Allowing a different decision for every proposed pair with full answer access saved **0.013762%** after choosing the best width. Mixing separately optimized widths saved 0.003338%. The **0.019359% upper bound** excludes 2% for the stated Bayesian class. The nine leave-one-home-out bounds range from 0.006705% to 0.021957%. All comparisons allow fallback to the least whole-query cost among columns 0–69 and use the same 144 visit charges.

## Is the first half predictive of the second?

Fresh observes the first half of each block using separate counts. It merges a proposed pair for the remaining half only if sharing would have strictly reduced the pair’s earlier loss. Every width uses the same evidence clock. All mixture weights continue from the start of the query. First-half predictions can differ after earlier second halves through these weights.

Fresh **missed** the registered persistence criterion. It requires positive gains over both Separate and Validation in the second halves on average and in all single-home omissions. Only the six post-boundary blocks contribute second halves, totaling 672 bits per query. The 16 seed visits do not provide independent repeats of these deterministic trajectories.

| Control | Whole query | Drop one home | Second halves | Drop one home |
| --- | ---: | ---: | ---: | ---: |
| Separate | +0.009425 | [+0.006826, +0.014839] | +0.022824 | [+0.016684, +0.035764] |
| Always | +0.070358 | [+0.029920, +0.085902] | +0.073996 | [+0.013258, +0.099923] |
| Validation | -0.000088 | [-0.004164, +0.005195] | +0.003832 | [-0.003293, +0.012739] |

Positive differences favor Fresh in raw bits per byte. Below are uncharged losses before fallback. Lower is better. Last column gives the upper bound after omitting this home.

| Home | Separate | Always | Validation | Fresh | Hindsight mixture | Hindsight width | Width | Rounding bits | Omit |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | 4.75733 | 4.67631 | 4.73417 | 4.72711 | 4.58839 | 4.56339 | 16 | 1 | 0.018715% |
| ECG | 2.87795 | 2.84305 | 2.83007 | 2.87241 | 2.75967 | 2.73467 | 16 | 1 | 0.021646% |
| EEG | 4.10837 | 4.27365 | 4.12260 | 4.09008 | 4.00740 | 3.98240 | 16 | 1 | 0.019204% |
| Weather | 4.72902 | 4.77110 | 4.73877 | 4.71802 | 4.61639 | 4.59139 | 16 | 1 | 0.021738% |
| Microscopy | 2.68088 | 2.71513 | 2.67408 | 2.71477 | 2.62225 | 2.59725 | 8 | 1 | 0.006705% |
| Astronomy | 5.17406 | 5.54367 | 5.17250 | 5.14980 | 5.09157 | 5.06657 | 8 | 1 | 0.020678% |
| Seismogram | 8.13092 | 8.07079 | 8.11199 | 8.12478 | 8.05120 | 8.02619 | 2 | 1 | 0.021957% |
| Satellite | 6.79577 | 6.87854 | 6.75697 | 6.76861 | 6.62427 | 6.59927 | 8 | 1 | 0.021855% |
| Multilingual | 7.27350 | 7.30397 | 7.30104 | 7.27740 | 7.13452 | 7.10952 | 24 | 1 | 0.021815% |

## Matched pairs before averaging over widths

Early wins are pairs with strictly positive savings from sharing in the first half. The subsequent win, loss and tie columns cover early winners observed again. Savings in bits sum over early winners before width averaging. Several widths can count the same tick. These diagnostics count opportunities across widths before the final forecast.

| Home | Proposed | Used | Whole wins | Early wins | Reused | Later wins | Losses | Ties | Early bits | Later bits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | 5,496 | 5,204 | 3,435 | 2,933 | 2,697 | 1,705 | 983 | 9 | +904.095 | +86.334 |
| ECG | 5,373 | 5,097 | 3,361 | 2,982 | 2,716 | 1,711 | 993 | 12 | +897.141 | +55.598 |
| EEG | 5,251 | 4,893 | 2,965 | 2,592 | 2,316 | 1,419 | 886 | 11 | +928.708 | -1.089 |
| Weather | 5,459 | 5,016 | 3,030 | 2,585 | 2,305 | 1,420 | 872 | 13 | +936.346 | +44.447 |
| Microscopy | 5,477 | 5,138 | 3,506 | 3,004 | 2,761 | 1,810 | 942 | 9 | +863.847 | +96.490 |
| Astronomy | 5,404 | 5,186 | 3,305 | 2,934 | 2,678 | 1,656 | 1,011 | 11 | +908.709 | +47.307 |
| Seismogram | 5,734 | 5,460 | 3,569 | 3,066 | 2,832 | 1,782 | 1,036 | 14 | +993.415 | +97.557 |
| Satellite | 5,563 | 5,317 | 3,346 | 2,999 | 2,712 | 1,624 | 1,070 | 18 | +1031.667 | +31.889 |
| Multilingual | 5,204 | 4,943 | 3,059 | 2,691 | 2,457 | 1,454 | 999 | 4 | +945.583 | -13.015 |
| Total | 48,961 | 46,254 | 29,576 | 25,786 | 23,474 | 14,581 | 8,792 | 101 | +8409.511 | +445.519 |

## Bound and audit

For a fixed width, disjoint pairs consult the counts of their original endpoints. Their costs are additive. Later proposals and counts are invariant to acceptance. Summing only the strictly positive gains gives the exact best whole trajectory at this width. The best of these 32 trajectories also bounds the likelihood of any Bayesian mixture over fixed trajectories. Each tick’s predictive ratio is the ratio of two successive total likelihoods. The product telescopes to a weighted average bounded by its largest member.

If m is the smallest integer code assigned to the observed outcome across both options at every width at this tick, an output within one unit of the exact posterior can improve its probability by a factor of at most 1 + 1/m. We rounded the base-two log of the product of these factors up once per query by integer comparisons. The additional 0.001-bit margin covers judging 1,600 ticks after checking the 65,535 tariffs to within 10⁻¹² bit. The bound excludes changes to pair formation, within-block timing, the underlying estimators and non-Bayesian width updates. Fresh changes the clock and is evaluated separately.

The replay used 53.91 CPU and 21.77 elapsed seconds including the private audit. It regenerated nine full banks, 2,304 mask paths, 117,964,800 width mixture terms and 3,686,400 mask prices, with separate prefix checks. It compared 460,800 width ticks for the two actions and added 921,600 mixture terms for Fresh and the optimized members. For the nine queries the bank and independent reconstruction each processed 770,688 proposal windows, 3,577,271 candidate edges and 702,436 matched validation ticks. Final comparisons priced six paths over whole queries and second halves, plus 14,400 fixed-width checks. No extra training or native steps. The public audit checks aggregates and prices. Rebuilding per-pair trajectories requires private replay.

[Registration](../VETO.md) · [Evidence](veto.npz) · [Receipt](veto.json) · [Code](../veto.py)
