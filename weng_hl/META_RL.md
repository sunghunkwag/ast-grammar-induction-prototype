# Continual meta-reinforcement learning

This page documents v1. See the [v2 guide](INDEX.md) for the finite-horizon policy, protected recall and new evaluation banks.

One non-neural controller learns how to choose among unfamiliar options using only the rewards of past choices. The three adapters expose different decisions. The learner can switch domains without replacing its weights. [Read the measured results](../results/meta/README.md).

## What transfers

The [learner](meta.py) operates at two timescales.

- Within a task, fast memory tracks counts, returns and recent outcomes for each option. A common 14-feature representation includes progress, reward relative to the running mean, position in the observed reward range, trial frequency and uncertainty proxies. It contains no domain name, source code, action ID or unchosen outcome.
- Across tasks, a linear Q-function learns a procedure for using this history. Every completed 16-decision window produces one pass of semi-gradient Q-learning. For each choice the target is the observed reward plus 0.8 times the best estimated value in the next history. The final step uses only its own reward. The step size is 0.08 divided by the squared feature norm, with a minimum denominator of one. Training explores uniformly on 22% of steps. Evaluation uses greedy choices with random tie breaks.
- The second pass samples a prior episode from a uniformly chosen previous domain, including the current domain when available. Reservoir sampling keeps up to 32 complete episodes per domain, with a maximum of 16 domains. A matched ablation repeats the current episode in place of replay. The first episode always trains twice on itself.
- Atomic JSON checkpoints contain the shared weights, action/reward sequences, counts, data bindings and live progress. The same seed and episode counters resume deterministic training. The live learner updates from completed windows as it acts. Each Go game or group of 16 pen drops ends with a checkpoint.

The trained object is an **action selection strategy**. The metacontroller cannot observe Go board coordinates, joint angles or source text. Domain-specific routines handle those observations. An application can supply a new task using `Learner.session`, `Session.choose`, `Session.observe` and `Learner.learn`. The present interface assumes discrete choices, ordered scalar feedback in [0, 1] and a defined horizon. These assumptions limit the generality of the experiment.

## Data and evaluation

Each [recorded episode](meta_tasks.py) draws eight of twelve options in a new random order and 16 distinct scenarios. The option mapping stays fixed for that episode. A policy observes one scalar per decision. Complete outcome tables support counterfactual evaluation under identical scenario schedules. The first two thirds of each table are training data. The rest are reserved for evaluation.

| Adapter | Decision | Utility |
| --- | --- | --- |
| [Go](meta_go.py) | Choose a bounded AST to rank visited moves | On a baseline game trace, sum the chosen moves' deeper search visits and divide by the sum of the largest visit counts. |
| [Unitree](meta_pen.py) | Shift the original hand controller's phase by −5 through +6 ticks | Half the pass flag plus half the effective turns divided by 40, clipped to [0, 1]. Each simulation lasts 60 seconds with a 17.6 mm pen. |
| [Compression](meta_compression.py) | Choose a DEFLATE level, strategy and window | Fraction of bytes saved, floored at zero. Every file is decompressed and verified. |

The [matched benchmark](meta_bench.py) trains on one domain for 96 episodes and transfers **only the weights** into a fresh learner. The source memory, action identities and random state stay behind. The scrambled control receives source rewards with the option mapping shuffled on every step. Scratch starts with zero weights, so its initial ties are uniform. UCB1 and a strategy that tries every option once and then chooses the highest observed mean provide stronger comparisons.

The first audit precedes any target weight update. All policies can use feedback within an episode. A second audit follows 16 target training episodes with equal target experience for the learned policies. Audits use separate random streams and never update weights or replay. Repeated training seeds condition on the same scenario banks. The paired two-sided sign tests summarize variability over training seeds, without multiple-comparison correction.

The retention experiment trains twice through Go, Unitree and compression, for 48 episodes per block. Each stage scores the same held-out probes in every domain. Retention is the score just before revisiting a domain minus its score just after first learning it. A negative value measures forgetting. Replaying experience can help or hurt. The fixed order does not establish behavior for every curriculum.

The follow-up tests all six domain orders with fresh training seeds. A slow policy takes 2% of the current weights and keeps 98% of its previous value after each window. It is used only for evaluation. The same trajectory supplies both policies. To keep this extra policy in a checkpoint use `train --average`. A resumed run preserves it. The return comparison averages over the six orders before computing one difference per seed.

The [live tests](meta_rollout.py) bypass the target tables. A frozen source procedure chooses a phase before each new pen drop. In Go the rule controls the actual next move and affects subsequent positions. A separate teacher computes a reward **after commitment**. The live utility averages per-decision visit ratios, which differs from the recorded ratio of sums. Both search players receive eight visits, with a separate 48-visit feedback search. This additional feedback has a computational cost. The fast history resets every 16 eligible decisions. The live win and pass rates are reported separately from training rewards.

