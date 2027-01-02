# Can refitting the graph weights reach 2%?

With free fallback, the fixed graph has a conservative wire ceiling of **0.738235%**, below the requirement. The [primary decision](RESULTS.md) uses only the trained foreign predictor. These ceilings use the answers.

Percentages use the original charged denominator. Select the best width for each query after disclosure, keep the same private proposals and allow fallback to Base. Omissions change scoring only. The first four columns give upper bounds on possible savings. The last gives a lower bound on savings achievable by a hindsight fit in the ideal unrounded model.

| Included | Free ideal | Free wire | Fixed ideal | Fixed wire | Ideal witness |
| --- | ---: | ---: | ---: | ---: | ---: |
| All | 2.070582% | 2.702206% | 0.134098% | 0.738235% | 0.134097% |
| Omit Speech | 2.324048% | 2.954699% | 0.150513% | 0.828604% | 0.150513% |
| Omit ECG | 2.319149% | 3.026597% | 0.150195% | 0.826857% | 0.150195% |
| Omit EEG | 2.223536% | 2.840819% | 0.150648% | 0.776413% | 0.150648% |
| Omit Weather | 2.082808% | 2.712298% | 0.113281% | 0.696305% | 0.113281% |
| Omit Microscopy | 2.294160% | 2.957670% | 0.150115% | 0.826414% | 0.150115% |
| Omit Astronomy | 1.893291% | 2.513131% | 0.100233% | 0.662712% | 0.100232% |
| Omit Seismogram | 1.898013% | 2.469463% | 0.152177% | 0.659585% | 0.152177% |
| Omit Satellite | 1.760266% | 2.372818% | 0.151296% | 0.708109% | 0.151296% |
| Omit Multilingual | 1.833698% | 2.465025% | 0.088301% | 0.657043% | 0.088301% |

## Ideal and rounded limits

Free selects the best proposal on each group, including the partial tail. Fixed gives each of 16 contexts its own unrestricted probability vector for each width and query. For each context, maximize the sum of log probabilities of the observed completions. Pairwise conditional gradient steps give an interior witness on a grid with denominator 2²⁶. Concavity bounds further improvement in nats by the largest gradient coordinate minus the number of groups in the cell. Round each gradient term up in units of 10⁻¹⁵ nats and use integer products with 48-digit outward logarithm bounds. Across all 144 home and width combinations the largest ideal gap was 0.002356 bits.

For the wire floor add 1/65,536 to each group probability before optimizing. The [rounding inequalities](../../copula/results/WIRE.md) then subtract 0.037 bits, multiply by 15/16 and subtract 0.038 including tariff tolerance. Exact integer prefix products verified the one-unit posterior tolerance on 129,600 query decisions. The extension to hypothetical fits requires the same tolerance. These bounds leave open adaptive context weights beyond the fixed model and changes to the five proposals or private state.

[Implementation](../capacity.py) · [Coverage and compute](EVENTS.md)
