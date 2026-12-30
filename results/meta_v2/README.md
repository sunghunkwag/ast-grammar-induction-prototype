# Why greedy won and what changed

**The original controller explored too late.** Separating the decision to explore from the ranking of observed choices reversed all six mean losses on the original benchmark and on fresh scenarios. A fixed threshold still wins four of six fresh comparisons. The results support this particular decision rule more strongly than they support a general advantage from meta-reinforcement learning.

[Implementation and commands](../../weng_hl/INDEX.md) · [Original study](../meta/README.md) · [Transfer data](transfer.json) · [Continued checkpoint](online-state.json)

## Reconstructing the failure

The [diagnostic](../../weng_hl/greedy_diagnosis.py) reproduced all 192 original scores exactly, counting each of 16 seeds, six transfer directions and two policies once. Each score averages 24 probes. The original greedy baseline tries each of eight slots once, then reuses the best empirical mean. Both policies get 16 choices and see only the selected reward.

At decision two, all 48 trained v1 procedures repeat the first choice regardless of its reward. With a single observation, both the tried mean and the imputed value of an unseen option equal that observation. Relative advantage, rank, recency and trend cannot distinguish a good first outcome from a bad one. The remaining tried-minus-unseen score difference for a once-tried slot after `t` identical rewards is

```text
w_tried + w_share / t + w_confidence / 3 + (t / 16) * w_late_tried
```

In the neutral-history test, all 48 signs are positive at decision two and negative at decision sixteen. The three source averages range from +0.097 to +0.154 early and from −0.564 to −0.480 at the end. A late bonus for novelty can consume the last decision even when there is no future opportunity to use the information. This is a property of the fitted scores. The experiment does not isolate which optimizer setting produced those weights.

In every direction v1 leads slightly during decisions 1–8. It samples only 4.26–5.02 distinct slots in those steps, then spends another 2.90–3.29 decisions on new slots in the second half. Later losses outweigh the early savings.

The following [interventions](diagnosis.json) replay the original draws, slot order and tie-breaking seeds. The first two columns give v1 minus greedy within each half. The remaining columns give full-window utility. “Seen only” excludes unseen choices from decision nine onward while preserving the learned ranking. “Best mean” instead ranks tried choices by observed means from decision nine onward.

| Direction | First 8 | Last 8 | v1 | Seen only | Best mean | Greedy | [v2](original.json) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Go → Unitree | +.00727 | −.01472 | .6078 | .6239 | .6294 | .6116 | .6504 |
| Go → compression | +.00535 | −.02461 | .6255 | .6325 | .6367 | .6351 | .6469 |
| Unitree → Go | +.00439 | −.05998 | .6694 | .6730 | .6913 | .6972 | .7090 |
| Unitree → compression | +.00009 | −.05006 | .6101 | .6128 | .6286 | .6351 | .6422 |
| Compression → Go | +.00502 | −.03864 | .6804 | .6867 | .6953 | .6972 | .7068 |
| Compression → Unitree | +.00064 | −.01393 | .6049 | .6290 | .6281 | .6116 | .6525 |

Removing late novelty alone helped every direction. Replacing the late ranking as well beat greedy in three directions. Forcing coverage during the first eight steps and keeping v1 afterward beat greedy in only two. Both the timing of exploration and the ranking of tried actions matter. The highest-cost error depended on the target. For Unitree → Go, restricting novelty recovered .0035, while switching to the empirical ranking recovered a further .0184.

## New scenarios and stronger controls

The [v2 learner](../../weng_hl/index_policy.py) estimates the expected reward of a new slot from unbiased first choices and learns a time-dependent exploration bonus from reward-to-go. It compares that value with the best observed mean, so it can stop early after a strong result and resume after a disappointment. It never needs the full table at decision time.

