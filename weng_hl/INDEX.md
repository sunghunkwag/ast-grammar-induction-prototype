# Finite-horizon continual learner

[Measured results and controls](../results/meta_v2/README.md) · [Policy](index_policy.py) · [Original environment interface](META_RL.md)

The experiment asks whether a procedure learned on one domain can decide when to try an unfamiliar option in a different one. Every adapter still supplies eight anonymous slots for 16 choices. Only the chosen reward in [0, 1] enters the policy. The learned parameters contain no Go, robotic hand or DEFLATE action identifiers. The architecture assumes that trying an option is informative about later uses within the same window. The domains also need reasonably compatible reward scales.

## Decision rule and learning

1. Try a random slot on the first step. Track counts and empirical means thereafter. If all options have been tried, reuse a leader with uniform tie breaking.
2. Given `t` completed steps out of `H`, give a new option the value `m + b (H - t - 1) / H`. Try a random new option when this exceeds the largest known mean. A disappointing repeat can reopen exploration. The extra value of information is zero at the final decision. The expected immediate reward of a new option can still justify trying it.
3. Estimate `m` from first rewards, which precede any reward-dependent selection within a window. The incremental mean changes to an exponential update with rate 1/96 after 96 samples. Each training window contributes one sample and one balanced replay sample. The first window is repeated when the replay bank is empty. Replay samples an earlier domain uniformly and a stored window uniformly within it.
4. Train `b` by sampling a Bernoulli decision with probability `sigmoid((new_value - best_mean) / 0.055)`. The update uses the sum of the log-probability gradients times undiscounted future reward from the decision onward, with the pre-episode mean subtracted per step. Divide by the horizon, multiply by 0.003 and clip the new bonus to [0, 0.25]. Only the current on-policy trajectory supplies this gradient. The cold parameters are `(0.5, 0)`.

For a transfer test, export only the two floats and start an empty session per target probe. No target training, replay, lookup table or domain identifier crosses this boundary. The recipient's first observation can change its next choice. This is adaptation inside a probe. To continue training with the original sample counts, load a full checkpoint. A weights-only inference copy starts with zero update counts, so training it replaces its mean on its first update.

## How retention works

The training policy remains plastic. At the end of a block, `consolidate(name)` reconstructs the prefixes of up to 32 replay windows for the domain. At each prefix with tried and unseen choices, compute the best tried mean `q`. The current deterministic policy would probe if its threshold were greater than `q`, and reuse otherwise. These are constraints on the deterministic policy at consolidation time, independent of which stochastic action was actually recorded.

For each horizon and decision number, retain the largest lower bound and the smallest upper bound. The lower bound is the next representable number above `q` to preserve a strict comparison. Each new constraint contains the previously deployed threshold, so the intersection remains feasible. On a subsequent visit the domain's old constraints are replaced when its block is consolidated again.

- **Unknown task.** Calling `session` on the checkpoint for inference projects each new threshold into the intersection across stored domains. No target lookup is needed. This preserves the binary decision on the constrained prefixes while those constraints remain stored. A novel trajectory can still take different actions. Training uses the unprojected parameters.
- **Known task.** The last two raw parameters of each domain are protected separately. `recall(name)` returns a detached inference copy. With the same observations and random stream this reproduces the earlier raw policy exactly. `restore_domain(name)` warm-starts updates on the original learner with its full replay bank and counters. Further training on that domain updates its snapshot.
- **Capacity.** Up to 16 named training domains are supported. With the default horizon, each domain stores at most 15 intervals, 32 windows and two protected numbers. Registration of a seventeenth domain raises an error. Labels are required for training buffers and exact recall. The shared inference rule can operate without a task label.

```python
from weng_hl.index_policy import IndexLearner

agent = IndexLearner.load("results/meta_v2/online-state.json")
unknown = agent.session(width=8, horizon=16, seed=17)
known = agent.recall("go").session(width=8, horizon=16, seed=17)
# With either session, repeat these two operations once per decision.
# slot = unknown.choose()
# unknown.observe(environment.step(slot))
```

## Reproduce the offline tests

Use Python 3.12 from the repository root. The included tables suffice. The first command reruns the timing interventions against every original training seed. The following commands use the same 96 source episodes, or 48 episodes per domain in the retention runs. The stress test writes a new file.

