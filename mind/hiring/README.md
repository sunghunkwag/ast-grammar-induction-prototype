# Learning how to hire neurons

**The transfer wall held.** Only seed 6 met all three positive, nonshrinking improvement requirements. The [registered test](PLAN.md) required at least 12 of 16. All three mean gains were positive, but the third shrank and all three paired 95% intervals included zero. The 12 exam kinds and the 12 replication kinds remain unopened.

[Results and uncertainty](results/RESULTS.md) · [All 2,688 target measurements](results/targets.csv) · [All 576 donor measurements](results/donors.csv) · [Paired differences and checks](results/summary.json)

## What did transfer?

The [C implementation](router.c) learns a shared 4 × 4 matrix that scores each neuron's current voice. A favorable score increases its influence on the next prediction. After the independent judge charges and reveals the bit, the learner updates the matrix in the direction that would have increased the probability of that outcome. Each vote's contribution depends on how far it was from the mixture. The rule can learn to distrust an unhelpful voice pattern. It lacks access to the current answer or future samples. The matrix supplies no correction to the original neurons. This isolates hiring from changes in the underlying search and memory.

At 200 fresh bytes in generation 4, relative to the original mixture, the learned rule saved 0.01566 bits per byte [0.01081, 0.02051] in the matched comparison. All 16 seed means favored it. Compared with learning the same rule from zero on the target, inheriting it saved 0.01369 [0.00947, 0.01792]. Updating an inherited rule on the target saved only 0.00068 [0.00041, 0.00096] over leaving it frozen. This points to a useful inherited preference with little further adaptation in these short streams.

The first-generation home reduction was **0.0570%** under the original common tariff. The 24.17% oracle saw the correct answer at every tick. Its much larger savings remain unavailable to this causal policy.

## Why it fell short

* Against the equally funded solo learner, generation 4 saved 0.04889 bits per byte [−0.05007, 0.14786]. Nine seed means were positive. Aviation and machine code favored replay. The overall result is inconclusive.
* Most of the change across generations also occurred with the original weights. Across generations 1 to 4 the primary learning cost fell by 0.07711 with the new rule and 0.06809 with the original. The additional reduction was 0.00902 [0.00452, 0.01352]. The final transition contributed −0.00016 [−0.00485, 0.00453] of additional progress.
* At the observed generation 4 difference, a 200-byte target saved about 3.13 raw bits relative to legacy while the matrix cost 512 bits. Charging actual program sizes per visit and sharing donor charges across six recipients yields 60.8490 bits per byte for full, 42.9447 for legacy and 14.8179 for solo. This tariff dominates the short observation window.
* Each generation ends with the same donor order. The base overwrites its exported programs, so the latest bundle comes from the multilingual stream. The matrix accumulates across all nine donors. The old address mutation parity bias is unchanged. The six development prefixes were used repeatedly with isolated births. The results do not measure transfer to new families or retention over long horizons.

A useful follow-up would estimate a causal upper bound for choosing **when** to trust the inherited rule using only past disagreement and forecast errors. Require a home feasibility check before adding that mechanism. This design has one failed development test. No tuning followed this test.

## Evidence and costs

The [frozen experiment](PLAN.md) used seeds 1–16 on a four-CPU, 16-GiB machine. One donor lifetime per seed was checkpointed after every generation. Each generation produced six isolated births per arm. All seven arms paid for the same number of neuron steps and routing updates through 200 fresh bytes. The controls also performed the routing arithmetic, including discarded updates. The solo learner replayed only its own previously observed bits. The 25- and 100-byte checkpoints match fresh sample counts while solo is still spending that replay allocation. No claim of equal CPU time is made.

The matched comparison executed 370,802,688 neuron steps including search and evaluation. The measured job segments used 436.43 CPU seconds in total and the four-worker driver finished in 153.789 elapsed seconds. These are separate from the [successful calibration](results/controls.json) with 10,139,648 steps, [alternating speed checks](results/speed.json) with 50,331,648 steps and [remote restore check](results/restore.json) with 1,196,032 steps. Together those published runs took 432,470,016 neuron steps. Totals exclude compilation, downloads, unit tests, offline aggregation and an aborted preflight whose reference function only supported two generations. The replacement replay check independently enumerates all four schedules and verifies agreement with the earlier two. No comparison began before calibration passed.

On the same 65,536 speech bytes, median single-threaded kernel speed was 19.95 million neuron steps per CPU second with the rule and 33.91 million in the original executable. Both omit per-bit scoring and pipe traffic. The slower learned path is a real cost. The [external judge](../judge/hiring.py) confirmed unchanged legacy losses for generations 1 and 2, 100 no-op rejections and 100 prefix checks through the first differing bit. Tests also compare the gradient with an independent finite difference, reject access to earlier worlds after a fork and reproduce the simultaneous seed condition.

## Reproduce from the repository root

Use the [reference build and data requirements](../worlds/README.md) on Linux x86-64-v2 with GCC 14.2.0 and Python 3.12.14. Start in a clean checkout to avoid resuming local checkpoints. The commands regenerate evidence, including machine-dependent timings.

```sh
cd mind
python3 worlds/fetch.py
make test
make hiring-prove
make hiring-run
python3 -m hiring.report
make hiring-speed
python3 -m hiring.restore
```

The stop command from the repository root is `make -C mind stop`. The next `make hiring-run` resumes the latest complete generation for each seed. Use `Trial.score` for paired vote streams. The inherited single-probability methods in the version 1 transport do not implement this two-probability wire format.

The seed 16 checkpoint on `mind/hiring-state` is separate from the earlier `mind/live-state`. Verification downloads the new state into temporary storage, reconstructs 36 home visits from birth, checks all four intermediate hashes and compares 512 further predictions and the entire updated state. The verification command does not publish. The four-generation research job is complete.
