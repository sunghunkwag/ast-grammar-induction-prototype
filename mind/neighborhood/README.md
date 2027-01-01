# Can a shared distance function improve private memory?

**The borrowed distance helped, but the screen missed the [registered 2% cutoff](SCREEN.md).** Adding the donor weights and a donor–local blend to a strong set of private alternatives saved **0.27862%** of the charged cost with hindsight. The paired 95% seed interval was **[0.26256%, 0.29462%]**. The decision was to omit the native implementation of this family.

The clearest forward result came from updating the choice every 200 bits. With earlier experience from eight other homes, this rule saved **0.35008%** over the same procedure restricted to the reference options and **0.26006%** over an equally large set with shuffled donor weights. Both differences were positive in all 16 seed means.

**All 16 native seeds supplied the same learned vector of lag scores.** Native predictions and seeded permutations could vary. The seed intervals therefore describe variability conditional on one donor prior and nine familiar streams. They cannot establish replication across independently learned distance functions. The separate [generation intervention](HISTORY.md) asks whether additional home experience improved that vector. Its [findings](FINDINGS.md) do not affect this decision.

## What the recipient could borrow

The [previous screen](../graft/README.md) chose among individual neural forecasts. Here the shared information defined which private experiences were similar. For every [generation-four checkpoint](../coupled/results/states.csv) and home, separate empty recipients read 200 bytes of support starting at byte 4,425 and 200 bytes of query starting at byte 4,625. No history or retrieved label crossed between recipients.

The [judge](../judge/neighborhood.py) formed a key from the preceding 64 bits, padding missing history with zeros. At each tick it looked up only earlier keys and their already disclosed outcomes. The distance summed weights at lags where the keys differed. Every 200 bits the private metric recomputed squared lag correlations from completed observations with full histories. It used uniform weights when there was no signal. The borrowed metric used the donor's 64 frozen lag scores. The combined metric averaged the normalized donor and private vectors equally. Each metric allocated 256 integer units across the lags.

An earlier observation at distance `d` received weight `2^(-d/h)`. Eight widths from 1 to 128 by doubling, four prior masses of 0.25, 1, 4 and 16, and two prior probabilities, the current pool forecast or ½, gave **64 paths per metric**. The [retrieval code](retrieve.py) rounded the resulting probabilities once to the native 16-bit format.

| Choices available for a whole query | Paths | Hindsight loss in bits |
| --- | ---: | ---: |
| Reference with four native forecasts plus uniform and private retrieval | 132 | 154,579.78 |
| Reference plus borrowed and combined retrieval | 260 | 151,912.58 |
| Reference plus shuffled donor weights and their equal blend with private weights | 260 | 153,851.78 |

The native choices were pool, delayed AdaGrad, transferred A and private B. The judge chose one complete path per query with free fallback. The enlarged set improved 136 of 144 visits. Its **2,667.20 bits** saved amounted to 1.62039% of the original 164,602.09 raw pool bits. The gate used 957,290.59 bits, including 5,504 program bits and 51,200 steps at 1/65,536 bit per step per query. It would have taken 19,145.81 bits to qualify.

## How much did the lag weights matter?

Positive savings favor the first option. Percentages use the common pool charge. The estimates pool losses, while two-sided 95% Student intervals use 16 paired seed percentages. Each single-metric comparison below grants both sides their best kernel for each query.

| Hindsight comparison | Saving | Paired 95% interval |
| --- | ---: | ---: |
| Enlarged vs pool | +1.32556% | [+1.27748%, +1.37347%] |
| Enlarged vs delayed AdaGrad | +0.78204% | [+0.71578%, +0.84812%] |
| Enlarged vs shuffled enlargement | +0.20257% | [+0.17813%, +0.22698%] |
| Shuffled enlargement vs reference | +0.07605% | [+0.05126%, +0.10081%] |
| Borrowed vs uniform | +0.51218% | [+0.49253%, +0.53176%] |
| Borrowed vs private | +0.27582% | [+0.26699%, +0.28465%] |
| Borrowed vs shuffled donor | +0.56166% | [+0.51661%, +0.60667%] |
| Equal blend vs private | +0.23231% | [+0.22501%, +0.23960%] |
| Equal blend vs shuffled blend | +0.19060% | [+0.16323%, +0.21798%] |
| Equal blend vs borrowed | −0.04351% | [−0.05028%, −0.03676%] |

The borrowed weights alone did slightly better than the equal blend. The shuffled enlargement also gained over the reference, showing that expanding the search could help even after disrupting the lag assignments.

## Forward selection and adaptation

The fixed rules chose the lowest support loss on the other eight homes or on the destination's own earlier fragment. The adaptive rule began with mean costs from the other eight supports. It then added all candidate losses after each completed 200-bit block and chose again for the next block. The local-only rule began with zero costs, so its first exact tie favored pool. Each procedure ran separately on the reference, enlarged and shuffled sets.

| Cumulative raw bits per byte | 25 bytes | 100 bytes | 200 bytes |
| --- | ---: | ---: | ---: |
| Pool | 6.5922 | 6.0493 | 5.7154 |
| Delayed AdaGrad | 6.5028 | 5.8770 | 5.5347 |
| Transferred A | 6.5376 | 6.0801 | 5.8149 |
| Private B | 6.9641 | 6.6188 | 6.2908 |
| Fixed on eight other homes, enlarged | 6.4879 | 5.7903 | 5.3582 |
| Fixed on own support, enlarged | 6.4497 | 5.7769 | 5.2952 |
| Adaptive, reference | 6.5510 | 5.8535 | 5.4458 |
| Adaptive, shuffled enlargement | 6.5741 | 5.8790 | 5.4159 |
| Adaptive, enlarged | 6.4879 | 5.7950 | 5.3294 |
| Local-only updates, enlarged | 6.5922 | 5.8756 | 5.3739 |

