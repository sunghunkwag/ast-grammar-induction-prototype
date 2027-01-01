# Learning a transferred predictor's errors

**The [screen](SCREEN.md) failed.** Adding transferred filters saved **5.62 bits** with hindsight across 144 queries. The charged saving was **0.000585%**, far below the 2% cutoff of 19,189.34 bits. Only one speech query improved. Choosing on earlier support changed **zero of 144** query forecasts. The study stopped before training a new native learner.

## What the gate measured

Each filter predicted a bit from 1, 4 or 16 signed lags among the preceding 64 raw bits. A fresh local worker learned the error stream. When the filter predicted one, the [judge](../judge/innovation.py) complemented the worker's probability code to recover a raw forecast. The observed raw bit and the error bit received exactly the same probability. The filter changed the worker's subsequent history and memory updates.

The reference offered four original forecasts, two fresh readouts on unchanged bits and the same two readouts for each local filter. The expanded set added six paths fitted on the other eight homes. The matched null shuffled their lag coordinates. Local and transferred fits each used 1,024 training bytes. Each choice covered an entire 200-byte query. The forward check chose on a separate 200-byte support beginning at byte 5,225, then scored the query at 5,425 with fresh recipients.

Hindsight loss fell from 158,751.89 to 158,746.28 bits. This saved 0.00337% of the pool's 166,778.44 raw bits. The registered denominator was 959,466.94 bits after adding 5,504 program bits and 51,200 steps at 1/65,536 bit per step per query. Search, transformation and fallback were free. The paired 95% interval for charged savings was [−0.00066%, +0.00183%] over 16 seeds and [−0.00080%, +0.00197%] over eight donor panels, each repeated twice.

## What transferred

Positive values favor the first choice. The forward comparisons below use the common charged denominator and paired 95% seed intervals.

| Support-selected comparison | Saving | Interval | Changed query trajectories |
| --- | ---: | ---: | ---: |
| Expanded vs reference | 0% | [0, 0] | 0/144 |
| Expanded vs reference, fresh workers only | −0.00298% | [−0.01863%, +0.01267%] | 2/144 |
| Transferred filters vs local filters | −0.63879% | [−0.72285%, −0.55467%] | 127/144 |
| Transferred filters vs unchanged bits | −0.23805% | [−0.31311%, −0.16294%] | 144/144 |
| Transferred filters vs shuffled filters | +2.20423% | [+1.83084%, +2.57797%] | 144/144 |

The transferred options supplied 808 distinct new query trajectories when counted within visits. The full support search selected none of them. Reference, expanded and shuffled searches all averaged 5.53055 bits per byte at 200 bytes. Their advantage over delayed AdaGrad (+0.19087%) was already available without the transferred filters. In isolation, local filters beat unchanged input by 0.40074% [0.35743%, 0.44404%]. Transferred filters beat unchanged input on speech and ECG only. These intervals describe nine familiar homes and shared training panels. No newcomer or sealed kind participated.

## Why a lower error rate was insufficient

The [secondary diagnostic](DIAGNOSTIC.md) was registered before inspecting the screen results. Moving from one to 16 transferred lags changed 17.78% of sign decisions and reduced the error rate from 30.55% to 29.91%. A private count learned that imbalance slightly more cheaply, from 6.92058 to 6.89252 bits per byte. The native delayed readout **worsened** from 6.04475 to 6.14658. It cost 5.87321 on unchanged bits.

The diagnostic then used the first 256, 512, 768 and 1,024 bytes of each other home. Each cell below averages the private count's cumulative rates at 25, 100 and 200 bytes. Lower is better.

| Transferred lags | Generation 1 | Generation 2 | Generation 3 | Generation 4 |
| --- | ---: | ---: | ---: | ---: |
| 1 | 6.93590 | 6.93590 | 6.93590 | 6.93590 |
| 4 | 6.91692 | 6.94332 | 6.98779 | 6.98121 |
| 16 | 6.94522 | 6.96164 | 6.95086 | 6.95160 |

The one-lag sign never changed. Deeper filters changed signs without sustained improvement. Each destination had one deterministic sequence per depth. This intervention measured the count alone. The [calibration follow-up](../calibration/SCREEN.md) keeps raw inputs intact and asks whether disagreement predicts unreliable forecasts.

## When the difference appeared

A [post hoc comparison](WINDOWS.md) retained the frozen support choices and decomposed the cumulative losses into three [nonoverlapping windows](results/WINDOWS.md). Transferred filters saved 0.10845 bits per byte versus untransformed fresh workers over the initial 25 bytes. Only three of nine home means improved. Omitting one home at a time gave a range from −0.05791 to +0.16149. By bytes 101–200 the same comparison cost an extra 0.15231 bits per byte. The local alternative used 1,024 earlier bytes from that destination. It beat the transferred filters in each aggregate window. These results do not imply that a newcomer already has that local history.

![Comparison on three disjoint windows](results/windows.png)

## Work and evidence

The main run used 290 fits over 2,227,200 rows and 4,609,600 switch decisions. It priced 6,912 trajectories, 6,764 distinct within fragments. Both byte-81 restarts reproduced 952 remaining packets each. Including those checks, the run used **177,212,928 neuron steps**, 822.70 CPU seconds and 284.55 elapsed seconds.

The separate diagnostic reconstructed 288 fits and added 36, with 5,184 coefficient refits and 4,780,800 scored positions. It used **zero additional native steps**, 10.17 CPU seconds and 10.21 elapsed seconds.

[Full comparisons and home results](results/RESULTS.md) · [Screen receipt](results/summary.json) · [Path archive](results/paths.npz) · [Diagnostic receipt](results/signs.json) · [Sign archive](results/signs.npz) · [Verification and reproduction](REPRODUCE.md)
