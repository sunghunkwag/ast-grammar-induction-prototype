# Learning when to intervene in a network

All three versions learned online and preserved a returning context's
predictions in the interference test. **None passed the transfer and recursive
improvement criterion.** Keep these as opt-in experiments. Retire this family
under the project's three-attempt rule. The hourly study continues independently.

## What improved

At generation 4 the pooled system used 1,176.97 raw bits per 200-byte target,
11.94% below the local native core's 1,336.58. The same intervention system
trained from scratch with self-editing used **1,175.13**. This comparison
locates the main benefit in the new local prediction method. Inheriting the
whole program made the mean loss **1.84 bits worse**.

The strongest lead was transferring just the improver while resetting the
task program. It saved 1.98 raw bits against a fresh self-editing learner,
winning on five targets and losing 6.53 bits on glass. The comparison with
the fixed local improver saved 1.46 bits with an adjusted lower limit of
−0.19 bits. When the task program traveled too, the learned improver cost
1.81 bits versus the frozen replacement. This evidence is insufficient for
a reliable improvement claim.

| Variant | Full | Fresh self-editing | Inherited improver only | Saved by full vs fresh | Full wins by target | Growth passes |
|---|---:|---:|---:|---:|---:|---:|
| [First](first/RESULTS.md) | 1179.07 | 1174.65 | 1176.57 | −4.42 | 0/6 | 0/16 |
| [Pooled](pooled/RESULTS.md) | 1176.97 | 1175.13 | 1173.15 | −1.84 | 2/6 | 0/16 |
| [Rate](rate/RESULTS.md) | 1177.09 | 1175.13 | 1173.66 | −1.96 | 2/6 | 0/16 |

These are mean raw losses at 200 bytes over all 16 seeds, lower is better.
The prospective decision used charged loss. Both the charged growth test
and the raw three-prefix trajectory test required at least 12 qualifying
seeds. Neither had even one. The [rate comparison](rate/COMPARISON.md)
matched all 64 underlying program publications. By generation four, 15 of
16 seeds still favored the original update law.

Each version compared 144 pairs of 512 next-bit predictions across eight
intervening donor visits. **Zero of 73,728 probabilities changed per version.**
This tests a known, stable context handle, within the 48-slot capacity.
It does not cover unmarked domain changes, old knowledge overwritten within
a slot or memory exhaustion. The nine donors and six recipients cover real
observations including handwriting, markets, terrain, photographs, metrology
and text. All share a next-bit objective. Numeric encoding alone may transfer.
There is no demonstration of semantic transfer between tasks.

## Five research ideas in this implementation

These are small native adaptations. No external model, generated code or
original paper benchmark was run.

