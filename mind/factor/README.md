# Can another domain teach a useful order for generating observations?

**Factor added 0% charged savings in 144 visits.** Its early advantage over retraining from scratch reversed during the query. The strongest finding is a limit on what graph search can achieve under these counting rules. Even a judge that sees every answer and chooses any legal fixed graph could save at most **0.4134%** of the charge on this sample.

The [registered opportunity tests](SCREEN.md) both required at least 2%. We omitted the family. All results are exploratory on previously used queries from nine familiar domains. Both fresh pairs, development newcomers and sealed tests remain reserved.

## What traveled between domains

[Horizon](../horizon/README.md) learned to group histories that predict changes several steps ahead. A simpler memory using recent changes outperformed it. Here the training procedure learned which positions within a short group of changes could help explain other positions. Only the graph traveled. The counts stayed private.

The [judge](../judge/factor.py) considered seven widths from two to eight bits. It searched exactly over directed acyclic graphs with up to two parents per position. Each graph described a joint probability for the group. A position could have a parent that would arrive later. To predict a bit, the recipient summed the probabilities of **every completion consistent with the bits already seen**. The [streaming check](direct.py) received the next bit only after making that forecast. A complete group could update the counts.

## What changed during adaptation

The [paired comparisons](results/RESULTS.md) use 16 sandbox seeds. Eight historical panels appear twice each. Each panel uses one 128-byte segment from each of eight other domains. The historical Local reference uses the same volume from the destination. The following rates cover the full 200-byte query. Positive differences favor Factor. Student 95% intervals across nine paired home means are descriptive because donors overlap and queries were reused.

| Predictor | Bits per byte | Factor savings | Home 95% interval |
|---|---:|---:|---:|
| Factor | 6.33688 | — | — |
| No dependencies | 6.56276 | +0.22588 | [−0.01391, +0.46567] |
| Relabeled graph | 6.40757 | +0.07069 | [−0.04094, +0.18232] |
| Delete later parents | 6.37515 | +0.03827 | [+0.01264, +0.06389] |
| Refit with earlier parents only | 6.34252 | +0.00564 | [−0.00201, +0.01329] |
| Two immediately preceding parents | 6.24960 | −0.08728 | [−0.22850, +0.05395] |
| Historical Local | 6.26308 | −0.07380 | [−0.22250, +0.07489] |
| Retrain every 32 complete groups | 6.29919 | −0.03769 | [−0.08929, +0.01392] |
| Mixture of five private controls | 6.21554 | −0.12134 | [−0.26765, +0.02496] |

Against retraining, Factor saved **0.28988** bits per byte in the first 25 bytes, saved 0.01205 in bytes 26–100 and cost **0.15688** more in bytes 101–200. The early and late signs survived every single-domain omission. Both home intervals include zero. Adding Factor to the full support menu changed no choice.

Of 1,337 edges across the paired graphs, 386 referred to later positions. Removing those edges hurt. Reoptimizing with only earlier parents recovered most of the difference. The [separate comparison](results/DIAGNOSTIC.md) found that permitting late parents saved 0.000395 bits per target in the training objective but cost 0.000187 more on the same objective applied to the query. The average mixed forecast favored Factor by 0.000705 bits per bit. The joint test failed.

![How four rounds of graph training affected loss and how early and late adaptation compared with eight controls](results/transfer.png)

The chronological mean prefix gains were +0.009586, −0.014610 and +0.002577 bits per byte. Of [2,520 acquisition orders](results/ORDER.md), 1,350 improved mean prefix loss from the first to the last round and only **22** sustained three positive nonshrinking gains. These orders reuse the same historical material. They do not count as independent trials. In [reset retention probes](results/RETENTION.md), accumulating four rounds saved 0.00895 bits per byte over the latest pair on early donor segments. Both excluded-domain checks failed, with intervals spanning zero.

## How far could a better search go?

These are upper bounds on charged savings. The judge gets free access to the answers, all 338 earlier alternatives and free fallback. A causal recipient has no such access.

| Choices granted to the judge | Pooled upper limit |
|---|---:|
| Best of 135 trained graph sets for the whole query | 0% |
| Switch among the same forecast paths at every bit | 0.20087% |
| Any legal fixed graph at each width and any initial width weights | 0.41339% |
| New legal graph at every complete group, one-unit final tolerance | 1.99811% |
| Same freedom with exact nearest final rounding | 1.77618% |

The [first two calculations](results/CAPACITY.md) compare actual forecasts. The [fixed-graph argument](DIAGNOSTIC.md) also covers structures never fitted during training. The [post hoc extension](results/ADAPTIVE.md) maximizes each group probability exactly, then allows for rounding and free incomplete tails. Its 1.99811% ceiling fell 18.14 bits short of the 19,192.03 bits required. **That ceiling is not an achieved gain.** It exceeded 2% when ECG, EEG, weather, microscopy or multilingual data were omitted separately. Those five reduced panels are inconclusive under the one-unit tolerance. The tighter nearest-rounding sensitivity calculation stayed below 2% in every omission.

These limits assume the same group alignment, count updates, factor probabilities and likelihood mixing. They leave open the possibility of improvement from learning a different probability model or composing predictions across longer spans. No equal-compute native trial qualified.

[Reproduce the study and check the costs](REPRODUCE.md) · [Research ledger](../CONTINUE_RESEARCH.md)