Development used the original domains, including exploration schedules on training rows and the original held-out comparison. The decision rule was fixed before scoring these separate [192 Go games](fresh/go.json), [48 Unitree seeds with 576 simulations](fresh/unitree.json) and [192 compression files with 2,304 round trips](fresh/compression.json). Training still uses only the original training rows. These are new examples from familiar domain families.

Each source gets 96 training episodes per seed. The target receives only two weights, no domain label and no target training. Each of the 32 seeds from 81230 through 81261 gets 64 paired probes. The same target schedules are reused across source policies. All scores are mean utility on the indicated target. Recorded Go utility measures agreement with deeper search on a fixed trajectory.

| Direction | v1 | Greedy | v2 | v2 lead | Seeds won | Cold v2 | Four trials | Fixed .65 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Go → Unitree | .61623 | .62168 | .66873 | +.04705 | 32/32 | .66444 | .65090 | .66861 |
| Go → compression | .63291 | .64492 | .65996 | +.01504 | 32/32 | .65348 | .65634 | .66093 |
| Unitree → Go | .65323 | .68589 | .70248 | +.01658 | 32/32 | .65825 | .69615 | .70713 |
| Unitree → compression | .61042 | .64492 | .65597 | +.01106 | 30/32 | .65348 | .65634 | .66093 |
| Compression → Go | .66791 | .68589 | .70046 | +.01457 | 32/32 | .65825 | .69615 | .70713 |
| Compression → Unitree | .61744 | .62168 | .66933 | +.04765 | 32/32 | .66444 | .65090 | .66861 |

Differences use unrounded scores. In each direction the paired two-sided sign test against greedy gives p ≤ 2.47 × 10⁻⁷, below .05/6. The units are seed means conditional on fixed scenario banks. The 190 wins across 192 comparisons are descriptive because directions share data. They are not 192 independent domain transfers.

**What did learning contribute?** Cold v2 uses the same architecture with a threshold of .5. Four trials explores four distinct slots before switching to the best observed mean. The fixed .65 threshold was informed by the development data. It has no learned bonus. V2 beat cold on average in six directions and four trials in five. The fixed .65 rule beat v2 in four. The [full report](transfer.json) also contains UCB, two ablations and per-seed parameters.

- Shuffling source slot identities at every step preserves the reward scale but breaks action consistency. The differences from v2 range from −.00150 to +.00144. No direction reliably favors intact source feedback in the paired sign tests.
- Removing the bonus at inference changes mean utility by at most .00102. The current evidence points to the empirical ranking and calibration of the new-slot value as the main gains. It provides weak evidence for transferring learned action dynamics.

## Live execution

For each direction, 16 trained source policies face new scenarios. The cold arm runs the same architecture without training. Slots, starts and colors are matched. Moves in Go affect the subsequent game. Unitree runs Weng's unedited controller with the chosen phase offset for each 60-second MuJoCo trial.

| Policy | [Go → Unitree](go-to-unitree.json) passes | Pen utility | [Unitree → Go](unitree-to-go.json) wins | Go utility |
| --- | ---: | ---: | ---: | ---: |
| Trained v2 | 185/256 | .64815 | 68/128 | .66275 |
| Cold v2 | 188/256 | .65857 | 59/128 | .65833 |
| Greedy | 170/256 | .59394 | 57/128 | .66751 |

Against greedy the trained policy won, lost and tied 10, 3 and 3 pen seed groups (two-sided sign p = .0923). In Go the counts were 7, 6 and 3 (p = 1). In aggregate, Go wins increased while teacher agreement fell. Against cold v2, training lost three pen passes and gained nine Go wins (p = 1 and .267). These results give no reliable live advantage at the training-seed level. The live tests use separate starts from the recorded probes and the same source weights as the first 16 fresh transfer runs.

## Forgetting and adaptation

In each of the six curriculum orders a learner trains for 48 windows on A, then B, then C, then revisits A and B. Every task is scored immediately after its first block and again after the other two domains, before further training on that task. Evaluation reuses the same frozen probes within the pair. All scenarios used for probes are excluded from training, replay and consolidation.

