# Weng integration experiment record

**Finding.** A program successfully rewrote the rule that chooses its own next edits. The changes did not reliably improve the next inventor. The search space, objective and acceptance rule stayed fixed. These experiments establish bounded self-editing. They give no evidence of AGI or accelerating self-improvement.

## Replications

Each column below uses eight independently trained pairs of inventors. A win, loss or tie compares one recursive lineage with its matched control after summing the eight held-out panels for that training seed. Each panel uses four new Go games. Rankings use the teacher's visits, with higher totals preferred. All live records use the same original opponent.

| Outcome | [Direct selection](direct.json) | [Selection through successors](descendants.json) |
| --- | ---: | ---: |
| Recursive lineage changed from its initial expression | 8/8 | 5/8 |
| Accepted changes in at least two rounds | 6/8 | 1/8 |
| Recursive and fixed authors ended with different expressions | 5/8 | 1/8 |
| Different final move rules | 2/8 | 1/8 |
| Recursive versus fixed author on direct invention, W/L/T | 2/3/3 | 0/1/7 |
| Recursive versus fixed author on successor quality, W/L/T | 2/1/5 | 0/1/7 |
| Recursive successor versus untouched inventor, W/L/T | 0/5/3 | 4/1/3 |
| Recursive rule wins against original | 73/128 | 58/128 |
| Fixed-author rule wins against original | 67/128 | 62/128 |

The apparent six-win advantage in the direct batch came entirely from seeds 741000 and 745000. The paired sign test over the eight training seeds gives p = 0.50 after excluding six ties. In the second batch, seven pairs of lineages produced identical authors. Even an unchanged random author can improve a fresh inventor. Thus the 4/1/3 comparison with an untouched inventor does not isolate the contribution of recursion. Different seeds and training objectives prevent a causal comparison between the two columns.

### An actual chain of self-edits

In direct run 741000 the first four accepted successors each chose further improvements. The fixed author was always `noise`. Scores below are development totals used to accept edits. They are subject to selection bias.

| Round | New expression in the recursive lineage | Score |
| ---: | --- | ---: |
| 4 | `breadth` | 5518 |
| 5 | `breadth * noise` | 5535 |
| 6 | `(breadth + reward) * noise` | 5544 |
| 7 | `(breadth + reward - untried) * noise` | 5655 |
| 8 | `(breadth + reward - (untried + noise)) * noise` | 5660 |

This author deployed `(visits + prior + prior) * prior`. On the separate audit, its direct inventions captured 102 fewer teacher visits than the fixed author's. Its successors captured 58 more than the fixed author's successors and four fewer than the untouched inventor. The controls change the interpretation of the same training gain.

## Fresh match follow-up

Only three of the 16 trained pairs produced different move expressions. We froze all three and replayed each rule against Weng's original using 64 fresh seeds with two color assignments per seed. This is a follow-up conditional on different expressions. The 768 games represent three training pairs. Identical expressions in the other 13 pairs cannot produce different outcomes under the same seed and color.

| Training seed | Recursive wins | Fixed-author wins | Difference | Paired W/L/T by match seed |
| ---: | ---: | ---: | ---: | ---: |
| [741000](recheck-direct.json) | 68/128 | 64/128 | +4 | 14/10/40 |
| [745000](recheck-direct.json) | 45/128 | 62/128 | −17 | 13/24/27 |
| [752000](recheck-descendants.json) | 52/128 | 64/128 | −12 | 9/21/34 |
| Total | 165/384 | 190/384 | −25 | 36/55/101 |

The gain on seed 745000 reversed on new games. One pair retained a small positive difference. The small number of distinct trained pairs leaves substantial uncertainty about generalization. No rule has been promoted to a default.

## Initial runs and independent simulator check

- [Move-only search](go.json) used seed 20261230. The static and adaptive searches both selected `prior`. Agreement with the 48-visit teacher tied the original at 310/550. Teacher visits captured fell from 12,249 to 12,225. The adaptive rule changed 953 of 3,733 eligible live decisions and lost 40 of 64 games.
- [Inventor pilot](inventor-731000.json) used seed 731000. Both arms changed from `noise` to `compact` in round 2, then stalled. The recursive and fixed arms tied across all 32 audit panels. The 32–32 live record reflected zero changed moves. An early exploratory version reused some edit seeds. This record uses separate streams for deployment and audit and counts variables from the AST. A repeat of the corrected run reproduced the JSON byte for byte.
- [Unitree](pen.json) used the published thick-pen policy as the source of an edit. Of 176 pose targets, 62 changed and 55 moved by one quantization step. Applying the offsets reproduced the reference outputs on all 576 synthetic observations across 48 control loops. In paired CPU MuJoCo trials with seeds 845230–845357, passes rose from 113/128 to 118/128. Ten gains and five losses give a two-sided paired sign test p = 0.302. This verifies replay of a supplied change. The inventor did not discover it.

See [implementation and reproduction commands](../../weng_hl/README.md) for the budgets, controls, data splits and upstream revision. The replication summaries include the changed author expressions and every per-panel score. The commands regenerate the individual run files.
