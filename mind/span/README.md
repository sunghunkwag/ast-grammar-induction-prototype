# Learning how far changes spread across a group

**The transferred transition law improved zero of 144 visits** against the registered reference, even with hindsight, four strengths, 32 widths and free fallback. The 2% gate failed. Adding the full-strength foreign model to support selection changed zero decisions. Omit this mechanism.

## A repeated transition instead of a fixed starting distribution

The [graph study](../edges/README.md) showed a short-lived advantage over online refitting. Here a recipient predicts a joint event. It ranks positions by how frequently their bits have changed across earlier groups. The highest rank that changes is the span. Given that span, lower ranks may change freely and higher ranks must stay fixed. The model conditions on the bits already seen in each group before forecasting the next one.

The recipient maps the span into its own distribution of past spans. Ties can overlap multiple quartiles. The other homes supply a four by four transition matrix linking the last observation's quartile to the next one. The model uses that matrix repeatedly, leaving the rank order, scale, observations and inferred width private. The [protocol](SCREEN.md) specifies the probability calculation and first-group behavior.

## What actually helped?

The [full comparison](results/RESULTS.md) uses 16 paired seeds on nine familiar homes. Lower cumulative loss is better. Each row stands alone except the final support-selected menu.

| Method | 25 bytes | 100 bytes | 200 bytes |
| --- | ---: | ---: | ---: |
| Uniform quartiles with private adaptive ranks | 6.26652 | 5.51065 | 5.38387 |
| Learned foreign transitions | 6.25357 | 5.50143 | 5.37823 |
| Privately refitted transitions | 6.22127 | 5.45503 | 5.31080 |
| Uniform quartiles with reversed ranks | 5.39812 | 5.13241 | 5.15044 |
| Full menu chosen on preceding support | 5.51222 | 5.02435 | 4.91959 |

The foreign matrix saved 0.00564 bits per byte over uniform at the endpoint. Against private refitting it lost 0.03231 in the first 25 bytes, 0.05110 in the next 75 and 0.08846 in the final 100. Every paired seed mean favored private refitting in all three windows. The last window's panel interval for transfer was [−0.09015, −0.08677]. The eight donor panels share the same observations across destinations.

Adding all six controls to the earlier graph menu saved 0.09566% of the original charge. [All 32 changed choices](../edges/results/CHOICES.md) came from a fixed reversal of the ranks that leaves bit arrival order unchanged. Satellite contributed 915.26 of 917.43 bits saved, speech the rest. A useful ordering on one encoded stream cannot establish general transfer. Repeated historical training gave adjacent mean prefix savings of +0.002143, −0.001384 and −0.000071 bits per byte. Round two was best.

## Could a better optimizer rescue this model?

A [secondary calculation](results/CAPACITY.md) lets each width and query have its own optimal transition matrix. The unrounded model with uniform quartiles and the same adaptive ordering serves as reference. Its exact likelihood factors permit a conservative integer bound of **88.56 bits per query on average**, or **1.32959%** of the original charge. The mean numerical upper estimate for the width mixture was much tighter at 32.47 bits. Single-home omissions gave conservative limits of 0.87385% to 1.43767%. The bound compares ideal unrounded sequence probabilities. It does not apply to a different ranking method, emission rule or arbitrary wire quantization. The original 0% screen used rounded outputs and a stronger fallback menu.

No new native training or unseen exam qualified. See [the code and mathematical argument](CAPACITY.md), [price archive](results/paths.npz), [primary receipt](results/summary.json) and [reproduction guide](../edges/REPRODUCE.md).
