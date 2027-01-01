# Reproduce the predictive state and period screens

Run from `mind` on `mind/living-core`. The original platform is Linux x86-64, GCC 14.2, Python 3.12.14, NumPy 2.3.5 and SciPy 1.17.0. Use at most four CPUs and 16 GiB. The reference state is the [previous coupled study](../coupled/REPRODUCE.md). There is no additional trained checkpoint to publish. Both screens missed the 2% criterion. The observer uses exactly the existing C learner inside the sandbox.

## Recheck published scalar evidence

The offline commands require the matched compiler and source versions. They need no raw streams or saved donor weights. A native trace test in the full suite requires the original donor files. The independent bound verification compares exact rational representations of the recorded floating-point numbers. It cannot reconstruct private observations or refit the original gradients.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
make -f predictive/Makefile build/coupled build/predictive build/predictive_layout
python3 -m predictive.verify
python3 -c 'from predictive.null import verify; print(verify()["pooled"])'
python3 -c 'from cycle.screen import verify; print(verify()["decision"])'
python3 -m cycle.portability
python3 -m unittest discover -s tests -p 'test_predictive*.py'
python3 -m unittest discover -s tests -p 'test_cycle*.py'
python3 -m unittest discover -s tests -p 'test_portability.py'
```

The cycle archive contains one binary64 array named `losses`. Row order follows [visits.csv](../cycle/results/visits.csv). Columns correspond to the 640 labels in [summary.json](../cycle/results/summary.json). Load with NumPy and `allow_pickle=False`. The portability command verifies an existing result or writes a new one if absent. The full project tests run with `make -f coupled/Makefile coupled-test`.

## Remeasure from private checkpoints

Use a second clean checkout, verified home data and copies of the original 16 coupled generation-four checkpoints under `local/coupled`. Restore the original build and pinned control receipts as described in the [coupled guide](../coupled/REPRODUCE.md). If the local state is unavailable, reconstruct all seeds by running `python3 -m coupled.run` using those published proofs and all fifteen original development streams. This separate reconstruction requires development newcomers. The new screens themselves open only the nine homes, check all source digests and verify the four recorded donor hashes per seed before using the final state. The single remote tip stores seed 16, so it cannot replace the entire matched panel.

```sh
make -f predictive/Makefile predictive-screen
python3 -m predictive.verify
python3 -m predictive.null
python3 -m cycle.screen
python3 -m cycle.portability
```

Keep the single-thread environment variables above. Each new screen takes the comparison lock. `make stop` halts the current driver. The screens are bounded analyses without persistent weight updates. If interrupted, rerun the incomplete screen from the fixed donor checkpoints. Do not run a second worker pool while the lock is held. Receipt hashes involving elapsed time can change on remeasurement. Check all original data and study digests before comparing new measurements with the published evidence.

## Work ledger

| Activity | Physical neuron steps | Recorded CPU seconds |
| --- | ---: | ---: |
| Initial run stopped at the restart assertion | 46,677,760 | unavailable |
| Independent split diagnosis | 102,400 | incomplete |
| Predictive screen including full reconstruction | 46,728,960 | 342.81 |
| Internal differencing controls | 29,491,200 | 226.80 |
| Cycle opportunity and restart | 29,624,064 | 277.51 |
| Total | 152,624,384 | at least 847.12 |

Physical steps include independent reference executions. CPU figures include numerical fitting, path search and scoring for the completed runs. The initial run stopped before timing receipts were written. Its cost is not hidden inside the successful count. The scalar portability analysis, builds, tests, offline audit, previous training and network operations are outside the recorded CPU totals. No changes to the data, learner, objective or cutoff were made to resolve the [restart discrepancy](RESTART.md).
