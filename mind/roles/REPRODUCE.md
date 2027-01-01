# Reproduce the phrase and lag studies

Run from `mind` on branch `mind/living-core` at a revision containing both result sets. Use Linux x86-64 and at most four CPUs and 16 GiB. For byte-level comparisons match the original worker build and numerical environment, including GCC 14.2.0, Python 3.12.14 and NumPy 2.3.5.

| Study | Registration | Home support bytes | Home query bytes |
| --- | --- | --- | --- |
| [Phrase admission](../phrases/SCREEN.md) | [875a143](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/875a143) | [8425, 8625) | [8625, 8825) |
| [Lag ranks](SCREEN.md) | [6da2120](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/6da2120) | [8825, 9025) | [9025, 9225) |

The [phrase implementation](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/d2dd292) was frozen before measurement. The rank registration was conditional on phrase admission missing 2% charged opportunity. The [primary phrase result](../phrases/results/RESULTS.md) met that condition. The [additional history analysis](../phrases/HISTORY.md) was specified at [dbc1208](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/dbc1208) after examining the phrase result. Its outcome has no effect on either gate. The [role measurement](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/b916bde) and [phrase intervention](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/9851111) were frozen separately. The [matched exclusion protocol](ALIGNMENT.md) followed the primary role results at [837f1bf](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/837f1bf). Its [implementation](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/51b8c6b) was frozen before the replay.

## Verify a public checkout

