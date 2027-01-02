# Can an improved fixed event model clear the gate?

With free fallback, the relaxed fixed law has a conservative wire ceiling of **0.969625%**, below the 2% requirement. The [primary decision](RESULTS.md) uses only the trained foreign predictor. A large ceiling alone cannot justify implementation.

Values are percentages of the original charged cost. Every visit can choose the best width for the whole query after disclosure. The private distribution of values within each event stays fixed. Excluding a destination removes it only from scoring.

| Included | Free event ideal | Free event wire | Free novelty ideal | Free novelty wire | Fixed ideal | Fixed wire |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All | 7.439507% | 7.828262% | 0.216040% | 0.777582% | 0.355822% | 0.969625% |
| Omit Speech | 7.552157% | 7.947143% | 0.242750% | 0.771774% | 0.399814% | 1.055538% |
| Omit ECG | 8.069418% | 8.451376% | 0.219462% | 0.779789% | 0.376916% | 0.989027% |
| Omit EEG | 7.454441% | 7.854146% | 0.243032% | 0.874734% | 0.400279% | 1.090771% |
| Omit Weather | 7.258736% | 7.656236% | 0.187381% | 0.711136% | 0.336912% | 0.911167% |
| Omit Microscopy | 8.185656% | 8.569911% | 0.241731% | 0.870052% | 0.398136% | 1.084932% |
| Omit Astronomy | 7.173627% | 7.564622% | 0.243728% | 0.832687% | 0.363914% | 0.919841% |
| Omit Seismogram | 6.576587% | 6.966434% | 0.245075% | 0.791620% | 0.403643% | 1.006207% |
| Omit Satellite | 7.210605% | 7.594770% | 0.082565% | 0.596418% | 0.228323% | 0.799443% |
| Omit Multilingual | 7.458045% | 7.833430% | 0.238670% | 0.769610% | 0.294084% | 0.868522% |

## Ideal and rounded limits

Free event grants the correct leaf for every completed group. Free novelty grants the correct first-appearance decision but keeps the trained return distribution. For a partial group choose the best compatible mass under the same freedom. These calculations can reveal much of an answer at narrow widths.

The fixed relaxation permits a separate distribution over leaves for each encountered context and set of occupied leaves, allowing every fixed four-node table. Use the empirical event frequencies within each such cell. These maximize the ideal likelihood on complete groups because the within-event factors are fixed. Grant free event choice on the partial tail. The [registered calculation](../CAPACITY.md) also bounds member rounding by adding 1/65,536 to every group probability and applying the tangent of the shifted log likelihood at the empirical frequencies. Each cell's correction is bounded above by its largest gradient coordinate minus its frequency-weighted mean. Integer divisions round these terms outward in units of 10⁻¹⁵ nats. Products are exact integers and decimal log bounds use 48 digits.

The wire allowance uses one grid unit of error for member codes and one for the final Bayesian mixture of rounded paths. Subtract 0.037 bits from each shifted loss floor, multiply by 15/16, then subtract 0.038 including tariff tolerance. Exact prefix products verified the posterior condition at 129,600 mixture decisions. Its extension to hypothetical fits is conditional on that tolerance. No ceiling here covers changing private token generation or learning new branch probabilities during a query.

[Implementation](../capacity.py) · [Coverage and compute](EVENTS.md)
