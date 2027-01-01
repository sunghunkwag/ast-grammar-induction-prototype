# Choosing between inherited and private predictions one neuron at a time

**The resident masks missed the [registered 2% cutoff](SCREEN.md).** Even with the answers available to the judge, choosing one mask for each context saved **0.55559%** of the original charged cost. All 144 queries improved, so free fallback and the signed comparison gave the same result. The saving was 5,329.23 bits. Qualification required 19,183.98 bits. The study stopped before implementing a native learner.

The main limitation was visible in two controls. In hindsight, grouping ticks by random events came close to grouping them by which bank had been winning. When the judge had to choose masks from eight other homes before seeing the query, those masks lost to the original pool on every home and all 16 seed means.

## What changed

The [previous study](../specialize/README.md) chose a whole bank or a local count estimate. This screen let each of eight resident pairs make a different contribution. It used later fragments and a different reference, so the difference between the two headline percentages cannot isolate the effect of finer selection.

For each of the 16 [generation-four coupled checkpoints](../coupled/results/states.csv), separate empty recipients read a 200-byte support starting at byte 4,025 and a 200-byte query starting at byte 4,225 on each of nine familiar streams. Each bit had 256 possible forecasts. An eight-bit mask selected the prediction and hiring weight together from either the inherited neuron A or its private counterpart B in each slot. The judge divided the weighted sum by the selected weights' sum and rounded to a 16-bit probability. For all A and all B it used the exact native codes after checking agreement within one unit.

The context recorded the previous seven outcomes of the competition between the two banks, newest first. A one meant B had assigned higher probability to the disclosed bit. Ties and missing history counted as zero. The judge picked one mask per context to minimize cumulative query loss, breaking ties toward the lowest mask. The banks continued their original updates. Neither the masks nor their scores entered the learner.

## Hindsight comparisons

For each query the reference took the smallest **whole-query** loss among four native forecasts, the best single mask and the best choice between whole banks per context. The contextual masks reduced this sum from **158,412.64 to 153,083.41 raw bits**. That saved 3.20053% of the pool's raw loss. The registered denominator was **959,199.19 bits**, including 166,510.69 raw pool bits plus 5,504 program bits and 51,200 neuron steps at 1/65,536 bit per step for each query.

Positive savings favor the contextual masks. Point estimates pool costs across queries. The paired 95% Student intervals use 16 seed percentages, each covering the same nine homes. They quantify variation between seeds on fixed fragments. The 144 queries share their source data.

| Comparator | Raw loss in bits | Charged saving | Paired 95% interval |
| --- | ---: | ---: | ---: |
| Best reference per query | 158,412.64 | +0.55559% | [+0.52635%, +0.58478%] |
| Original pool | 166,510.69 | +1.39984% | [+1.36895%, +1.43069%] |
| Delayed AdaGrad | 161,174.97 | +0.84357% | [+0.78503%, +0.90202%] |
| Inherited A alone | 169,834.35 | +1.74635% | [+1.67335%, +1.81925%] |
| Private B alone | 182,525.53 | +3.06945% | [+2.94447%, +3.19455%] |
| One mask per query | 166,764.68 | +1.42632% | [+1.39250%, +1.46010%] |
| Whole bank per context | 159,081.21 | +0.62529% | [+0.60465%, +0.64589%] |
| Masks indexed by past raw bits | 153,052.80 | −0.00319% | [−0.02913%, +0.02276%] |
| Masks indexed by random events | 153,336.31 | +0.02637% | [−0.00590%, +0.05865%] |

The A-only and B-only comparisons use the [visit records](results/visits.csv) and the same paired calculation. The last two rows are diagnostics with equal search capacity. Both intervals include zero. Each query occupied an average of 122.53 of 128 competition contexts, with roughly 13 ticks per occupied context across the panel. All 256 constant masks gave distinct forecast sequences within every query. Choosing among that many alternatives on short histories leaves considerable room to fit chance variation.

## Choosing masks before disclosure

The fixed rule minimized losses summed over the other eight homes' supports. The own-support rule used the destination's earlier fragment. The random-source control learned masks on independently generated binary contexts and applied them to the real competition history. The whole-bank control restricted the other-home fit to all A or all B in each context.

The adaptive rule started with the other eight supports' mean costs. After each 200-bit block it added the local losses of **all 256 masks**, including choices it had passed over, before selecting for the next block. A local-only control started with zero costs and therefore chose A on every tie. Positive values below favor the first rule.