## Run with the supplied data

From the repository root use Python 3.12. The measured tables and controller need only the standard library. The following sequence writes into a new temporary directory.

```bash
set -e
data=results/meta/tables
work=$(mktemp -d)
python3 UNIFIED_RSI_EXTENDED.py meta-rl benchmark \
  "$data/go.json" "$data/unitree.json" "$data/compression.json" \
  --repeats 16 --probes 24 --workers 4 --output "$work/benchmark.json"

python3 UNIFIED_RSI_EXTENDED.py meta-rl retention \
  "$data/go.json" "$data/unitree.json" "$data/compression.json" \
  --workers 4 --output "$work/retention.json"

python3 UNIFIED_RSI_EXTENDED.py meta-rl train \
  "$data/go.json" "$data/unitree.json" "$data/compression.json" \
  --episodes 48 --state "$work/agent.json" --output "$work/first.json"
python3 UNIFIED_RSI_EXTENDED.py meta-rl train \
  "$data/go.json" "$data/unitree.json" "$data/compression.json" \
  --resume --episodes 48 --state "$work/agent.json" --output "$work/second.json"
```

Use `--cycles` to repeat a sequence. For a new table, supply JSON with a unique string `domain`, an `actions` array of at least eight unique names and at least 48 rows in `rows`. Each row contains a distinct nonnegative integer `seed` and a `values` array with one finite reward per option. Use the same table bytes on resume to preserve the split. Keep live scenario IDs above the reserved table range.

## Generate data and run live

Follow the [external checkout and simulator setup](README.md#reproduce) for `WENG_ROOT`, Git LFS, GCC, NumPy and MuJoCo. Use the same Bash session and `work` directory as above. The measured compression corpus depends on the installed Python distribution.

```bash
export OPENBLAS_NUM_THREADS=1
sim=/tmp/weng-sim/bin/python
python3 -m weng_hl.meta_go --upstream "$WENG_ROOT" --seed 281000 \
  --count 512 --workers 3 --output "$work/go.json"
"$sim" -m weng_hl.meta_pen --upstream "$WENG_ROOT" --seed 382000 \
  --count 96 --workers 7 --output "$work/unitree.json"
python3 -m weng_hl.meta_compression --seed 493000 --count 384 \
  --workers 2 --output "$work/compression.json"

"$sim" UNIFIED_RSI_EXTENDED.py meta-rl live "$data/go.json" \
  --target unitree --upstream "$WENG_ROOT" --first-seed 962000 \
  --workers 6 --output "$work/go-to-unitree.json"
"$sim" -m weng_hl.meta_pen --original --upstream "$WENG_ROOT" --seed 962000 \
  --count 128 --workers 5 --output "$work/unitree-original.json"
python3 UNIFIED_RSI_EXTENDED.py meta-rl live "$data/unitree.json" \
  --target go --upstream "$WENG_ROOT" --first-seed 961000 \
  --workers 6 --output "$work/unitree-to-go.json"
```

### Continue one learner across process restarts

The recorded online sequence starts with compression, then switches to live Go, physical simulation and back to Go. Each live Go episode is one game. A partial final window affects play but never enters replay. Each Unitree episode is 16 drops starting at 16 times its block ID. Every completed window updates the same weights and memory. Use the next unused seed for each live domain.

```bash
state="$work/continual.json"
python3 UNIFIED_RSI_EXTENDED.py meta-rl train "$data/compression.json" \
  --episodes 48 --state "$state" --output "$work/train-compression.json"
"$sim" UNIFIED_RSI_EXTENDED.py meta-rl online --resume --state "$state" \
  --target go --first-seed 970000 --episodes 4 --upstream "$WENG_ROOT" \
  --output "$work/online-go.json"
"$sim" UNIFIED_RSI_EXTENDED.py meta-rl online --resume --state "$state" \
  --target unitree --first-seed 68000 --episodes 2 --upstream "$WENG_ROOT" \
  --output "$work/online-unitree.json"
"$sim" UNIFIED_RSI_EXTENDED.py meta-rl online --resume --state "$state" \
  --target go --first-seed 970004 --episodes 2 --upstream "$WENG_ROOT" \
  --output "$work/online-return.json"
```

To continue from the [recorded checkpoint](../results/meta/learner.json), copy it to a separate writable location. The file contains weights and replay buffers after six live games and 32 simulated drops following compression training. The next Go game is 970006. The next Unitree block is 68002.

```bash
cp results/meta/learner.json "$work/resumed.json"
python3 UNIFIED_RSI_EXTENDED.py meta-rl online --resume --state "$work/resumed.json" \
  --target go --first-seed 970006 --episodes 1 --upstream "$WENG_ROOT" \
  --output "$work/resumed-go.json"
```
