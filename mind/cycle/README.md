# Timing helped locally and failed to transfer as a single rule

**The phase partition screen missed 2%.** The best complete phase path with hindsight saved 0.98414% of the original charge over the best reference. The reference included the prior delayed reader, simpler predictors and an exhaustive search over bit lags without phase. On 144 home queries the loss fell from 156,672.48 to 147,266.32 raw bits. The denominator was 955,779.38 bits, including program and step charges. The raw reduction as a share of the original pool prediction loss was 5.77%. Even relative to the original pool alone the charged opportunity was only 1.65567%. This family was omitted.

## Timing or generality?

| How the identity was selected | Charged savings | Paired 95% interval |
| --- | ---: | ---: |
| Best path on each query, with hindsight | +0.98414% | [+0.91853%, +1.04952%] |
| Best path on the same home's earlier support | +0.97808% | [+0.91212%, +1.04380%] |
| Best path on eight other homes' supports | −0.30363% | [−0.50316%, −0.10351%] |
| Best single path across all nine queries, with hindsight | 0.00000% | [0, 0] |

Each comparison selects separately from the original and expanded sets. The last two rows are an [exploratory follow-up](PORTABILITY.md) after the [initial screen](SCREEN.md). No new learner saw an outcome or selected identity. All individual queries and their earlier supports used separate, empty recipients. The original four-generation checkpoints supplied the reference learner only.

**All 85 hindsight phase wins used multiples of eight.** So did all 92 phase choices on the earlier local supports. Removing such periods eliminated all benefit. Scrambling phases independently within each block also eliminated all benefit. Indices divisible by eight are consistent with the exposed streams' storage structure. The other-home choice differed from its reference in just 12 of 144 folds. It selected a 16-tick cycle conditioned on the previous same-phase bit there. The other 132 folds kept delayed AdaGrad. It lost on seven seed means, tied on nine and won on none. Forcing one identity on all nine queries kept delayed AdaGrad in both sets for every seed, even with hindsight.

The first two rows compare against locally chosen references. For a direct comparison on identical query visits, choosing the expanded path on other homes instead of the local support cost an extra 1.28428% [1.03128%, 1.53646%]. This comparison gives the local option extra same-home supervision. It measures the value of matching the source to the destination under the stated rule. It cannot establish how well a genuinely adaptive policy might combine several sources.

| Home | Hindsight savings | Same-home forward savings |
| --- | ---: | ---: |
| Speech | 1.19625% | 1.20216% |
| ECG | 2.07189% | 2.07189% |
| EEG | 0.00545% | 0% |
| Weather | 1.76882% | 1.76882% |
| Microscopy | 0.07822% | −0.09838% |
| Astronomy | 1.50157% | 1.50157% |
| Seismogram | 2.14857% | 2.26736% |
| Satellite | 0% | −0.01603% |
| Multilingual | 0% | 0% |

Leaving one home out of the pooled hindsight calculation gave 0.8278% to 1.1110%. The two stronger homes cannot be used to change the pooled gate. The deterministic count predictors share input and scores across seeds. Seed intervals measure only changes in the seeded native and scrambled controls, conditional on the nine streams. They do not represent 144 independent domains. Each interval uses seed ratios whereas the principal percentage pools costs.

## Cost and verification

The external judge evaluated 184,320 paths including references. All 640 quantized prediction traces within each visit had distinct digests. Each counter read its strict prefix only, as independently checked against a direct chronological implementation for all 637 non-native paths. The costly search is an opportunity calculation. It is absent from the recipient. An individual two-mode rule would require at least seven bits for a period index and one mode bit. At 256 private cells, two 16-bit counters each would take 1 KiB. Neither cost is charged in the optimistic comparison.

The 288 support and query visits and independent restart required 29,624,064 physical neuron steps, 277.51 CPU seconds and 88.85 elapsed seconds. The native references were evaluated twice with different wire scheduling and checked for identical state. Mid-fragment restart reproduced all 952 further packets. The later portability comparison used only existing costs.

[Registered screen](SCREEN.md) · [Summary](results/summary.json) · [Visits](results/visits.csv) · [Loss matrix](results/losses.npz) · [All 144 portability folds](results/portability.json) · [Reproduction](../predictive/REPRODUCE.md)
