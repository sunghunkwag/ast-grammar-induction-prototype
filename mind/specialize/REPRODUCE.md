# Reproducing the reuse and specialization studies

All four opportunity screens missed the fixed 2% implementation threshold. None resulted in a new training run, retention test or transfer claim. The evaluation panels stayed closed. These studies used four adjacent sets of home continuations. The mechanisms and their references differ. A larger number in one row cannot be attributed solely to better modeling.

![Comparison of fixed decisions and the separate intervention](overview.png)

| Screen | Start byte | Protocol | Frozen code | Charged savings | Physical neuron steps | CPU s | Elapsed s |
| --- | ---: | --- | --- | ---: | ---: | ---: | ---: |
| [Competition tree](README.md) | 3,625 | 29ab672 | 93b3164 | 0.22817% | 29,624,064 | 168.23 | 58.39 |
| [Resident masks](../graft/README.md) | 4,025 | ed8fd37 | aa3fd86 | 0.55559% | 29,624,064 | 262.37 | 88.83 |
| [Retrieval](../neighborhood/README.md) | 4,425 | 3154abe | a144edb | 0.27862% | 29,624,064 | 430.93 | 134.52 |
| [Generation intervention](../neighborhood/FINDINGS.md) | 4,425 | 0f6a752 | be3e5d5 | Diagnostic only | 0 | 4.88 | 4.90 |
| [Source subsets](../coalition/README.md) | 4,825 | 9bab223 | 610ab32 | 0.09530% | 29,624,064 | 1,074.89 | 291.24 |
| Total from unrounded receipts | | | | | 118,496,256 | 1,941.30 | 577.88 |

Each primary study has 144 pairs of 200-byte support and query fragments. Each native trajectory ran twice and all 27 forecast codes and final states matched. Each study also checked an 81-byte checkpoint on seed 16, home 0 support. All 952 remaining predictions matched after restoration. The split and uninterrupted state comparison synchronizes a [redundant cache](../predictive/RESTART.md) by entering the same world on both paths.

Timing includes measurement, native reference runs, search, scoring and restart checks. Independent audits, tests, compilation, prior training and publication are additional. The physical work columns do not assign a step price to Python operations. Per-study receipts and reports give the extra search operations. No throughput or cost equivalence should be inferred between an exhaustive external search and a deployed agent. The opportunity tariff is deliberately optimistic. It charges the original pooled loss plus 5,504 program bits and 51,200 steps divided by 65,536 per query, granting the extra policies and search for free.

## Audit from the published source

Use the [reference toolchain](../coupled/REPRODUCE.md) from the `mind` directory. The offline checks need no raw streams or private states. Use a clean build since byte-identical native executables are part of the evidence. Printed timings remain those of the original runs.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
make -f graft/Makefile build/coupled build/graft-observer
python3 -m specialize.verify
python3 -m graft.verify
python3 -m neighborhood.verify
python3 -m neighborhood.history
python3 -m coalition.verify
python3 -m coalition.report
python3 -m specialize.overview
for scope in specialize graft 'neighborhood*' history 'coalition*'
do
    python3 -m unittest discover -s tests -p "test_$scope.py"
done
```

The full development suite runs with `make -f coupled/Makefile coupled-test` in the original development setup with its data. All 154 Python tests and native checks passed. A first invocation after adding a synthetic tie-order test found that the fixture lacked a seed and home identifier. Adding them fixed the test without changing any measurement or decision.

## Full remeasurement

Use separate copies for remeasurement. Follow the [reconstruction instructions](../predictive/REPRODUCE.md) for the pinned proofs, original nine home streams and [16 checked generation-four states](../coupled/results/states.csv). Rebuilding those original states from scratch requires the historical development setup. Each new opportunity screen itself opens only the nine home streams and verifies the donor checkpoints. No additional native learner was eligible, so no new checkpoint branch was created.

From `mind`, build both workers as above. Move the four existing study results directories aside in the disposable copy first. Then run the following with single-threaded numerical libraries and four CPUs.

```sh
python3 -m specialize.screen
python3 -m graft.screen
python3 -m neighborhood.screen
python3 -m neighborhood.history
python3 -m coalition.screen
```

Repeat the offline checks. History reads a completed neighborhood receipt and computes a new intervention only if its own receipt is absent. The output tables and archives contain scalar costs, hashes and aggregates. Auditing those cannot authenticate every per-bit decision without replay. Each screen takes the same exclusive comparison lock. Use `make stop` for a controlled halt. Rerun an interrupted diagnostic from the original bounded states. A timing-dependent receipt may have different hashes after remeasurement.
