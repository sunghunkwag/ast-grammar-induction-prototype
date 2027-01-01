# Recheck both home experiments

Run inside `mind` on `mind/living-core`. Linux x86-64, GCC 14.2.0, Python 3.12.14 and NumPy 2.3.5 were used, plus Matplotlib 3.10.8 for the figure. The processes share four CPUs and 16 GiB. The original C worker and native evaluation were unchanged.

| Study | Prospective design | Frozen measurement | Data |
| --- | --- | --- | --- |
| [Update scales](SCREEN.md) | [d89db7f](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/d89db7f) | [98e54cf](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/98e54cf) | Homes 0–8, bytes 6025–6424 |
| [Growing history](HISTORY.md) | [b7da17b](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/b7da17b) | [928b898](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/928b898) | Same fragments, neutral predictions only |
| [Moving pointers](../cursor/SCREEN.md) | [88760d8](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/88760d8) | [d7bf164](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/d7bf164) | Homes 0–8, bytes 6425–6824 |

The history diagnostic was registered during the first run before inspection of its aggregate outcomes. A correction to the first verifier aligned the names of the evaluated and enabled work counters. Additional checks on label order, usage and selected contrasts strengthened the second verifier. Neither change affected any priced trajectory, data split or decision. The separate chronological copy replay is a post-run audit.

## Verify public results without the streams

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
make -f coupled/Makefile build/coupled
for pattern in 'test_plasticity*.py' test_scales.py test_neutral.py 'test_cursor*.py'
do
    python3 -m unittest discover -s tests -p "$pattern" || exit 1
done
python3 -m plasticity.verify
python3 -m plasticity.history
python3 -m plasticity.report
python3 -m cursor.verify
python3 -m cursor.replay
python3 -m cursor.report
```

Both verifiers check source, executable and archive hashes, recompute the unrounded decision by exact rational arithmetic on the stored costs, check all seed receipts, support choices, trajectory consistency, restart results and work. The history and replay commands verify existing receipts when present. A digest alone cannot establish disclosure order. With Matplotlib installed, `python3 -m plasticity.plot` regenerates the [chart](results/rounds.png).

Each archive ([rates](results/paths.npz), [pointers](../cursor/results/paths.npz)) uses NumPy with `allow_pickle=False`. The cost axes are 16 seeds, nine destinations, support then query, method in the corresponding summary's label order, cumulative raw loss at 25, 100 and 200 bytes. The forecast hashes omit the last axis and use all 1,600 little-endian 16-bit codes. The three state entries per fragment identify the entire pooled packet trace, final pooled state and entire fresh packet trace. Scale hashes follow foreign, historical local and shuffled order. Pointer rate hashes follow foreign, shuffled and historical local order. Pointer usage counts follow the order in [the table](../cursor/results/RESULTS.md). The growing pointer arrays index home, round, adaptive then restart, and prefix for costs only. The separate rate [history receipt](results/history.json) stores multipliers and prices, never destination observations.

## Recreate measurements and test recovery

Use a disposable checkout at the results revision. Move the two published results directories aside there and start with empty `local/plasticity` and `local/cursor` directories. Preserve the originals. Follow [the reconstruction guide](../predictive/REPRODUCE.md) to restore the home data, required proof files and all 16 generation-four coupled donor states. Historical reconstruction from scratch requires the original development inputs. The new measurements themselves use only the nine homes. With the environment and build above, run sequentially.

```sh
python3 -m plasticity.screen
python3 -m plasticity.history
python3 -m plasticity.report
python3 -m cursor.screen
python3 -m cursor.replay
python3 -m cursor.report
python3 -m plasticity.checkpoints
make -f coupled/Makefile coupled-test
```

The screen drivers refuse to overwrite a complete study. Each uses the exclusive comparison lock, four single-threaded jobs and at most one complete atomic receipt per seed. Use `make stop` for an intentional halt. Resume an interrupted command in the same checkout. The driver reuses complete matching receipts and repeats any incomplete seed. The two short diagnostics start from the completed archives. Neither study was interrupted. Timing and hashes of documents containing timing vary. Compare price, path, state and rate arrays directly. In the original workspace `plasticity.checkpoints` verified all 32 saved receipts and all 16 inherited checkpoints. The project suite passed 210 Python tests and the native tests.

## Compute and interpretation

The paired screens use the same 51,200 native neuron steps per 200-byte visit, plus a repeat pooled worker and a fresh local worker. The original packet and final state matched under the alternate packet schedule. The byte-81 seed 16 restart matched all 952 remaining packets and the synchronized states in each study. The two screens total **88,739,328** native steps, including 265,728 restart steps. The historical coupled training was reused from [existing evidence](../coupled/README.md). The worker checks 14,752 program bits for the full instrumented implementation. The prescribed opportunity denominator charges original pool loss plus 5,504 program bits and 51,200 / 65,536 per query. Support, search, the extra paths and their state are free in this deliberately optimistic eligibility test. Physical costs include them.

| Activity | CPU seconds | Elapsed seconds | Extra predictions beyond native packets |
| --- | ---: | ---: | ---: |
| Rate screen | 351.45 | 118.04 | 77,414,400 |
| Rate history and neutral replay | 3.14 | 3.16 | 2,995,200 |
| Pointer screen including history | 330.24 | 114.66 | 25,920,000 |
| Independent pointer replay | 27.48 | 27.53 | 691,200 |

The four analyses used approximately 712.32 CPU seconds. This excludes development, compilation, subsequent offline verification and tests. The [separate chronological audit](../cursor/replay.py) searched only prefixes with 4,939,233 substring lookups, generated 432 standalone trajectories before accounting for repeated panels, and matched all 864 requested trajectory hashes and 144 transferred table hashes. It checks Private, Adapt and Restart. It does not regenerate blended native forecasts. The [rate history replay](history.py) similarly limits its independent score calculation to neutral paths.

Support selection is implemented as an argmin on the support slice after computing the complete cost matrix for all fixed paths. Forecasts and choices have no dependency on query outcomes before disclosure. There is no separate timestamped receipt committing each support decision before the query calculation. Hindsight has no role in the native learner. No candidate reached the 2% implementation cutoff. The matched-compute newcomer experiment, replay competition, retention tests and independent exams remain unrun for both families.