**Loss** is the average of `max(0, immediate - return)`. A gain on one return cannot cancel forgetting on another. V1 and the unguarded and guarded v2 policies each use their own initial performance. The named snapshot is compared with the corresponding raw v2 policy. The two v2 inference modes share the same training trajectory.

- The [first test](retention.json) used eight seeds, 24 probes and 144 returns. Loss averaged .00684 for v1, .00319 for shared v2 and .00143 with the guard. The 55% reduction relative to shared v2 includes a regression on Unitree from .00096 to .00177. Results on these scenarios informed the follow-up.
- The [confirmation](confirm-retention.json) uses 16 different seeds starting at 88500 and 48 probes. Its [reserve](reserve) contains 96 further Go games, 576 further Unitree trials and 60 further files. The guard was fixed before examining this bank.

| Task on return | v1 loss | Shared v2 loss | Guarded v2 loss | Named loss | Guarded declines | Worst guarded drop |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Go | .009072 | .003470 | .000724 | 0 | 55/96 | .007323 |
| Unitree | .005622 | .001429 | .001026 | 0 | 52/96 | .005440 |
| Compression | .011954 | .001189 | .000275 | 0 | 30/96 | .002703 |
| Equal-weight mean or total | .008883 | .002029 | .000675 | 0 | 137/288 | .007323 |

The guard reduced average lost utility by **66.7%** relative to unguarded v2. Averaging the 18 paired returns within each seed first gives lower loss for 16/16 seeds (two-sided sign p = .0000305). Both v2 policies declined 137 times. The guard reduced the severity of losses. It also suppressed some gains. Mean absolute performance on return was .67835 with the guard and .67893 without it. The named copy matched its original raw weights and utility on all 288 returns.

**Cost on new tasks.** On the second and third tasks immediately after training, mean utility was .67784 with protection, .67883 without it and .67536 when frozen after the first domain. The guard retained some capacity to adapt. Unrestricted updates still gave a slightly better average score on new tasks.

The shared guard restricts how far the threshold can move without reversing past decisions on sampled training histories. It uses a domain label for consolidation and none at evaluation. It cannot protect every future history. Named recall instead loads two saved parameters using a known task identity. Exact reproduction on matching inputs follows by construction. It does not prove the shared learner has stopped forgetting. New training on the same named task replaces its snapshot.

### Deliberate interference

In the [reward-scale stress test](stress.json), the second domain lasts 192 windows following 48 on the first. Its rewards become either `0.1 × reward` or `0.9 + 0.1 × reward`. Both transforms preserve ordering. Each condition includes all six ordered pairs and 16 seeds. The table shows losses on the original task and performance on the second task converted back to the original reward units.

| Second task | Shared loss | Guarded loss | Named loss | Shared new task | Guarded new task |
| --- | ---: | ---: | ---: | ---: | ---: |
| Low range | .04253 | .00266 | 0 | .65415 | .65415 |
| High range | .02294 | .00206 | 0 | .63513 | .62682 |

The guard reduced loss by 94% and 91%. It also cost .00830 on the new high-range task. The unrestricted policy lost ground on 192/192 old-task returns. The guarded one still lost ground on 120/192. This stress test measures robustness to deliberate miscalibration, not a naturally occurring frequency of such shifts.

## Continuation after restart

[Two table cycles](train.json) trained 288 windows. Splitting the cycles across two processes reproduced the [same checkpoint](learner.json) byte for byte. With local warm starts enabled, three more processes ran [two Go games](online-go.json), [16 Unitree drops](online-unitree.json) and [two more Go games](online-return.json). The [final state](online-state.json) holds 302 completed training windows and 604 mean updates. The run passed 11 drops and lost all four games. It verifies continued learning and persistence only. Use the larger frozen-policy comparisons above to assess performance.
