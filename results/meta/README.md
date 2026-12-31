# Cross-domain meta-RL results

**What transferred?** A shared procedure for choosing actions from observed rewards. A controller trained in a different domain achieved higher average recorded reward than a zero-weight controller in all six directions. An explicit explore-once-then-greedy rule scored higher in all six. The experiments do not establish a generally superior learning algorithm.

[How to reproduce](../../weng_hl/META_RL.md) · [Reusable checkpoint](learner.json) · [Earlier inventor experiment](../weng/README.md)

## A persistent learner across four processes

One checkpoint followed this sequence. Each restart retained the same 14 weights and bounded replay buffers. The simulation used the original hand controller with new phase choices. It never loaded the published thick-pen edit.

| Stage | New training feedback | Completed windows so far |
| --- | --- | ---: |
| [Compression](train-compression.json) | 48 episodes of 16 file compression decisions | 48 |
| [Live Go](online-go.json) | Four games, 268 eligible decisions, two wins | 62 |
| [MuJoCo](online-unitree.json) | 32 sequential drops, 24 passes | 64 |
| [Return to Go](online-return.json) | Two games, 121 eligible decisions, one win | 71 |

The final checkpoint has 2,272 temporal-difference updates, including replay. Its three reservoirs contain 32 compression windows, 21 Go windows and two hand-control windows. The online run verifies that learning continued across restarts. Win counts from six games cannot establish how much was retained. The controlled retention tests below use separate learner instances.

## Cross-domain transfer on recorded outcomes

[Matched benchmark](benchmark.json) using [512 recorded Go games](tables/go.json), [96 pen drop seeds](tables/unitree.json) with 1,152 complete physics trials and [384 distinct Python files](tables/compression.json) with 4,608 verified lossless round trips. Source training uses 96 episodes. Only weights transfer. Each target probe presents a fresh random subset and ordering of eight options.

The first five numeric columns show mean utility over 16 training seeds and 24 probes per seed **before target training**. Within each probe the policy can react to 16 sequential rewards. The last column shows the transferred policy's lead over scratch after both receive 16 target training episodes. Compare within rows because utility has a different meaning in each domain.

| Source → target | Transferred | Scratch | Shuffled feedback | UCB1 | Greedy after one trial each | Lead after training |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Go → Unitree | 0.6078 | 0.5998 | 0.5989 | 0.6092 | 0.6116 | +0.0103 |
| Go → compression | 0.6255 | 0.6091 | 0.5945 | 0.6107 | 0.6351 | +0.0165 |
| Unitree → Go | 0.6694 | 0.6636 | 0.6657 | 0.6625 | 0.6972 | +0.0120 |
| Unitree → compression | 0.6101 | 0.6091 | 0.6046 | 0.6107 | 0.6351 | +0.0166 |
| Compression → Go | 0.6804 | 0.6636 | 0.6628 | 0.6625 | 0.6972 | +0.0100 |
| Compression → Unitree | 0.6049 | 0.5998 | 0.6029 | 0.6092 | 0.6116 | +0.0147 |

The two strongest initial results were Go → compression and compression → Go. Both beat scratch in 16 of 16 training seeds. They beat shuffled source feedback in 16/16 and 14/16, respectively. The four remaining directions beat scratch in 9–12 of 16 seeds. The scratch policy initially breaks all ties uniformly. These tests reuse scenario banks across seeds. The Go utility measures agreement with deeper search on a fixed trajectory.

## Fresh live transfers

Each live test used eight independent source training seeds. Each policy received the same option subsets and starting scenarios. For a given training seed the pen test had 16 drops and the Go test had four color-swapped pairs. The live source weights match those of the corresponding recorded benchmark runs. In Go, committed moves change the future trajectory.

| Policy | [Go → Unitree](go-to-unitree.json) passes | Pen utility | [Unitree → Go](unitree-to-go.json) wins | Go utility |
| --- | ---: | ---: | ---: | ---: |
| Transferred | 98/128 | 0.6852 | 29/64 | 0.6615 |
| Scratch | 91/128 | 0.6344 | 32/64 | 0.6585 |
| Shuffled source feedback | 94/128 | 0.6595 | 35/64 | 0.6530 |
| UCB1 | 95/128 | 0.6625 | 32/64 | 0.6523 |
| Greedy after one trial each | 92/128 | 0.6419 | 30/64 | 0.6689 |

The seven extra passes over scratch came from four winning, two losing and two tied seed groups (two-sided sign test p = 0.6875). The [original unshifted hand controller](unitree-original.json) passed 104/128 on the same seeds. That fixed controller always has access to phase zero, while the adaptive policies receive eight randomly selected options. This is an engineering reference outside the anonymous option comparison.

For Unitree → Go, slightly better agreement with the teacher than scratch coincided with three fewer game wins. Taken together, the live runs show that the transferred procedure affects actions in a new domain. They do not establish a reliable improvement in task success.

## Retention and forgetting

In the first curriculum, a learner trained in the order Go → Unitree → compression twice. Each skill was measured just after its first block and again immediately before the next block for that skill, after two intervening domains. Changes below are mean utility differences. Each comparison has the same number of updates.

| Domain | With replay | Without replay |
| --- | ---: | ---: |
| Go | +0.0008 | −0.0038 |
| Unitree | +0.0011 | −0.0031 |
| Compression | −0.0234 | −0.0203 |

The compression decline motivated a separate [follow-up](retention.json). It used eight new training seeds, all six orders and the same held-out scenario banks. A slow copy tracks the weights with a 2% exponential update after each episode. Neither copy gets extra training feedback. Both use the same training trajectory.

| Domain | Fast after training | Fast on return | Slow after training | Slow on return |
| --- | ---: | ---: | ---: | ---: |
| Go | 0.6766 | 0.6729 | 0.6767 | 0.6748 |
| Unitree | 0.6093 | 0.6136 | 0.6029 | 0.6110 |
| Compression | 0.6233 | 0.6154 | 0.6221 | 0.6241 |

Averaging improved the return score for compression by 0.00865 across all eight seed groups. It slightly reduced the Unitree return score. The flag is optional. All sign tests in the JSON are exploratory and unadjusted. The follow-up tests a response to an observed failure on the same domains, so a new domain would be a stronger independent test.
