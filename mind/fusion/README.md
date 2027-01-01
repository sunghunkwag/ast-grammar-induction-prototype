# Generating new combinations of lag addresses

**The opportunity screen passed.** An ideal choice of one whole trajectory per home visit saved 3.31091% including the original charge. The [registered cutoff](SCREEN.md) is 2%. The average unselected candidate saved +1.45672%. No unseen data was used.

The screen held each address bank to a whole 256-byte visit. All branches learned, mutated and accumulated private evidence independently. The original parent's 294,912 forecast pairs matched the hiring reference. Only the original parent continued. The first two visits contribute zero savings in every group. The other 112 visits compare 32 banks per group, with fallback to the original allowed for the ideal choice.

| Tap source | Ideal charged savings | Raw savings | Mean draw, charged | Mean seed ceiling [95% interval] |
| --- | ---: | ---: | ---: | ---: |
| multi | +3.3109% | +6.4394% | +1.4567% | +3.3044 [+2.9437, +3.6652] |
| recent | +2.7724% | +5.3921% | +0.6508% | +2.7665 [+2.4078, +3.1253] |
| shuffled | +1.1918% | +2.3179% | -1.4789% | +1.1880 [+0.8355, +1.5404] |
| uniform | +1.6427% | +3.1949% | -1.0127% | +1.6385 [+1.3271, +1.9499] |

## Does pooled experience improve proposals?

Positive differences favor pooling. These are paired seed differences in percentage points on fixed home streams. There are 16 units of analysis. Candidate draws do not add independent data.

| Pooled minus control | Best in hindsight | Mean unselected draw |
| --- | ---: | ---: |
| recent | +0.5379 [+0.2512, +0.8246] | +0.8047 [+0.7117, +0.8977] |
| shuffled | +2.1165 [+1.8253, +2.4076] | +2.9335 [+2.6520, +3.2150] |
| uniform | +1.6659 [+1.3917, +1.9401] | +2.4685 [+2.3531, +2.5838] |

## Scope and accounting

The pooled bank produced 3,584 distinct bundles out of 3,584 within visits after ignoring tap order. 21,480 of 21,504 multi-tap slots used a set absent from previous original birth banks and the current full parent. This is a structural check. Novelty alone does not imply usefulness. The screen cannot bound other synthesis distributions or a learner that generates a different next donor.

The diagnostic cost 608,698,368 neuron steps, 198.56 CPU seconds and 64.92 elapsed seconds with four workers. Each hypothetical deployed branch pays 1,536 program bits and 32,768 steps per visit. The ideal selector pays no search or sampler overhead. Exhaustive evaluation, lag estimation and judge I/O are included in measured time. The diagnostic stores two vectors of 64 doubles, 1,024 bytes, in addition to its temporary private buffer. No winner or hindsight table is given to a learner.

The [summary](results/summary.json) has per-world results and the seed contrasts. Each row in [home.csv](results/home.csv) contains the full loss then 32 losses per group in table order. The [compressed initial addresses](results/addresses.gz) store 129 × 64 bytes per row.

## Reproduce

From the mind directory on the [reference platform](../worlds/README.md), run

```sh
python3 worlds/fetch.py
make test
make hiring-prove
make -f fusion/Makefile build/fusion_screen
python3 -m fusion.screen
python3 -m fusion.report
```