| Forward comparison | Charged saving | Paired 95% interval |
| --- | ---: | ---: |
| Other homes vs pool | −0.17171% | [−0.20596%, −0.13742%] |
| Other homes vs delayed AdaGrad | −0.72798% | [−0.77222%, −0.68376%] |
| Other homes vs whole banks from those homes | +0.08928% | [+0.05835%, +0.12027%] |
| Other homes vs random source | +0.26731% | [+0.21507%, +0.31960%] |
| Other homes vs own support | −0.10256% | [−0.14103%, −0.06398%] |
| Own support vs pool | −0.06915% | [−0.10382%, −0.03456%] |
| Adaptive vs fixed other-home masks | +0.12565% | [+0.09769%, +0.15358%] |
| Adaptive vs local-only updates | +0.08454% | [+0.06514%, +0.10394%] |
| Adaptive vs pool | −0.04606% | [−0.07946%, −0.01266%] |
| Adaptive vs delayed AdaGrad | −0.60233% | [−0.64906%, −0.55566%] |
| Local-only updates vs pool | −0.13060% | [−0.15904%, −0.10216%] |

The donor prior and local updates each helped relative to their respective controls. Combined, they still trailed the pool. The inherited neuron supplied 61.92% of resident choices with hindsight, 71.63% under the fixed other-home masks and 70.01% under adaptation. These fractions count individual slots, independent of their voting weights.

| Home | Hindsight vs reference | Other homes vs pool | Adaptive vs pool |
| --- | ---: | ---: | ---: |
| Speech | 0.6208% | −0.0272% | −0.0294% |
| ECG | 0.6391% | −0.2116% | −0.0480% |
| EEG | 0.6957% | −0.0990% | −0.0901% |
| Weather | 0.4495% | −0.0024% | +0.0699% |
| Microscopy | 0.4607% | −0.3392% | +0.1049% |
| Astronomy | 0.2386% | −0.1915% | +0.0091% |
| Seismogram | 0.4298% | −0.0135% | −0.0069% |
| Satellite | 0.7545% | −0.0138% | +0.0222% |
| Multilingual | 0.7104% | −0.6665% | −0.4325% |

Only the mask fit held out the destination. The original checkpoints had seen earlier segments from all nine homes. No development newcomer or sealed panel entered this screen. The hindsight bound covers fixed masks on these contexts and trajectories. It does not cover changing the underlying neural updates or establish transfer to unseen kinds.

## Costs and checks

The gate waived the cost of 128 eight-bit instructions per query. A full table would require **1,024 bits** per query, or 147,456 bits across this panel. The comparable whole-bank table needs 128 bits and a single mask needs eight. A dense running table of 128 × 256 binary64 losses takes 256 KiB, separate from the instructions.

The [judge](../judge/graft.py) computed **117,964,800 mask forecasts** across 288 fragments. It accumulated **412,876,800 mask losses** across two support tables, three query tables and two adaptive rules per seed and home. These operations were additional to 29,491,200 physical neuron steps. The native worker's 14,752-bit program accounting was checked separately from the favorable common charge used for the gate.

The [observer](observer.c) and an independent ordinary execution matched all 27 original forecast codes per tick and the final state. At seed 16, speech support resumed after 81 bytes and reproduced all 952 subsequent packets and the split-run final state. The uninterrupted and split states matched after synchronized re-entry. Restart checks added 132,864 steps, bringing the total to **29,624,064 steps**, 262.37 CPU seconds and 88.83 elapsed seconds.

## Reproduction

From `mind`, use the [reference toolchain](../coupled/REPRODUCE.md) to build both binaries. The [verifier](verify.py) checks source, executable and evidence hashes, recomputes the [summary](results/summary.json) and checks the threshold using rational arithmetic on recorded costs. This audit needs no private checkpoints or raw streams.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
make -f graft/Makefile build/coupled build/graft-observer
python3 -m unittest discover -s tests -p test_graft.py
python3 -m graft.verify
```

The [cost archive](results/costs.npz) stores the 256 full-query mask totals and, for each context, the A, B and minimum losses. These aggregates allow the decision to be repriced. Reconstructing every mask choice and forward update requires a fresh measurement.

For that measurement, use a separate checkout with the nine verified home streams, all 16 original coupled checkpoints and matching control receipts from the [reproduction guide](../predictive/REPRODUCE.md). Run `python3 -m graft.screen` followed by `python3 -m graft.verify`. The screen writes new results and timings.
