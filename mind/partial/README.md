# Can a learner predict new values by combining pieces of earlier changes?

**The transferred rule added zero savings on 144 home visits.** It learned to use partial matches better than a fixed blend did. Learning from scratch overtook it. Even a judge allowed to see each next bit could save at most **1.333%** by choosing a different blend for every bit under the rounding assumptions. That narrows the problem to the forecasts available for combination.

[Registered decision](SCREEN.md) · [All 229 paths](results/RESULTS.md) · [Reproduction and costs](REPRODUCE.md)

## What traveled across domains

The [previous experiment](../analogy/README.md) replayed complete changes. Most first appearances were outside its proposed set. This time each recipient built the change one bit at a time, using XOR relative to the preceding word. For example, after changes beginning with 101 and 001, a new change beginning with 011 has no full match, but its final 1 matches both. The recipient can use the following bits of earlier changes to forecast the next bit. All examples and counts stay private.

At each bit the recipient formed two predictions. One used all previous changes at that position. The other used the longest matching suffix of the prefix seen so far. Eight other homes supplied 1,024 earlier bytes in total to learn the weight on the second prediction. The 576-byte table indexed the length of the match, number of earlier examples and disagreement between the forecasts at each width. All 16 possible widths competed using their past losses. Each forecast was priced before disclosure.

The independent judge gave the foreign table free fallback to the cheapest of 220 complete reference trajectories in hindsight. It improved none. Selecting once on the preceding 200 bytes also chose it zero times. The [2% threshold](SCREEN.md#frozen-decision) for native development required 133.095 saved bits per visit on average. No newcomer, confirmation or sealed evaluation took place.

![Loss across four rounds and savings relative to local and ablated controls](results/curve.png)

## Adaptation and acquisition

Positive entries favor the foreign rule in bits per byte. The last column reports descriptive paired 95% t intervals over eight historical panels. Seeds eight apart use the same panel. All panels saw the same nine questions.

| Comparison | First 25 | Next 75 | Last 100 | Last 100 interval |
| --- | ---: | ---: | ---: | ---: |
| Position alone | +0.02716 | +0.35127 | +0.54307 | [+0.53525, +0.55089] |
| Equal blend | +0.02472 | +0.09967 | +0.11431 | [+0.10649, +0.12213] |
| Online from scratch | −0.00115 | −0.08122 | −0.10915 | [−0.11697, −0.10133] |
| Equal-volume local history | −0.00304 | −0.04222 | +0.01059 | [+0.00277, +0.01842] |
| Remove match length | −0.00936 | −0.01275 | −0.01701 | [−0.02619, −0.00784] |
| Remove disagreement | +0.00761 | +0.04074 | +0.02653 | [+0.01378, +0.03927] |

The late advantage over local history reversed when one home was omitted. Online fitting won all 16 seed averages in each of the last two windows. Removing match length actually helped throughout. Pooling cases also changes the effective penalty, so this intervention alone cannot isolate why.

Adding 256 bytes per donor at each round gave successive savings of **+0.00755, −0.00036 and −0.00157** bits per byte on mean prefix cost. Holding the penalty constant also gave the lowest cost in round two. Of [2,520 possible orders](results/ORDER.md), 2,160 improved at the endpoint, 863 had three positive gains and only 24 had three gains that never shrank. The original chronology failed. All orders improved the last 100 bytes from round one to round four. Even then, the final fit cost 0.09461 more bits per byte than Online in that window.

## Where the model lost information

The [independent replay](results/EVENTS.md) chose a single width on support for each home and panel. It priced completed words and separately checked partial tails. Of 3,416 first appearances across repeated panels, 2,192 were missed by both earlier whole-change operations. Compared with the equal blend, partial matching saved 0.03201 bits per complete byte on those misses. Against the full-prefix-only control it cost 0.00440 more. Against Online it lost 0.03257 on misses, 0.00689 on other first appearances and 0.04574 on returns. These additive contributions use the same denominator and sum to a 0.08519 deficit.

A [capacity check](results/CAPACITY.md) granted arbitrary context weights in hindsight for every cell and width per query. Fixed weights and new tables after bytes 25 and 100 both produced a ceiling of zero over the original reference menu. Even a fresh choice on every bit permitted at most 1.33277% with one unit of mixing error, at most 1.48984% under any single omission. This bound covers only the original private histories and blend. Neither extra training nor a more accurate selector can exceed it while keeping those constraints.

## Two follow-ups on the same observations

**Intermediate depths.** Allowing every supported suffix length raised the [retrospective upper bound](results/DEPTHS.md) to 2.26081%, falling to 1.99563% without the seismogram. This is an upper limit with access to the answers. It cannot qualify a learner. At the widths chosen on support, the apparent gain over the two endpoints was 0.18128 bits per byte. Giving both possible outcomes their own maximum probability accounted for 98.17% of that difference. Once probabilities summed to one, the saving was 0.00332 overall and 0.00047 in the last 100 bytes. Omitting one destination could reverse the late gain. All eight panels selected the same width within each home, so the depth comparison's panel intervals collapse to points. A descriptive paired 95% t interval over the nine homes for the full normalized saving was [−0.01081, +0.01744].

**Retention.** The [historical comparison](results/RETENTION.md) passed its directional test. At round four, keeping all evidence saved 0.00813 bits per byte on the earliest training pair compared with using the latest pair alone. The same comparison saved 0.00494 on the first pair from homes excluded from fitting, with a descriptive fold interval of [−0.00125, +0.01112]. On the final pair from excluded homes, accumulation saved 0.00557 over freezing the first fit. These small effects survived the specified omissions. This comparison uses archived complete changes averaged over widths. It does not establish lifelong retention in a native agent or generalization to new kinds.

The study leaves a specific problem open. A useful transfer mechanism needs a richer way to predict each bit and a way to adapt it from local outcomes. On these data, better selection between the two existing predictions alone has too little room to reach the gate.