```bash
r=results/meta_v2
work=$(mktemp -d)
python3 -m weng_hl.greedy_diagnosis --output "$work/diagnosis.json"
python3 -m weng_hl.index_bench --seed 61230 --repeats 16 --probes 24 \
  --output "$work/original.json"
python3 -m weng_hl.index_bench --fresh "$r/fresh" --output "$work/transfer.json"
python3 -m weng_hl.index_bench --retention --fresh "$r/fresh" --seed 85500 \
  --repeats 8 --probes 24 --output "$work/retention.json"
python3 -m weng_hl.index_bench --retention --fresh "$r/reserve" --seed 88500 \
  --repeats 16 --probes 48 --output "$work/confirm-retention.json"
python3 -m weng_hl.index_stress --output "$work/stress.json"
```

## Train, restart and continue in the simulators

Version 1 remains the default for legacy commands. Pass `--index` consistently for v2 training and live execution. The versioned loaders reject incompatible checkpoints. The table CLI automatically consolidates at each block boundary and the online command after each episode with at least one complete window. The optional `--restore-domain` chooses a saved local starting point on a return. Without it updates continue from shared weights.

```bash
data=results/meta/tables
state="$work/learner.json"
python3 UNIFIED_RSI_EXTENDED.py meta-rl train \
  "$data/go.json" "$data/unitree.json" "$data/compression.json" \
  --index --restore-domain --seed 65500 --episodes 48 --cycles 2 \
  --state "$state" --output "$work/train.json"
cmp "$state" "$r/learner.json"
```

Follow the [upstream setup](README.md#reproduce) to set `WENG_ROOT` to the pinned checkout. Set `sim` to a Python interpreter with NumPy and MuJoCo. These commands reproduce the live comparisons and then continue the local checkpoint. The live arms were executed in two batches, with the cold control run separately on the identical schedules. The CLI runs all three together. Go uses four pairs per training seed with swapped colors. Unitree uses 16 consecutive drops per training seed.

```bash
export OPENBLAS_NUM_THREADS=1
"$sim" UNIFIED_RSI_EXTENDED.py meta-rl live "$data/go.json" --index \
  --target unitree --upstream "$WENG_ROOT" --seed 81230 --first-seed 1462000 \
  --repeats 16 --workers 5 --output "$work/go-to-unitree.json"
"$sim" UNIFIED_RSI_EXTENDED.py meta-rl live "$data/unitree.json" --index \
  --target go --upstream "$WENG_ROOT" --seed 81230 --first-seed 1461000 \
  --repeats 16 --workers 3 --output "$work/unitree-to-go.json"
for record in 'go 1611000 2 go' 'unitree 102000 1 unitree' 'go 1611002 2 return'; do
  read -r target first count label <<< "$record"
  "$sim" UNIFIED_RSI_EXTENDED.py meta-rl online --index --restore-domain --resume \
    --target "$target" --upstream "$WENG_ROOT" --first-seed "$first" \
    --episodes "$count" --state "$state" --output "$work/online-$label.json"
done
cmp "$state" "$r/online-state.json"
```

## Regenerate the evaluation tables

The original training data and split are documented [here](META_RL.md). The following Bash commands regenerate the two additional evaluation banks. The compression collector uses the interpreter's standard library, so exact reproduction requires the recorded Python 3.12.16 files and zlib 1.4. The benchmark rejects reused scenario IDs, changed action order and overlapping compression content with the training bank. The record tests also check that the two new banks are disjoint.

```bash
for batch in 'fresh 1181000 192 1382000 493384 192' 'reserve 1581000 96 1582000 493576 60'; do
  read -r folder go games pen zip files <<< "$batch"
  python3 -m weng_hl.meta_go --upstream "$WENG_ROOT" --seed "$go" \
    --count "$games" --workers 3 --output "$work/$folder/go.json"
  "$sim" -m weng_hl.meta_pen --upstream "$WENG_ROOT" --seed "$pen" \
    --count 48 --workers 4 --output "$work/$folder/unitree.json"
  python3 -m weng_hl.meta_compression --seed "$zip" --count "$files" \
    --workers 2 --output "$work/$folder/compression.json"
done
```
