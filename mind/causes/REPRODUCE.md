# Reproduce the cause-growth study

Use the research branch `mind/living-core` and work from `mind`. The recorded environment was Linux x86-64, GCC 14.2.0, Python 3.12.14, NumPy 2.3.5 and Matplotlib 3.10.8. Use at most four CPUs and 16 GiB. Matching the build, numerical stack and fonts matters for exact executable, trajectory and figure digests.

| Measurement | Registration | Calculation frozen | Evidence | CPU seconds | Elapsed seconds |
| --- | --- | --- | --- | ---: | ---: |
| Growth | [ef81beb](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/ef81beb) | [93627ae](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/93627ae) | [87a5668](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/87a5668) | 505.25 | 170.94 |
| Fitting objective | [5b8cce6](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/5b8cce6) | [0b3cf13](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/0b3cf13) | [87a5668](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/87a5668) | 211.36 | 64.35 |
| Block selection | [5061a3d](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/5061a3d) | [0a8c143](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/0a8c143) | [5e00177](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/5e00177) | 30.06 | 18.75 |
| Normalization | [d8de8d5](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/d8de8d5) | [da74af3](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/da74af3) | [3950f6b](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/3950f6b) | 11.34 | 11.36 |
| **Total from receipts** | | | | **758.01** | **265.41** |

Time covers the recorded calculation intervals, including preparation, selection, scoring and internal checks. It excludes original donor training, the reserved weather acquisition, development work, tests, standalone audits, report rendering and Git operations. No previous generation was retrained. The [coupled study](../coupled/REPRODUCE.md) accounts for donor history. Details of search and evaluation costs appear in each report.

## Public checks

Use a clean export with the published archives. These commands require no observations or donor checkpoints.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
make -s -f coupled/Makefile build/coupled
python3 -m unittest discover -s tests -p 'test_causes*.py'
python3 -m unittest discover -s tests -p 'test_continuation.py'
sha256sum causes/results/* > build/causes.sha
python3 -m causes.verify
python3 -m causes.report
python3 -m causes.generalization
python3 -m causes.timescale
python3 -m causes.normalization
python3 -m causes.plot
sha256sum -c build/causes.sha
```

The [verification code](verify.py) reconstructs historical fits, action vectors, aliases, support menus, trajectory minima, duplicate counts, seed receipts and the exact gate. The [objective audit](generalization.py) uses one price per distinct 32-width decision vector in lexicographic order, including the unselected vectors. It separately reconstructs the 4,096-way minima and fitted objectives on each training panel. The [clock audit](timescale.py) checks block refinements and the comparison arithmetic. The [normalization audit](normalization.py) verifies integer products of certificate endpoints. Authenticating original predictions, minima, normalizers and restart behavior requires the private data. A checksum of a locally saved forecast cannot substitute for independent reproduction.

Load NPZ archives using `numpy.load(path, allow_pickle=False)`.

* [paths.npz](results/paths.npz) contains raw prefix costs indexed by seed, destination, support or query, method and prefix of 25, 100 or 200 bytes. The [summary](results/summary.json) lists column names and numerical results. Wire hashes cover sequences of 1,600 unsigned little-endian 16-bit codes. Rules and choices use foreign, shuffled and local order. Training has home, fragment, width minus two and schedule axes. The grid stores four reference and five forced schedules by width. Costs for the grid and training are in 2⁻⁴⁹-bit units.
* [objectives.npz](results/objectives.npz) contains the mask prices, vector counts, masks, historical rates, recipient prices and digests. There are 72 training cells in home then fragment order followed by 18 recipient cells in home then support/query order. The mask axes are home, panel and method in Stage, Joint, Mixture, Local mixture order. Historical rates exclude the last method and end with width and mixture objectives. Recipient costs insert the fragment axis before method. The [objective receipt](results/objectives.json) binds all 90 cells.
* [timescale.json](results/timescale.json) gives the best integer sums in 200, 100, 50, 25, 10, 5 and 1-byte blocks, per-home rounding ceilings and assigned bank digests. [normalization.json](results/normalization.json) stores only aggregate normalizer intervals and hashes. Each home appears once in manifest order.

## Private replay

Keep the existing experiment intact. In a **separate disposable checkout** follow [the restoration guide](../predictive/REPRODUCE.md) to supply the verified original nine home files, original 16 G4 states, controls and executable. Retain the published carry, edges and span results. Move the published `causes/results` aside in the disposable checkout and start with an empty `local/causes` namespace. Use the build and thread limits above. Run sequentially.

```sh
python3 -m causes.screen
python3 -m causes.verify --private
python3 -m causes.report
python3 -m causes.generalization --run
python3 -m causes.generalization --private
python3 -m causes.timescale --run
python3 -m causes.normalization --run
python3 -m causes.plot
make -f coupled/Makefile coupled-test
```

Each measurement takes the exclusive comparison lock. The primary study resumes from digest-checked seed receipts and the objective comparison resumes from digest-checked cell receipts. For an interrupted replay restart only its incomplete command once the lock is free. The two short bound calculations are atomic at receipt level. Never launch a second pool on a live comparison. The original run reused zero checkpoints. Waking seed 16 after byte 81 of the first support reproduced all 952 remaining predictions and the synchronized state. Both private audits checked the saved receipts. The suite also checks synthetic restart corruption and excludes changes to earlier forecasts after a suffix intervention.

On remeasurement compare all numerical arrays, price and trajectory digests, decisions, interval endpoints and bound rows. Timing, source hashes of regenerated receipts, and their dependent receipt identities can differ. Keep the original archives with their original receipts.

## Data and accounting boundary

Training uses eight disjoint 128-byte fragments from the start of each original home. Each seed uses one matched fragment per other home. Seeds eight apart repeat a historical panel. Local history uses the destination's eight fragments. Support occupies [10825,11025) and query [11025,11225). The [reserved continuation](../worlds/CONTINUATION.md) was excluded. No previous query enters a fit. Support choices are computed from support prices in a batch, without a separate timestamp for each decision. The three retrospective columns cannot enter those menus.

The primary screen measured 44,369,664 native steps including restart. The threshold denominator is raw pooled query loss plus 144 × (5,504 + 51,200 / 65,536) bits. Compare the exact unrounded ratio with 2%. This optimistic gate waives the additional selection, fitting, storage, support, search and validation costs. The operation counts and measured CPU time describe these costs separately. Historical replay here is a diagnostic comparison. A future native candidate must still beat the compute-matched replay controls, pass the sustained learning wall and replicate independently.
