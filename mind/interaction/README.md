# Hindsight gains disappear on the next fragment

**The two frozen forward tests lost to additive calibration on all nine home kinds.** With unrestricted hindsight on the query the 240 additional products did fit enough signal or noise to trigger a causal study. No fitted coefficient entered it. The [prospective decision](SCREEN.md) and [implementation](fit.py) were published before scoring.

On 144 visits the original pooled prediction cost 167,504.70 raw bits and 960,193.20 charged bits. The fitted additive model cost 152,336.13 raw bits. Adding directed interactions reduced this to 120,910.99. The incremental change was 18.76% of original raw bits and **3.27279%** of charged bits. The total reduction from pool was 4.85253% of charged bits. The denominator grants the larger policy for free. Storing those extra cross coefficients as float32 costs 7,680 bits per delivered policy, more than all 1,600 binary observations per visit.

For convex loss L at feasible w, the tangent gives a lower bound of L(w) − w·∇L(w) − 4‖∇L(w)‖₁, floored at zero. Subtract the pair's feasible loss from this lower bound for the additive fit, then floor at zero by nesting. Reverse the bounds to bound the maximum. The resulting interval for the **difference of optimal fixed fits** is [3.26545%, 3.97783%]. The lower bound exceeds 2%. This interval measures numerical optimization uncertainty. It cannot constrain all possible adaptive learners. All 144 unregularized pair and lagged fits hit the optimization limit on both support and query. So did 55 support and 59 query additive fits. All regularized fits converged. The numerical interval includes those optimization gaps, subject to ordinary floating-point precision.

## Alternative explanations

Each row below shows charged percentage savings from adding interactions relative to the corresponding additive predictor. Fixed support weights are tested on an independent recipient consuming the immediately following fragment. Lagged uses the same number of parameters. A paired interval varies seeds on these same nine kinds. The summary pools costs across visits, while intervals average seed-specific ratios equally.

| Comparison | Pooled savings | Paired 95% interval |
| --- | ---: | ---: |
| Query hindsight against additive | +3.27279% | [+3.22507%, +3.32056%] |
| Query hindsight against delayed | −0.02142% | [−0.07762%, +0.03478%] |
| Earlier unpenalized fit against additive | −5.76714% | [−6.28549%, −5.24847%] |
| Earlier penalized fit against additive | −0.53469% | [−0.65679%, −0.41251%] |

A delayed signal performing similarly, and a sign reversal out of sample, implicate fitting capacity. These comparisons do not show that contemporaneous coupling is useful. A relative gain of 0.09421% against uncalibrated pool in the penalized forward check is insufficient to distinguish a cross effect from simpler calibration.

| Home kind | Lower % | Upper % | Fitted % | Forward % | Penalized forward % |
| --- | ---: | ---: | ---: | ---: | ---: |
| Speech | 2.8496 | 3.3419 | 2.8820 | −4.2357 | −0.2414 |
| ECG | 3.7974 | 4.5288 | 3.7978 | −11.1125 | −1.5670 |
| EEG | 3.4905 | 5.4772 | 3.4928 | −6.4910 | −0.4662 |
| Weather | 3.3475 | 4.8248 | 3.3584 | −4.3901 | −0.3097 |
| Microscopy | 4.0635 | 4.7588 | 4.0639 | −6.2338 | −0.2845 |
| Astronomy | 3.1627 | 3.5953 | 3.1804 | −4.9767 | −0.6078 |
| Seismogram | 2.1175 | 2.1708 | 2.1178 | −2.4615 | −0.1379 |
| Satellite | 3.5926 | 4.0364 | 3.5937 | −8.0775 | −1.1610 |
| Multilingual | 3.1128 | 3.3121 | 3.1129 | −4.3886 | −0.0993 |

Total work was 29,491,200 neuron steps including independent baseline replay, 533,770 solver evaluations including final gradient checks and 864 forward scores. It took 158.07 seconds at 552.73 CPU seconds. The external fits use continuous log odds. The [causal study](../coupled/PLAN.md) uses the native wire and charged programs. See [all rows](results/home.csv), [summary and solver counts](results/summary.json) and [reproduction](../coupled/REPRODUCE.md).