Keep both published results directories intact. The commands below check the archived evidence without private streams or donor states. Keep the same single-thread settings for private replay.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
make -f coupled/Makefile build/coupled
python3 -m unittest discover -s tests -p 'test_phrases*.py'
python3 -m unittest discover -s tests -p 'test_roles*.py'
python3 -m phrases.verify
python3 -m phrases.report
python3 -m phrases.history
python3 -m phrases.aliases
python3 -m roles.verify
python3 -m roles.report
python3 -m roles.alignment
python3 -m roles.plot
```

The [shared audit](../judge/home.py) checks source and executable hashes, archive integrity, all seed receipts, native step counts, restart evidence and history summaries. The [phrase verifier](../phrases/verify.py) and [rank verifier](verify.py) check the archived decisions. The reports reproduce the tables. These checks can expose inconsistencies in the records. To establish that the forecast paths themselves reproduce from raw observations, use private replay below.

## Recover the decisions

Each study evaluates all 16 paired seeds on the same nine familiar homes. Every fragment starts with new private memory. Training uses the first eight disjoint 128-byte segments per home. A foreign fit uses segment `(seed - 1) % 8` of each of the eight other homes. The historical local control receives all eight segments of the destination. Both receive 1,024 bytes. The two screens use distinct support and query fragments, so direct differences between their scores do not isolate the mechanisms.

Read the [phrase archive](../phrases/results/paths.npz) and [rank archive](results/paths.npz) with `numpy.load(path, allow_pickle=False)`. The [phrase summary](../phrases/results/summary.json) and [rank summary](results/summary.json) list the exact column labels, inputs, work and timings. The axes of `costs` are seed, home, support then query, candidate and cumulative raw loss in bits at 25, 100 and 200 bytes. The `hashes` array omits the last axis. Each digest covers 1,600 wire codes in little-endian unsigned 16-bit order. The three `states` entries per visit identify the pooled packet trace, pooled final state and fresh packet trace.

All ranges below are zero-based and half-open. For each query take the minimum complete 200-byte loss over the reference and again over the expanded selection with free fallback.

| Study | Candidate count | Reference | Additional gate columns | Columns eligible for forward menus |
| --- | ---: | --- | --- | --- |
| Phrases | 169 | [0, 27) | [27, 29), [33, 35), [41, 169) | [0, 41) |
| Lag ranks | 51 | [0, 35) | [47, 49) | [0, 45) |

Sum those savings over 144 queries. Divide by the summed raw loss of column 0 plus 144 times the charge of 5,504 program bits and 51,200 / 65,536 bits for neuron steps. The decision requires at least 2% using exact fractions of the archived binary64 prices. This is a favorable estimate with extra fitting, search, storage and support costs waived. It cannot establish matched-compute transfer.

In the forward comparisons each menu selects the lowest complete support loss with ties resolved by the first index. That index remains fixed across query prefixes. Base uses the reference. Full adds only the online foreign method and Null adds its shuffle. Restricted comparisons omit native forecasts and blends while keeping neutral. The explicit forward menus are in the [phrase scorer](../phrases/score.py) and [rank scorer](score.py).

* **Phrases.** The additional columns represent online and frozen foreign mixtures, then all 64 fixed admission masks. Each method appears standalone and blended equally with the delayed native prediction. The blend uses unrounded external probabilities. The archive includes historical segment loss by mask, initial weights for foreign, shuffled and local fits, and six parser totals for each mask. The individual masks in the final search never enter forward selection. Four prespecified fixed controls also appear separately in the reference.
* **Lag ranks.** The six final columns give retrospective optima for one fixed mask, a mask per occupied cell and a mask per block, each standalone then blended. Only the cell pair enters the gate. The blend uses already rounded wire codes. The [table routines](tables.py) sum costs in units of 2⁻⁴⁹ bit, widening before combining training fragments. They independently price each reconstructed optimum. Training arrays follow home, segment, bank, cell and mask order. Banks are dynamic, absolute, anchored and excluded. Recipient cells and one-based lag identities cover 13 blocks per fragment, including the final 64 ticks. The archive also records fitted rules and realized block actions, including the retrospective choices.

## Check the evidence intervention

Both primary histories hold the recipient query fixed and increase the foreign sample to two, four, six and eight segments from each other home. For the [separate phrase analysis](../phrases/HISTORY.md), cross those four sample sizes with four levels of prior strength. With sample index g and strength index h, multiply the historical loss by h/g before division by 128. Each original diagonal path (g = h) must match its digest and prefix prices. Repeat after dividing one unit of initial mass among masks with identical historical cost profiles, using only the eligible training segments to define a profile.

The [history receipt](../phrases/results/history.json) indexes prefix costs by initial mass convention, destination, sample size, strength and prefix. With this receipt present, the command recomputes the prior weights and the [analysis](../phrases/results/HISTORY.md) from the archived data. If it is absent, the command takes the comparison lock and reconstructs the private trajectories before publishing the receipt atomically. Repeat the command if interrupted.

The diagnostic decomposes each change in mean prefix cost into the effects of changing sample size and changing prior strength. Positive changes indicate deterioration in this decomposition. The primary tables express positive savings as improvement. The history grid has one deterministic trajectory per condition and home. For the main paired comparisons seeds eight apart reuse donor panels. The eight-panel intervals and leave-one-home ranges describe sensitivity on these homes. All contrasts remain exploratory.

The post hoc [structural check](../phrases/results/ALIASES.md) proves redundancies in the parser and verifies every fixed-path minimum after removing redundant masks. It does not recompute the mixture. The two history grids address mixture sensitivity.

## Check the matched lag exclusions

The [alignment archive](results/alignment.npz) retains eight unique panels and their nine queries. The price and hash columns start with the original dynamic forecast followed by eight positions-only, eight updated-cell and eight refitted exclusions. Each stage drops residues zero to seven in order. The [receipt](results/alignment.json) records the original study hashes, implementation hashes, cost and full contrasts. The public check repeats each panel for its paired seed, rechecks both original conditions and reconstructs the contrasts from those prices. It cannot independently generate the other paths without the verified home data. The private replay acquires the comparison lock and reruns all 81 fragments when the receipt is absent. The archive and receipt each publish atomically, receipt last. If interrupted before the receipt, repeat the same command. The chart uses Matplotlib 3.10.8.

## Replay with private inputs

Use a disposable checkout of the same revision, leaving the original workspace and receipts intact. Follow the [checkpoint guide](../predictive/REPRODUCE.md) to restore the pinned worker controls, hash-verified home streams and all 16 original coupled generation-four donor states. Reconstructing missing historical donors from scratch would require the earlier development inputs. Both new screens themselves use only the nine original homes.

In the disposable checkout move `phrases/results` and `roles/results` aside and begin with empty `local/phrases` and `local/roles` directories. Apply the environment settings and build command above. Run sequentially and check the phrase decision before proceeding to the rank screen.

```sh
python3 -m phrases.screen
python3 -m phrases.verify --private
python3 -m phrases.report
python3 -m phrases.history
python3 -m phrases.aliases
python3 -m roles.screen
python3 -m roles.verify --private
python3 -m roles.report
python3 -m roles.alignment
python3 -m roles.plot
make -f coupled/Makefile coupled-test
```

The original C worker stays inside its Linux sandbox. The external Python judge prices its forecasts before disclosing each bit. Only the judge computes the hypothetical paths. The alternate packet schedule must match the pooled trace and final state. Seed 16 also checks the first home support checkpoint at byte 81 against the remaining 952 predictions and synchronized state.

Each screen takes the exclusive comparison lock. Use `make stop` for an intentional halt. Resume an incomplete screen with the same command after the lock is free. The driver rebuilds shared inputs, checks completed seed receipts and reruns unfinished seeds. It keeps at most one complete atomic receipt per seed and refuses to replace a completed summary. The rank screen checks the phrase decision and pins the exact phrase summary digest. Timings change on replay, so a new phrase summary also changes the rank run signature. Keep the two regenerated studies together. Compare numeric arrays, forecast digests, restart records and decisions with the originals.

## Interpret the work records

The `physical` and `steps_with_wake` fields distinguish external search operations from native execution, including the checkpoint check. Each native support or query visit uses two pooled executions and one fresh execution, each costing 51,200 neuron steps. The checkpoint comparison adds 519 × 256 steps per study. Four preparation workers finish before the paired native worker pool starts. Historical donor training is accounted for in the [coupled study](../coupled/README.md). Build time, tests and later offline checks are outside the screen timings. The history intervention is a separate measurement. Its receipt records the search and verification costs without adding any native steps.

| Measurement | Native steps | CPU seconds | Elapsed seconds |
| --- | ---: | ---: | ---: |
| Phrase admission | 44,369,664 | 370.812 | 124.245 |
| Phrase history intervention | 0 | 5.927 | 5.932 |
| Lag selection | 44,369,664 | 334.843 | 115.380 |
| Matched lag removals | 0 | 20.743 | 6.910 |
| **Total** | **88,739,328** | **732.325** | **252.466** |

Timings sum the four recorded intervals using unrounded values. Both native studies completed fresh with 16 atomic receipts each. Both reproduced all 952 post-wake packets and the synchronized state. The worker checks 14,752 instrumented program bits while eligibility uses the original 5,504 bits. The [phrase](../phrases/results/RESULTS.md) and [role](results/RESULTS.md) reports itemize candidate and search work. Each phrase posterior entry also incurs a wire-price lookup, 121,651,200 in the primary screen and 29,491,200 in the secondary replay. Those lookups are included in the reported times. The [history](../phrases/results/HISTORY.md) and [alignment](results/ALIGNMENT.md) reports include both secondary replay budgets. Counts are distinct from CPU instruction counts.

Both private audits passed, including every seed receipt and the original generation-four donor checks. The full coupled test target passed with 363 Python tests and the native checks. A clean public export must pass all 63 study tests and reproduce both gate decisions, the history analysis, the structural audit, the matched exclusions and the figure.
