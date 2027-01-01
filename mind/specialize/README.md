# When to reuse the pooled prediction

**The competition tree missed the [registered 2% cutoff](SCREEN.md).** Even with hindsight and free fallback, it saved **0.22817%** of the original charged cost. The tree improved 106 of 144 queries, but the total saving was 2,190.72 bits against the 19,202.30 bits needed to qualify. The decision was to omit the native implementation of this family.

The forward result was less favorable. A tree fitted on eight other homes used the pooled forecast on 86.34% of destination ticks. Its remaining choices increased loss relative to always using the pool on every home and every seed mean.

## What the judge could choose

The [cycle screen](../cycle/README.md) found that a single choice transferred poorly between homes. Here the judge could choose differently by context. The starting point was revision `b9cdcce` and the 16 [generation-four coupled donors](../coupled/results/states.csv). For each seed and each of nine familiar streams, separate empty recipients read 200 bytes of support starting at byte 3,625 and 200 bytes of query starting at byte 3,825. No newcomer or sealed panel entered this screen.

Before each bit, the context contained up to seven past competition outcomes, newest first, with zero padding. A win meant the private bank had assigned the revealed bit strictly more probability than the transferred bank. At each node the tree could stop and use the shared pool, the private bank, or a local estimate of the probability of one. That estimate used only prior counts, `(ones + 0.5) / (visits + 1)`, rounded to the 16-bit wire format. All nodes on the context path updated after disclosure, even when the rule stopped early.

The [optimizer](tree.py) minimized cumulative query loss from leaves to root. It chose one instruction per node for the whole query. A private-only tree had the same split options but could never use the pool. The reference took the cheapest whole query among that private tree, pool, delayed AdaGrad, transfer alone and cold alone. The opportunity calculation kept the reference whenever the competition tree cost more. Only the external judge used query outcomes to choose instructions.

## What hindsight bought

| Whole-query selection | Raw loss in bits |
| --- | ---: |
| Original pool | 167,426.73 |
| Best reference per visit | 162,039.43 |
| Competition tree without fallback | 160,360.12 |
| Competition tree with free fallback | 159,848.71 |

The denominator was **960,115.23 bits**. Each query added 5,504 program bits and 51,200 neuron steps at 1/65,536 bit per step to the pool's raw loss. The saving with fallback was 1.30847% of the pool's raw loss. A full instruction table would add 510 bits per tree at two bits per node, or 73,440 bits if sent once per query. The gate waived that cost, private counter storage and search overhead.

All comparisons below use the common charged denominator. Positive values favor the first rule. The point estimates pool losses. The paired 95% Student intervals use 16 seed percentages, each over the same nine homes. They describe seed variability on these fixed fragments. The 144 queries do not represent 144 independent domains.

| Hindsight comparison | Pooled saving | Paired 95% interval |
| --- | ---: | ---: |
| Competition with fallback vs reference | +0.22817% | [+0.18890%, +0.26740%] |
| Competition alone vs reference | +0.17491% | [+0.12006%, +0.22969%] |
| Competition vs pool | +0.73602% | [+0.70849%, +0.76351%] |
| Competition vs delayed AdaGrad | +0.19226% | [+0.13669%, +0.24775%] |
| Competition vs private tree | +1.65282% | [+1.55774%, +1.74800%] |
| Competition vs root only | +0.72283% | [+0.69490%, +0.75074%] |
| Competition vs past raw bits | −0.40199% | [−0.42712%, −0.37685%] |
| Competition vs random contexts | +0.22733% | [+0.20113%, +0.25352%] |
| Private tree vs pool | −0.91680% | [−1.02392%, −0.80982%] |

Competition history beat random contexts but fell behind prior raw bits in hindsight. Neither diagnostic could change the registered decision. Pool reuse was 64.42% for competition, 88.89% for the root alone, 57.61% for raw history and 68.08% for random contexts. Both private-only rules had zero reuse.

## What worked before the query

For each destination the judge summed node costs from the other eight supports, solved once and applied those instructions with fresh counts. The local control used the destination's own earlier support. The random-source control fitted instructions on random context histories and applied them to real competition histories. The adaptive rule began with one eighth of the other-home cost sum and added completed 200-bit blocks before choosing the next block's tree. Its local-only counterpart began with zero costs and chose pool on ties.

