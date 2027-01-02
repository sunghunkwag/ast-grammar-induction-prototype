# Reproducing the partial-change experiment

Use the `mind` directory on `mind/living-core`. The Linux x86-64 workspace had four CPUs and 16 GiB, Python 3.12.14, GCC 14.2.0, NumPy 2.3.5, SciPy 1.17.0 and Matplotlib 3.10.8. Different libraries, compilers or fonts can change hashes.

## Decision history

* The [registration](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/425452c) preceded the [frozen screen](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/a9582ee) and the run. The [schedule analysis](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/ca18fe5) and [two-revision limit](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/b3d083f) were recorded while scoring, before inspecting outcomes.
* The [diagnostics](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/39650dd) were frozen before inspecting the primary scores. The [primary evidence](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/231ba94) and [independent checks](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/9071697) include failures. The only qualifying comparison was the registered foreign table on all home visits.
* Two [post hoc questions](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/9668302) followed those results. The [depth enumeration](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/480977c) and [retention calculation](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/19eee8e) were frozen before their respective runs. A synthetic tie exposed different rounding of equal rational probabilities. Reducing each fraction before taking log bounds fixed the issue before enumeration on real inputs. This affected only the secondary normalization diagnostic.
* [All evidence](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/b6dc028) uses the same nine homes. No new observations entered the follow-ups. Support and query occupied logical bytes [16425,16625) and [16625,16825). Weather alone used [4800,5000) and [5000,5200) of its verified 2016–2025 continuation. Earlier fitting always used the initial 1,024 original bytes.

## Accounting

| Production calculation | CPU seconds | Elapsed seconds |
| --- | ---: | ---: |
| [Screen with fitting, all comparisons and restart](results/summary.json) | 687.710 | 217.656 |
| [Acquisition order](results/order.json) | 10.376 | 10.384 |
| [Independent replay, attribution and capacity](results/diagnostic.json) | 78.558 | 34.430 |
| [Intermediate depth enumeration](results/depths.json) | 42.188 | 42.247 |
| [Historical retention](results/retention.json) | 0.170 | 0.171 |
| **Total from unrounded receipts** | **819.002** | **304.887** |

Production used no partial receipts. Elapsed seconds sum job durations. These receipts include training, search and scoring within each job. They exclude [original donor training](../coupled/REPRODUCE.md), separate verification, compilation, tests, rendering and publication. Additional private audits of the primary, independent and intermediate-depth calculations took 29.101, 39.684 and 38.015 elapsed seconds. Separate order and retention checks took 6.719 and 1.510 seconds. Tests overlapped some jobs.

* The [work inventory](results/RESULTS.md#computation-memory-and-restart) includes 1,165,320 historical change positions, 19,810,440 action prices, 7,774,236 online action prices, 1,260 regular fits, 225 projections, 102,297,600 external prices and 2,030,400 additional grid prices. Of 44,369,664 native neuron steps across the paired checks and restart, 132,864 checked recovery. The sandbox ran 864 visits and compared 460,800 packets. Seed 16 woke after support byte 81 and reproduced all 952 remaining predictions and synchronized state.
* The order analysis reused 127 even subsets per home. Independent checks reproduced 2,448 primary width paths and 153 mixtures, checked 129,600 posterior decisions, priced 17 actions at 230,400 query positions, and verified all 13 appended forecasts on 144 paired fragments across the eight panels. Two full suffix searches independently visited 230,400 positions each. Retention reconstructed 90 policies, scoring 881,280 penalized action costs.
* The denominator is 165,596.010161 pooled bits plus 144 × (5,504 + 51,200 / 65,536), or 958,284.510161 bits. The sandbox worker declares 14,752 program bits. The original optimistic tariff waives additional fitting, support, selection, inference, search and storage. Native schedules were paired, and the historical foreign and local fits used equal amounts of data. A compute-matched native transfer and retention trial would require a qualifying result first.

## Public checks

The full test target passed its native checks and 1,265 Python tests in 492.509 seconds. Discovery for that run preceded the four depth tests and seven retention tests. A clean export of [b6dc028](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/b6dc028) without private data or checkpoints passed all 58 study tests and reproduced all 14 result hashes. A printed failure of a scientific criterion is expected.

```sh
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
make -s -f coupled/Makefile build/coupled
python3 -m unittest discover -s tests -p 'test_partial*.py'
sha256sum partial/results/* > build/partial.sha
python3 -m partial.verify
python3 -m partial.report
python3 -m partial.order
python3 -m partial.order_check
python3 -m partial.diagnostic
python3 -m partial.depths
python3 -m partial.retention
python3 -m partial.plot
sha256sum -c build/partial.sha
```

Load NumPy archives with `allow_pickle=False`. Verification rebuilds aggregates, estimates, decisions, orders and reports from these arrays. Rebuilding forecasts from observations requires private inputs.

* [Paths](results/paths.npz) index costs by seed, home, support or query, path, then prefix. Forecast digests use unsigned little-endian 16-bit codes. Historical prices index home, segment, width, cell, then weight. Table digests use unsigned bytes. Subset records are eight paired fits, 127 nonempty even subsets in increasing mask order and Local. The constant-penalty comparisons and final removal have separate arrays.
* [Diagnostics](results/diagnostic.npz) index prices by home, panel, window, earlier appearance, proposal hit and rule in the [registered order](SCREEN.md#controls-adaptation-and-acquisition). The tail and complete query at one width are separate. The grid indexes home, width, window, cell and action. Its sums and the free per-bit floors are in trillionths of a bit.
* [Depths](results/depths.json) stores per-home, width and window totals in the order in [values](depths.py). For the supplementary home intervals use the normalized contrast in column 2 from each window of `contrasts`, average over panels within each home and use the Student interval with eight degrees of freedom. [Retention](results/retention.json) includes the original integer price totals, masks and per-fold results.

## Private reproduction

In a disposable checkout, restore the nine original homes and the 16 generation-four states from the [checkpoint guide](../predictive/REPRODUCE.md), keep the earlier evidence through [Analogy](../analogy/REPRODUCE.md), and restore the [weather continuation](../worlds/CONTINUATION.md). Keep the build and thread limits above. Begin without `local/partial` and set aside only the disposable copy of `partial/results`.

```sh
set -e
python3 -m worlds.continuation --check --strict
python3 -m partial.screen
python3 -m partial.verify --private
python3 -m partial.order --run
python3 -m partial.order_check
python3 -m partial.report
python3 -m partial.plot
python3 -m partial.diagnostic --run
python3 -m partial.diagnostic --private
python3 -m partial.depths --run
python3 -m partial.depths --private
python3 -m partial.retention --run
python3 -m partial.retention
make -f coupled/Makefile coupled-test
```

Run one production job at a time. The comparison lock guards production. Resume an interrupted command with the same inputs only after the lock is free. The screen checkpoints per home and seed. Diagnostics checkpoint each home. The three smaller jobs write atomic completion receipts. Compare forecasts, numerical arrays and decisions. Timings and dependent hashes will differ.
