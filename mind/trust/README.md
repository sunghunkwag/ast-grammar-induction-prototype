# When should a newcomer trust what it inherited?

**The transfer wall held.** Only seed 11 of 16 met the requirement for three consecutive positive gains that never shrank. The [registered test](PLAN.md) required at least 12. Average savings in learning cost decreased from 0.02939 to 0.02554 to 0.01482 bits per byte. Every transition's 95% interval included zero. The new rule's improvement from generation 1 to 4 was 0.00736 bits per byte smaller than that of its inherited predictor alone, with a paired 95% interval of [−0.01729, +0.00257] for additional savings.

[Results for all 11 conditions](results/RESULTS.md) · [All 4,224 observations](results/targets.csv) · [All paired estimates and decisions](results/summary.json)

## What the screen measured

The [home-only screen](SCREEN.md) matched all 294,912 earlier full forecasts and 16 final state hashes. After scoring both paths, the judge separately calculated what a perfect choice on every bit would save. The common-charge reduction was **5.9694%**, clearing the 2% implementation cutoff. The mean across seed percentages was 5.9674% [5.6307%, 6.3041%]. Foreknowledge of the answer makes this upper bound unattainable in general. No such information enters the [causal gate](gate.c).

| Diagnostic on the first nine home streams | Reduction |
| --- | ---: |
| Perfect choice between the inherited and local predictors, raw loss | 11.6099% |
| Perfect choice at the original common charge | 5.9694% |
| Better predictor per error and disagreement group, chosen in hindsight | 0.6233% |
| Perfect choice about the inherited hiring matrix alone | 0.2297% |
| Perfect choice paying for a second predictor, before gate cost | −42.6140% |
| Causal learned rule at the original common charge | **0.8680%** |

The eight groups use coarse signs and a difference threshold. Their in-sample diagnostic does not bound a continuous rule with three time scales. See the [measurements](results/home.csv), [group ledger](results/groups.csv) and [screen decision](results/screen.json).

## What worked and what failed

At 200 bytes in generation 4, the joint rule used **6.93175 raw bits per byte**. It beat always trusting the inherited predictor on all 16 seed averages, saving 0.06532 [0.04797, 0.08268]. It also beat an equal blend by 0.03534 [0.01586, 0.05483]. These are paired comparisons on six fixed public targets.

Past prediction errors explained most of the benefit. Removing them and their interactions cost 0.01631 [0.00938, 0.02324] bits per byte. Removing disagreement and its interactions cost only 0.00032 [−0.00050, 0.00114]. The added value of disagreement remains uncertain. Starting the same gate from zero on each target cost 0.00355 [0.00015, 0.00694]. This small difference separates the value of inheriting gate coefficients from the value of adapting locally.

The original solo replay schedule lost by 0.11422 [0.01845, 0.20999]. The stronger solo blend used 6.86013 bits per byte, better on average than the transfer blend. Its difference from the transfer blend was −0.07163 [−0.16349, +0.02024]. Aviation was the largest deficit for transfer. Excluding it after observing this outcome would invalidate the primary comparison. The solo blend also started much worse on the first 25 bytes, where the amount of replay work was still growing.

The raw advantage does not pay for a second learner on streams this short. Against transfer alone, about 13.06 bits were saved per 200-byte target. The extra predictor and 12 gate coefficients cost 1,920 program bits before donor costs. With visit charges split among six recipients, the joint estimate is 127.93 bits per byte compared with 60.77 for transfer alone and 24.32 for solo blend. The tariff is specific to this study. The long-stream break-even point was not tested.

## Causality and accounting

The [worker](worker.c) receives only a request for predictions and the previously scored bit. Both underlying trajectories are independent of all gate decisions. The [external scorer](../judge/trust.py) validates the work receipt and charges each fresh bit before sending it. The 384 transfer, 384 cold and 384 original solo target traces exactly reproduce the previous hiring study. The additional solo schedule uses only the most recent eight disclosed bytes. No exam or replication kind was opened.

The comparison used 643,301,376 neuron steps and 20,103,168 paired ticks in 110.409 elapsed seconds on four workers. Measured job segments used 339.89 CPU seconds. Each generation 4 birth had an allocated 2,410,496 neuron steps through 200 fresh bytes. The first 25 and 100 bytes match fresh observations while solo replay spends its budget gradually. Across generations, cumulative donor work increases. No claim of accelerating learning follows from an endpoint gain.

The [calibration](results/controls.json) rejected all 100 no-ops, passed 100 altered-suffix checks and verified both replay paths for four generations. The identical no-ops test tie rejection and determinism. They do not estimate false-positive rates for arbitrary noisy interventions. The [speed diagnostic](results/speed.json) found 14.82 million neuron steps per CPU second in the complete paired kernel versus 22.04 million in the single hiring kernel. That corresponds to 57,895 and 172,225 input bytes per CPU second respectively. Each paired bit involves twice the neurons. Neither rate includes judge traffic.

Counting the comparison, screen, calibration, speed runs and [checkpoint reconstruction](results/restore.json) once gives 767,407,872 neuron steps. Builds, unit tests and offline reports are outside this total. No training job remains active.

## Reproduction

Use the [reference environment](../worlds/README.md), GCC 14.2.0, Linux x86-64-v2 and Python 3.12.14. From the root of a clean checkout of `mind/living-core`, use the following sequence to verify the published evidence and download the separate seed 16 checkpoint from `mind/trust-state`. Read-only restore checks the original donor trajectory, all four intermediate hashes, 512 further predictions and the full advanced state.

```sh
cd mind
python3 worlds/fetch.py
make test
make hiring-prove
make trust-prove
python3 -m trust.restore
```

To run the research study independently, use another clean checkout. Run the build and data steps through `make hiring-prove`, then use the commands below. The screen and report regenerate tracked evidence including timings. The original remote state is bound to the original receipt digests. A new screen with fresh timings creates a different local run identity. The run refuses a failing screen or changed binaries.

```sh
make trust-screen
make trust-prove
make trust-run
python3 -m trust.report
make trust-speed
```

Use `make -C mind stop` from the repository root to stop an ongoing screen or comparison. The comparison resumes with `make trust-run` from the latest complete generation per seed. The measured jobs finished in under 30 minutes. No promotion or merge occurred.