The own-support choice had the lowest mean raw loss here. It had access to earlier labels from the destination. The other-home choice held out the destination only when selecting the path. The shared donor itself had learned from earlier portions of all nine streams.

Each cell gives the charged saving at 200 bytes and its paired 95% interval, in percent. The reference and shuffled comparisons use the same selection rule on both sides.

| Enlarged set | vs reference | vs shuffled | vs pool | vs delayed AdaGrad |
| --- | ---: | ---: | ---: | ---: |
| Fixed on other homes | +0.4341 [0.4087, 0.4596] | +0.2177 [0.1438, 0.2918] | +1.0744 [1.0258, 1.1228] | +0.5309 [0.4632, 0.5984] |
| Fixed on own support | +0.3667 [0.3224, 0.4111] | +0.2583 [0.2287, 0.2878] | +1.2639 [1.2166, 1.3110] | +0.7204 [0.6526, 0.7880] |
| Adaptive | +0.3501 [0.3229, 0.3772] | +0.2601 [0.2163, 0.3038] | +1.1611 [1.1091, 1.2128] | +0.6175 [0.5488, 0.6861] |
| Local-only updates | +0.2378 [0.2113, 0.2643] | +0.1583 [0.1323, 0.1844] | +1.0273 [0.9862, 1.0682] | +0.4837 [0.4256, 0.5418] |

Updating improved on the fixed other-home rule by 0.08662% [0.06958%, 0.10366%]. Initializing with other-home losses improved on local-only updates by 0.13380% [0.10941%, 0.15812%]. These comparisons can exceed the gate's incremental gain because the forward reference also has to choose before seeing the query.

| Home | Hindsight vs reference | Adaptive vs reference | Adaptive vs shuffled | Adaptive vs local-only updates |
| --- | ---: | ---: | ---: | ---: |
| Speech | 0.0617% | +0.1544% | +0.2496% | +0.1866% |
| ECG | 0.1783% | +0.2926% | +0.0772% | +0.2995% |
| EEG | 0.2187% | +0.2656% | +0.3999% | +0.2567% |
| Weather | 0.0536% | +0.1826% | +0.2230% | +0.1335% |
| Microscopy | 1.1213% | +1.0415% | +0.6766% | −0.2926% |
| Astronomy | 0.2378% | +0.1670% | +0.2092% | +0.0927% |
| Seismogram | 0.0044% | +0.0078% | +0.0050% | −0.0226% |
| Satellite | 0.0693% | +0.1870% | +0.1324% | +0.3177% |
| Multilingual | 0.6089% | +0.8930% | +0.3975% | +0.2262% |

Microscopy had the largest hindsight opportunity, yet starting from the other homes' costs hurt there. The screen bounds the specified fixed paths on these trajectories. It grants free search, memory and access to every candidate loss after disclosure. It cannot establish the performance of a deployed learner or generalization to new kinds. No development newcomer or sealed panel participated.

## Work, storage and verification

All six weight schedules were distinct within each of 288 fragments. Of 111,744 candidate trajectories, 111,520 were distinct when counted within fragments. The judge computed **2,485,555,200 distances** using eight byte lookups each, or 19,884,441,600 lookups. Only 2,210,457,600 strictly earlier pairs contributed. The remaining pairs arose from rectangular block computation and were masked out. The judge evaluated 11,368,857,600 kernel terms and 176,947,200 retrieval forecasts.

The original donor vector occupies 256 bytes as 64 float32 scores. Explicitly packing one 64-bit key and one outcome bit per episode requires 13,000 bytes for 1,600 episodes. Overlapping keys can instead be reconstructed from the 200-byte fragment as it arrives. The judge's two dense 1,600 × 257 int64 histograms alone take 6,579,200 bytes per metric. These figures describe storage choices and exclude other working arrays.

Each native trajectory ran twice with different wire scheduling and matched every original packet and the final state. The runs took 29,491,200 physical neuron steps. Restarting seed 16's speech support at byte 81 reproduced all 952 remaining forecasts and the split-run final state. With the 132,864 restart steps the screen used **29,624,064 steps**, 430.93 CPU seconds and 134.52 elapsed seconds. Work for the separate generation intervention is excluded.

From `mind`, use the [reference toolchain](../coupled/REPRODUCE.md). The [verifier](verify.py) checks source, binary and evidence hashes and reconstructs the decision and fixed support selections from the two 144 × 388 [loss matrices](results/losses.npz). It recomputes aggregate adaptation statistics from the [visit records](results/visits.csv). Replaying each block choice requires the underlying observations. All intervals, work counters and path labels are in the [summary](results/summary.json).

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
make -f coupled/Makefile build/coupled
python3 -m unittest discover -s tests -p 'test_neighborhood*.py'
python3 -m neighborhood.verify
```

To remeasure in a separate checkout, restore the nine verified streams, all 16 original checkpoints and the matched control receipts following the [reproduction guide](../predictive/REPRODUCE.md). Run `python3 -m neighborhood.screen` and then `python3 -m neighborhood.verify`. Remeasurement writes new results and timings.