* [Latent Space Programming](https://latent-space-programming.github.io/) inspired
  the transient change to each resident's four-dimensional activation before
  its own decoder and vote. [steer.c](steer.c) can abstain or apply a bounded
  shift. The normal learning update gets the untouched tick after disclosure.
* [STIR](https://arxiv.org/abs/2602.04925) motivated six histories with
  private success and failure centroids. Each context supplies a contrast
  direction and a smoothed estimate of the next bit. Distance, sample support
  and past likelihood determine how strongly the system acts. The code does
  not claim success-minus-failure contrast alone caused the gain.
* [Hyperagents](https://arxiv.org/abs/2603.19461) motivated [search.c](search.c).
  An eight-byte task program travels with a twelve-byte proposal rule. The
  latter controls direction, radius and breadth of task edits, and the number
  and size of edits to its own successor. The successor must win through
  a descendant before its rule can persist. The interpreter stays fixed.
* [ErrorBook-RSI](https://arxiv.org/abs/2612.16674) motivated separate likelihood
  gains and harms and separate counts of correct decisions rescued and broken.
  Each rule offers two edits. The first 64 bits select one per rule and
  contract risky changes once. The next 64 bits independently test both
  descendants against the parent. Net regressions veto promotion except in
  the ungated control. A local veto cannot guarantee future retention.
* [Flex-RSI](https://arxiv.org/abs/2611.08946) motivated the same-start controls.
  [worker.c](worker.c) tests a frozen replacement at the inherited task and
  the learned rule at the original task. The extra fresh self-editing control
  in [verify.py](verify.py) also holds the ability to keep rewriting fixed.

In the pooled run 2,162 of 9,216 donor search windows accepted a changed
controller. This counts actual replacements. Later generations' ability to
improve a fresh recipient is measured separately. The [pooled change](POOLED.md)
keeps aggregate evidence about steering strengths, then exports only a
quantized program. The [rate change](RATE.md) adds one byte for a learned
update index. The recipient gets no prior activations or examples.

## Reproduce

Use Linux x86-64 with the repository sandbox, working anonymous pipes and
seccomp support. The measured build used GCC 14.2.0 and Python 3.12.16.
The [manifest](panel.json) pins each input's source, extraction and two
digests. Install the pinned versions in an isolated environment and run
from the repository's mind directory.

```sh
cd mind
python3 -m pip install -r steering/requirements.txt
export OPENBLAS_NUM_THREADS=1
make -f steering/Makefile rate-test
python3 -m steering.run --variant first --output local/steering
python3 -m steering.run --variant pooled --output local/steering-pooled
python3 -m steering.run --variant rate --output local/steering-rate
python3 -m steering.verify local/steering --variant first
python3 -m steering.verify local/steering-pooled --variant pooled
python3 -m steering.verify local/steering-rate --variant rate
python3 -m steering.compare
```

Each run requires a new output directory. All use the shared comparison lock.
Use `make stop` from the same directory to halt the active driver. The audit
contains the four publication digests per seed, accepted and vetoed changes,
retention traces by digest, wake checks and native work. Raw streams stay local.
The verifier recomputes each forecast and checks cumulative losses, all tariff
fields, donor-state isolation, and both the probabilities and entire updated
checkpoint on restart. This is a deterministic replay using the same native
implementation.

| Plan | Full replay and fresh control | Scores | Audit | Timing |
|---|---|---|---|---|
| [First](PLAN.md) | [Checks](first/VERIFY.md) | [CSV](first/results.csv.gz) | [JSONL](first/audit.jsonl.gz) | [Seconds](first/timing.json) |
| [Pooled](POOLED.md) | [Checks](pooled/VERIFY.md) | [CSV](pooled/results.csv.gz) | [JSONL](pooled/audit.jsonl.gz) | [Seconds](pooled/timing.json) |
| [Rate](RATE.md) | [Checks](rate/VERIFY.md) | [CSV](rate/results.csv.gz) | [JSONL](rate/audit.jsonl.gz) | [Seconds](rate/timing.json) |

Each version has 10,368 scores including overlapping prefixes. To regenerate
one summary, run `gzip -dc steering/pooled/results.csv.gz | python3 -m steering.report -`.
The 12 one-sided paired intervals adjust within each version. The versions
share an exposed panel. Treat comparisons across versions as exploratory.
The original digest-bound development data were unavailable locally, so this
separate pilot has no standing in the original 2% opportunity screen or its
sealed exams. It did not consume the hourly study's reserved ranges.

## Continue learning on new data

All 48 replayed snapshots are in the separate
[checkpoint branch](https://github.com/sunghunkwag/ast-grammar-induction-prototype/tree/mind/steering-state).
Use a matching seed, variant, trusted checkpoint and binary layout. Check the
compressed digest against SHA256SUMS and the uncompressed digest against the
audit record. For example, from mind after building the binaries, the following
starts a new stream in slot 9 and resumes it. Replace the two input paths with
locally available data. Slots 0 through 8 already hold the donors.

```sh
mkdir -p local
git show origin/mind/steering-state:pooled/seed-01.state.gz | gzip -dc > local/pooled-01.state
python3 -m steering.stream input-a --variant pooled --seed 1 --world 9 --load local/pooled-01.state --save local/next.state
python3 -m steering.stream input-b --variant pooled --seed 1 --world 9 --load local/next.state --save local/later.state
```

For a fresh learner omit `--load`. Give unrelated streams different handles.
The external judge alone opens the input. The learner receives each bit only
after its forecast has been scored. The stream driver saves a new private
checkpoint at the end of an invocation and refuses to overwrite an existing
one. Keep each invocation inside the 300-second worker lifetime. The 1,600-bit
recipient limit and four-pass replay cap apply to the pilot's disposable
evaluation mode. The streaming interface can continue from later checkpoints.

## Costs

Each primary run used 324,272,128 native neuron steps across all seeds,
including probes, restarts and local replay. Each verification used the
same again plus 4,915,200 steps for the fresh control. The endpoint tariff
at generation four allocates 1,230,848 steps per target. Programs are padded
to 2,208 bits or 2,216 in rate. A standalone local core needs 1,024 program
bits and 25,600 steps for 200 bytes. A single steering predictor needs
1,184 or 1,192 program bits plus the same fresh steps and any donor training.
A lone replay core needs 1,024 bits and 16 times the sum of fresh and historical
bit counts. The blend needs 2,048 bits and the padded endpoint steps.

The per-run search also makes 36,388,864 steering calls including controls,
probes and wakes. Pooled adds 21,495,808 action evaluations. Rate adds another
21,495,808 evaluations and 16 parallel trust updates per map per fresh bit.
These readouts and the bookkeeping take real time outside the neuron tariff.
The experiments match the endpoint native-step allowance. They do not match
total arithmetic. Isolated standalone costs matter for deployment.
