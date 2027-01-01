# Reproduce the reset and conditional lag studies

Both runs used the same Cloud workspace, four CPUs and 16 GiB, with Linux x86-64, GCC 14.2.0, Python 3.12.14 and NumPy 2.3.5. The chart uses Matplotlib 3.10.8. Use the `mind` directory on `mind/living-core`.

| Study | Prospective specification | Frozen code | Data |
| --- | --- | --- | --- |
| [Discarding counts](SCREEN.md) | [59370b4](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/59370b4) | [e381e9c](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/e381e9c) | Familiar bytes 6825–7224 |
| [Conditional lag questions](../branching/SCREEN.md) | [9fd35f5](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/9fd35f5) | [3e21f47](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/3e21f47) | Familiar bytes 7225–7624 |
| [Source grouping](../branching/SOURCES.md) | [d2dab10](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/d2dab10) | [aca0104](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/aca0104) | Same conditional lag fragments and programs |

The grouping question was specified after the primary results and before the grouping comparison. It has no bearing on eligibility. The independent chronological replay checks conditional predictions for already selected structures. Neither changes the forecasts or the gates.

## Public evidence

These commands verify the compact archives, rebuild both decisions and check the published tables without raw data or donor states. They also run synthetic and archive tests. Existing secondary receipts are checked without replaying observations. Replaying on actual bits is a separate operation described below.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
make -f coupled/Makefile build/coupled
python3 -m unittest discover -s tests -p 'test_renewal*.py'
python3 -m unittest discover -s tests -p 'test_branching*.py'
python3 -m renewal.verify
python3 -m renewal.report
python3 -m branching.verify
python3 -m branching.report
python3 -m branching.chronology
python3 -m branching.sources
python3 -m branching.plot
```

Load [reset](results/paths.npz) and [tree](../branching/results/paths.npz) archives with NumPy and `allow_pickle=False`. Each summary records method labels, work, hashes, seed values and home omissions. Prefix prices are cumulative raw bits. The axes of `costs` are 16 seeds, nine destinations, support then query, method and 25/100/200-byte prefix. Forecast hashes omit the prefix axis. They cover the 1,600 codes in little-endian unsigned 16-bit order. The three state digests identify the pooled packets, final pooled state and fresh packets. The final three reset paths and final two tree paths are retrospective. The three support fits for trees are in-sample on support only. All query settings for the forward comparison use support alone. Selection is implemented by slicing the complete price matrix. No separate timestamped selection receipt precedes the query calculation.

Reset records contain foreign, permuted and historical local prior hashes in that order. The ten fixed or evidence-driven schedules and the three independent retrospective schedules have reset counts and hashes over 99 one-byte flags. Tree records store 15 internal lag indices per program in heap order, with zero denoting a leaf. Occupancy gives the number of visited leaves and the largest leaf count. The growing diagnostics have axes destination and round with prefix or program axes as appropriate. Adjacent changes count changed boundaries or changed forecast codes. The source regrouping [receipt](../branching/results/sources.json) records support and query prices for the eight mixed panels, eight individual foreign homes in index order, historical local tree and support tree. It also records the two methods of selecting from each menu.

Both searches accumulate the official wire losses as integers on the exact 2⁻⁴⁹ grid. Resetting uses checked unsigned 64-bit segment sums. Tree pooling widens before summation to avoid overflow on longer histories. The final implementation gates use exact fractions of the stored binary64 whole-trajectory prices. Scalar verification rechecks support selection, cost and the gate. Hashes alone cannot establish pre-disclosure timing, that every segment or split was searched, or the source of a particular program. Independent tests cover small exhaustive cases, timing, corruption, ties, overflow and boundaries.

## Recreate trajectories

Use a disposable checkout of the same revision. Move both published results directories aside there, starting with empty `local/renewal` and `local/branching` directories. Keep the originals safe. Restore the home files, pinned proof files and all 16 original coupled generation-four checkpoints using the [existing guide](../predictive/REPRODUCE.md). Reconstruction of the historical donors from scratch separately requires the original development setup. The two studies themselves open only the nine home streams. The [shared driver](../judge/home.py) validates all home digests and donor checkpoint chains. Build the worker and set the environment above, then run in order.

```sh
python3 -m renewal.screen
python3 -m renewal.verify --private
python3 -m renewal.report
python3 -m branching.screen
python3 -m branching.verify --private
python3 -m branching.report
python3 -m branching.chronology
python3 -m branching.sources
python3 -m branching.plot
make -f coupled/Makefile coupled-test
```

Both drivers hold the exclusive comparison lock. For an intentional halt use `make stop`. Repeat the interrupted command in place. Shared tables are recomputed and one completed, version-bound, atomically written receipt per seed is reused. A partial seed is repeated. A completed result cannot be overwritten by the driver. Short diagnostics restart from their archived inputs. No interruptions occurred in these two runs. Timings and any digest covering timing may vary. Compare the arrays themselves and the aggregate decisions. The local private verifiers checked all 32 receipts against the published arrays and the original donor states. The project suite passed 255 Python tests and the native checks.

## Costs and limits

Each study executed 864 visits of 51,200 native neuron steps and an additional 132,864 restart steps. The repeated pooled visit used an alternate packet schedule and matched all 27 outputs per tick and the final state. In each study the 81-byte seed 16 restart reproduced the 952 remaining packets and the synchronized state. The two screens together used **88,739,328 native steps**. Previously trained coupled states were reused from [the earlier study](../coupled/README.md). The instrumented worker checks 14,752 program bits. The registered comparison uses original pool raw cost plus 5,504 program bits and 51,200 / 65,536 per query. It waives extra search, support and program costs. Both studies give optimistic opportunity bounds. Neither is a matched-compute development trial.

| Activity | CPU seconds | Elapsed seconds | Additional work |
| --- | ---: | ---: | --- |
| [Reset screen](README.md) | 276.17 | 97.88 | 4,363,200 segment alternatives plus controls |
| [Tree screen](../branching/README.md) | 286.82 | 114.42 | 135 fits, 258,062,976 table predictions plus control and history replays |
| [Independent tree audit](../branching/results/chronology.json) | 1.74 | 1.75 | 1,275,200 forecasts, 4,748,427 lag lookups |
| [Matched regrouping](../branching/results/SOURCES.md) | 1.07 | 1.07 | 518,400 forecasts, 1,996,190 lag lookups |

The four analyses took approximately 565.79 CPU seconds. Timings exclude compilation, development, the test suite and subsequent offline checks. The independent tree audit compared 4,356 trajectories and 13,068 prefix prices, with 797 distinct fragment-program combinations. History trajectories are deterministic for a given destination and reused across rounds. Seed pairs eight apart share training panels. Newcomer adaptation, forgetting under sustained training, the matched replay challenge and sealed examinations remain unmeasured for these two mechanisms.
