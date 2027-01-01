# Intelligence Research Project

**The transfer result was inconclusive.** [All losses and costs](results/RESULTS.md) include two development generations, 16 paired seeds and six newcomers. [Reallocating all donor steps to solo replay](results/REALLOCATION.md) also left the advantage uncertain. No sealed exam or replication family was opened. The historical `mind/seed` ref was unavailable. This study defines a try as one byte. Its losses cannot be directly compared with the historical ones.

The [cross-domain generator](fusion/FINDINGS.md) improved fixed-budget endpoint prediction across the six public development streams. None of the three variants cleared the four-generation gate.

The [inheritance screen](birth/README.md) found only 1.01% potential savings from choosing a subset of the previous donor’s addresses at birth.

The [hidden representation experiment](lens/README.md) tested three causal rules. All three failed the [four-generation gate](lens/results/RESULTS.md).

The [trust experiment](trust/README.md) combines a transferred predictor and a local one using previous errors and current neuron disagreement. Its four-generation transfer test failed. The full measurements and controls are [published here](trust/results/RESULTS.md).

The [causal hiring experiment](hiring/README.md) extends the same native neurons with a learned scoring rule. It failed the four-generation development gate. Its controls, evidence and checkpoint are separate from the earlier comparison below.

## What runs

[Native neurons](core/mind.c) turn up to seven past bits and a gate on a speaker's learned vector into a private address. A cell stores a learned four-vector. Each neuron emits a vector and a probability. Each listener sends its own error signal back one hop. It never relays a received correction. Relative squared error updates the weight of each vote. Every 256 observations an incumbent can lose its place to a locally trained challenger with a rewritten address, connection or learning rule. Rewrites are bounded data interpreted by C.

Depth can change as connections change. The width stays at eight in this study. Each world has its own history, learned vectors, random state and unfinished trials. The only exported information is eight bytes of address instructions per slot from the most recent publication. The opaque world handle selects storage. No format, kind or other semantic features enter the predictor.

[The judge](judge/referee.py) runs outside the learner. It charges the probability of the next bit before the bit crosses the pipe. Each scored stream segment costs an additional 128 bits per resident plus one bit per 65,536 neuron steps. A resident and its challenger each take one step per input bit. The current tariff charges for a program again on each scored visit. It does not yet charge full persistent memory rent. [The sandbox](core/box.c) limits each learner to two pipes, 256 MiB and 300 CPU seconds. The judge enforces a 300 second wall deadline. Only trusted data preparation and checkpoint helpers need network access.

## Reproduce

Use a fresh checkout of `mind/living-core`. The reference build used Linux x86-64-v2, GCC 14.2.0 and Python 3.12.14. See [data versions and terms](worlds/README.md) before downloading. The raw sources and extracted streams stay outside Git. Run these commands from the repository root.

```sh
cd mind
make
python3 worlds/fetch.py --extension
python3 worlds/fetch.py --extension --check
make test
make prove
python3 verify_lifetime.py
make rate
make compare
python3 summarize.py
python3 -m judge.oracle
python3 -m judge.oracle --verify local/comparison.ckpt
python3 -m judge.foreign
python3 -m judge.reallocate
python3 replay_report.py
python3 lifetime.py --rounds 2
python3 work.py
```

`make prove` writes the calibration files required by the drivers. `make compare` resumes an interrupted comparison and skips finished jobs. The offline verifier starts from seed 16 without any checkpoint, runs the donor and continuation trajectories and checks every visit against the published ledger. The summary command regenerates the evidence under `results/`, including new timings. The lifetime command adds rounds to existing state. Use it once for the two-round reproduction. [The continuation protocol](CONTINUATION.md) specifies the offsets and the preselected shared seed. Both hindsight analyses use home data only. They cannot change the live state. See [the foreign-credit protocol](FOREIGN.md).

## Restore or stop

In a separate clean checkout, complete the build, data verification and `make prove` first. Run the following in `mind/` to restore the current remote copy without advancing it.

```sh
python3 -c 'from pathlib import Path; from checkpoint import fetch; print(fetch(Path("local/lifetime.ckpt")))'
python3 wake.py local/lifetime.ckpt > build/continued-wake.json
cat build/continued-wake.json
python3 life_report.py
```

The last command audits the published two-round state and regenerates its ledger. It expects that exact stage of the lifetime. A restore refuses to replace an existing local file. The verifier compares the downloaded snapshot against the local one, then compares the next 512 predictions and the entire advanced state in separate processes. Exact resumption requires matching source, binary and data digests. A local verified backup ends in `.bak`. The study's receipts cover the [first publication](results/comparison-wake.json) and [24-world continuation](results/continued-wake.json).

Use `python3 lifetime.py --rounds 1` for one additional local round. Add `--publish` only on the authoritative continuing machine. Both training drivers save locally after each finished unit. With publication enabled they check for 1,750 elapsed seconds between remote saves at unit boundaries and publish on completion. The branch `mind/live-state` contains one reachable revision. Its guarded update refuses unexpected contents or a concurrent change. A Git host may retain unreachable objects. These finite jobs stop when done. There is no idle timer or perpetual service.

From a second terminal, `make -C mind stop` stops the current comparison, lifetime or either registered follow-up driver in this worktree. It leaves the last complete local checkpoint available. Any open learner exits when its pipe closes.

## Scope

All 24 development kinds are prediction streams. No actuator, reward-driven self-modification, learned population size, paid offspring, sleep compression, trade or active exploration is claimed. The first independent comparator could not redirect donor work to a single target. The [follow-up](REALLOCATION.md) gives each lone learner that budget for causal replay. The [formal gates](PLAN.md) require unseen families and independent replication. See [the observed limits on address mutations, hiring and foreign credit](results/FINDINGS.md). Correct recovery and higher throughput establish neither transfer nor a leap.
