# Can one domain teach another when a value will return?

**No additional savings in 144 home visits.** In the [registered comparison](SCREEN.md) the foreign timing rule never beat the best available whole-query path, even with free fallback. A choice made on earlier support also never selected the rule. All 16 paired seeds finished. The result held with each home omitted in turn. The 2% implementation threshold was missed. This experiment leaves the development and sealed panels untouched.

![Adaptation over four rounds and three disjoint query windows](results/curve.png)

## What moved between domains

Two values can be equally frequent while only one tends to arrive at regular intervals. The [previous correction](../spectrum/README.md) assigned them the same multiplier. The [new rule](../judge/gaps.py) learns how often a value returns given its age, its usual waiting time, variability in its past intervals and its number of previous observations. Every completed word adds a trial for **each** eligible value. A wait that never ends contributes trials without a fabricated hit.

A donor sends a table of relative rates. The recipient forms its own candidates from earlier raw bits. It multiplies their private probabilities by these factors, then normalizes and scores each bit before disclosure. It carries no donor word or timestamp. Sixteen group widths compete using previous prediction losses. [Independent replay](results/FACTORS.md) rebuilds the histories sequentially and checks the forecast digests.

## The early advantage disappeared

[All 203 paths](results/RESULTS.md) use the same inputs. Each foreign fit uses one earlier 128-byte segment from each of eight other homes. Local uses eight earlier segments from the destination. Online learns from scratch on the current fragment. Neutral keeps the same private predictor and sets every multiplier to one.

Positive differences below mean fewer bits per byte for the transferred rule. The intervals are descriptive paired 95% t intervals across eight historical panels. Seeds eight apart share a panel. All panels use the same nine query fragments.

| Comparison | First 25 bytes | Next 75 | Last 100 | Last 100 interval |
| --- | ---: | ---: | ---: | ---: |
| Online | +0.004673 | −0.051359 | −0.089916 | [−0.12004, −0.05979] |
| Local | +0.022193 | −0.109656 | −0.130099 | [−0.16023, −0.09997] |
| Neutral | +0.037598 | −0.080831 | −0.107024 | [−0.13715, −0.07689] |
| Rotate interval histories among equal counts | +0.032140 | −0.003877 | −0.004592 | [−0.01919, +0.01001] |
| Remove age relative to the usual interval | +0.037274 | −0.005704 | −0.019021 | [−0.03783, −0.00021] |
| Remove dispersion | +0.002014 | −0.009099 | −0.033117 | [−0.05975, −0.00648] |
| Remove the absolute age bin | +0.021728 | −0.083886 | −0.098728 | [−0.12234, −0.07511] |

The initial advantage over Local reversed when speech was omitted. In both later windows, Online, Local and Neutral beat the foreign rule in all 16 seed means. Removing the private bit tree cost 0.749527 bits per byte in the last window. Removing direct transitions cost 0.063425. The underlying private model carries substantial predictive information.

## More experience helped the endpoint

The [order analysis](results/ORDER.md) priced all 2,520 orders in which the eight segments per donor arrive in four pairs. For every order, keeping all four pairs beat keeping only the first or last pair on the final mean prefix loss. The average advantage was 0.020194 bits per byte. This measures retention of historical evidence on fixed queries. It cannot establish retention of previously learned abilities.

Only **17 orders** produced three positive, nonshrinking improvements in mean prefix loss. The chronological changes were −0.000022, +0.002969 and +0.000711 bits per byte. The results reuse the same historical segments and have no independent replication. Even with eight times the historical volume of Local, the final fit still lost 0.050073 bits per byte to Local in the last 100 bytes. No new learner qualified for equal-compute evaluation.

## The limit of predicting when a value is due

The [independent replay](results/FACTORS.md) fixed the width with the lowest preceding support loss for each home and panel. First price how often the next word appeared before. Then price its identity among words with exactly that count. At the same width, the foreign fit cost 0.075876 extra bits per byte on count and 0.027515 extra on identity compared with Local. After byte 25 the identity deficit was 0.031824, with a panel interval of [0.023384, 0.040265]. Against a version without relative age, relative timing helped count prediction by 0.011371 but hurt identity by 0.019705 in this later window. These comparisons use complete words at fixed widths. The primary curves mix all widths.

Only **2,904 of 11,200** complete words had both a previously completed interval and another candidate of equal count. Each home made the same width choice on all eight panels, so the 11,200 observations represent 1,400 distinct word positions. The [independent identity census](results/IDENTITY.md) assigned 35,309 of 46,468 ideal conditional identity bits to first appearances. The timing factors cannot distinguish among those values.

| Hindsight intervention | Ideal upper limit | Wire upper limit |
| --- | ---: | ---: |
| [Any fixed timing factors in the registered box](results/CAPACITY.md) | 0.394581% | 1.009684% |
| [Perfect identity at counts of two or higher](results/IDENTITY.md) | 0.839258% | 1.257633% |
| [Perfect identity at count one](results/IDENTITY.md) | 0.370434% | 0.972959% |
| [Perfect identity at count zero](results/IDENTITY.md) | 12.240568% | 12.293041% |

Each limit grants hindsight choice of width and fallback. Wire limits assume the stated one-unit probability tolerances. The first intervention can change count probabilities while retaining the same timing cells. The next three preserve Neutral's exact count probabilities and alter only one set of identities at a time. Their limits cannot be added. Granting a previously unseen value can give away almost the entire answer. The large final limit says little about what a learner could discover.

## Could old changes describe new values?

The [follow-up](results/REACH.md) used only the same nine queries. For every earlier transition from a to b among the latest 128, it applied the change to the most recent word x. One proposal flips the bits that differed between a and b. The other adds b − a modulo the alphabet size. It discarded duplicates and known values before the next observation.

| Equal-weight home mean | Full query | After byte 25 |
| --- | ---: | ---: |
| First appearances in the combined set | 47.82% | 58.18% |
| Neutral probability assigned to that set among unseen words | 31.60% | 39.68% |
| Excess coverage | +16.22 pp | +18.50 pp |
| Excess coverage using the preceding word as anchor | +11.19 pp | +10.51 pp |
| Advantage of the latest anchor | +5.04 pp | +8.00 pp |
| Descriptive 95% interval for the advantage | [−4.41, +14.48] | [−6.29, +22.28] |

The direction survived every single-home omission. Both anchor advantage intervals include zero. The combined set covered 240 of 532 distinct first appearances. That pooled rate gives more weight to homes with more such events. Counts in the archive repeat each position eight times. The reported means above give homes equal weight.

The follow-up tests candidate coverage conditional on a first appearance. The learner would still have to assign useful probabilities to competing proposals before knowing whether the value will be new. The calculation supplies no charged saving or evidence of transfer. The [next hypothesis](../CONTINUE_RESEARCH.md#next-mechanism-to-investigate) tests whether donors can teach the recipient how to weight these changes.

[Registration](SCREEN.md) · [Identity bound](IDENTITY.md) · [Exploratory registration](REACH.md) · [Costs, versions and reproduction](REPRODUCE.md)