| Forward comparison | Pooled saving | Paired 95% interval |
| --- | ---: | ---: |
| Other homes vs pool | −0.12061% | [−0.15746%, −0.08374%] |
| Other homes vs delayed AdaGrad | −0.66437% | [−0.72462%, −0.60413%] |
| Other homes vs private-only from those homes | +1.71609% | [+1.56184%, +1.87060%] |
| Other homes vs random source | −0.00567% | [−0.07091%, +0.05950%] |
| Other homes vs own support | +0.34709% | [+0.28223%, +0.41200%] |
| Own support vs pool | −0.46771% | [−0.50953%, −0.42590%] |
| Adaptive vs local-only updates | +1.16419% | [+1.10440%, +1.22407%] |
| Adaptive vs pool | −0.28848% | [−0.31672%, −0.26024%] |
| Adaptive vs delayed AdaGrad | −0.83224% | [−0.88217%, −0.78235%] |
| Adaptive vs fixed other-home tree | −0.16787% | [−0.20423%, −0.13154%] |
| Local-only updates vs pool | −1.45267% | [−1.50956%, −1.39587%] |

The donor prior reduced the loss from local-only updating, yet keeping the donor tree fixed did better. Pool reuse was 94.53% for the random-source control, 63.84% for own support, 83.48% for adaptive and 61.53% for local-only updates.

| Home | Hindsight with fallback | Other homes vs pool | Adaptive vs pool |
| --- | ---: | ---: | ---: |
| Speech | 0.4556% | −0.0200% | −0.4051% |
| ECG | 0.1035% | −0.2890% | −0.1888% |
| EEG | 0.4192% | −0.1206% | −0.2261% |
| Weather | 0.1310% | −0.2398% | −0.2677% |
| Microscopy | 0.2699% | −0.0189% | −0.0411% |
| Astronomy | 0.0543% | −0.1547% | −0.2705% |
| Seismogram | 0.2072% | −0.0386% | −0.4228% |
| Satellite | 0.3112% | −0.1290% | −0.3256% |
| Multilingual | 0.0903% | −0.0926% | −0.4077% |

The hindsight result bounds a fixed depth-seven tree on these competition signals and frozen forecasts. Time-varying rules can fall outside that class. The forward comparisons concern the choice of instructions across familiar homes. They cannot establish transfer to unseen kinds.

## Work and reproduction

The [judge](../judge/specialize.py) compared all 27 forecast codes at each tick and the final native state across two runs with different wire scheduling. Support and query checks consumed 29,491,200 physical neuron steps. On seed 16, speech support resumed after 81 bytes and matched all 952 remaining packets and the final split-run state. The uninterrupted and split states also matched after synchronized re-entry. Including those checks brought the total to **29,624,064 steps**, 168.23 CPU seconds and 58.39 elapsed seconds.

The judge recorded 9,216,000 node visits and 3,456 tree solves. Across 2,160 query paths, 2,024 forecast sequences were distinct when counted within each visit. The optimizer favored stopping for split improvements of at most 10⁻¹¹ bits to handle floating-point ties. The [verifier](verify.py) independently recomputes recursive minima from the published node costs, checks them within 10⁻⁸ bits and uses rational arithmetic on the recorded values for the cutoff.

Run from `mind` with the [reference toolchain](../coupled/REPRODUCE.md). Checking the published [summary](results/summary.json), [visits](results/visits.csv) and [node costs](results/node_costs.npz) requires a matching native binary and source digests. It does not require the private checkpoints or raw streams.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
make -f coupled/Makefile build/coupled
python3 -m unittest discover -s tests -p test_specialize.py
python3 -m specialize.verify
```

For a full remeasurement use a separate checkout with the nine verified home streams, all 16 original coupled checkpoints and the matching control receipts described in the [reproduction guide](../predictive/REPRODUCE.md). Run `python3 -m specialize.screen` followed by `python3 -m specialize.verify`. Remeasurement writes new results and timings. The published node costs alone cannot reconstruct the support trajectories or authenticate new native forecasts.
