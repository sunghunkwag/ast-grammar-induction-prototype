# Reproducing Lift

Run the commands in the `mind` directory on branch `mind/living-core`. The study used Linux x86-64 with four CPUs, 16 GiB, GCC 14.2.0, Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0 and Matplotlib 3.10.8. Compilers, libraries and fonts can affect build and figure hashes.

## Evidence history

1. [fbe6835](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/fbe68356c78500b1d47b2d42281f80ce8995851d) registered the [screen](SCREEN.md) before implementation, starting from e9bd4cb.
2. [00faa26](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/00faa2682273a4330b8832c509d2c76bee90504d) froze both forecasting implementations, controls, original gates, order analysis, reports and tests before measuring any home. A first synthetic test assumed that changing one donor would necessarily change the winner. The corrected fixture makes that donor decisive. All 42 preflight tests passed. Both implementations matched a synthetic query with all 136 fits and a restored forecast.
3. [1e4ce2f](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/1e4ce2fbe6e67fea92f223c380649f88ef0e0167) specified the [ideal frequency estimates](ESTIMATION.md) during the primary run before observing its decision. [d7b95c9](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/d7b95c9bf6f4c7bf729332bfa9285e0d76a434a3) froze the diagnostic code and tests before pricing those limits.
4. [fa4c106](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/fa4c106c35aa916c13c7a4c70404ae07267342cb) registered the [post hoc stability analysis](STABILITY.md) after seeing the order results. [cfeab6c](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/cfeab6c841490d04dd0bc8162bca5f2921dd1154) froze its implementation before checking deletions and extended ranks. [48a955e](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/48a955e90e8f0fb558a6f9da041d670134b292b2) published the primary and first supplementary results.
5. [9c723fc](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/9c723fc6893c0f091c9bcee6db43bc066314cba1) registered the [post hoc symmetry limits](SYMMETRY.md) after observing the apparent joint opportunity. [cf09ac9](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/cf09ac9d63d383c8b88acbdecc1e72a50bab0bc2) froze the two counting methods before the measurement and [db5f731](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/db5f731de9cbb49d19a1d139f270a2cd86f84d42) published it. None of the supplementary results can promote Lift.

## Inputs and public evidence

Use the [verified generation-four states and original observations](../predictive/REPRODUCE.md) and the separate [weather continuation](../worlds/CONTINUATION.md). Historical fitting used eight separate 128-byte segments from the first 1,024 original bytes per home. Support [18025,18225) and query [18225,18425) were the spent Parse pair. Only weather used the later snapshot at [6400,6600) and [6600,6800). The [primary summary](results/summary.json) binds program and source digests, costs, work, weather provenance, seeds and restarts. Both unspent home pairs and the sealed observations remain reserved.

* The [compact archive](results/paths.npz) indexes cumulative costs by seed, home, support or query, path and 25, 100 or 200 byte prefix. Combine Set columns 0–298 with columns 7–19 from Edit, Align, Horizon, Factor, Parse and Lift in that order. This reconstructs all 377 alternatives. Repeated control costs and forecast digests agree. No raw streams, individual forecasts or checkpoints are published.
* Training is indexed by home, segment, width minus two and program number. Prices are sums rounded per tick to 2⁻²⁰ bits. The policy array hashes the three integer program indices. Rule digests hash the three selected wire sequences in tick-major order before mixing. Tags hash mixed codes. Use little-endian signed 64-bit program indices and unsigned 16-bit codes. The 136 policies use the eight single panels, then the 127 nonempty even subsets in increasing mask order, then Local. Final controls are Cross, Single and No update.
* The [diagnostic receipt](results/diagnostic.json) stores marginal entropies by original segment or query, width and program. Forecast floors index home, whole or aligned 48 or 16 bits, and ideal or wire price. Frequency floors index home, width, then Value, Change, Choice, Soft bound, Soft fit and Joint. The [stability receipt](results/stability.json) records the panel and deletion tests by home and width. Its groups compare wire codes, the winner and the ordered top 2, 3, 4, 8 and 36. The [symmetry receipt](results/symmetry.json) indexes home, width and five orbit classes in [report order](results/SYMMETRY.md).

## Public replay

The following commands need a clean checkout with the prior published studies. They verify receipt digests, historical fits, charges, counterfactuals, acquisition sensitivity and retention. They regenerate tables and the plot. Recomputing individual forecasts, frequency certificates and orbit sizes requires private observations.

```sh
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
make -s -f coupled/Makefile build/coupled
sha256sum lift/results/* > build/lift.sha
python3 -m unittest discover -s tests -p 'test_lift*.py'
python3 -m lift.verify
python3 -m lift.order
python3 -m lift.order_check
python3 -m lift.report
python3 -m lift.diagnostic
python3 -m lift.stability
python3 -m lift.symmetry
python3 -m lift.figure
sha256sum -c build/lift.sha
```

### Independent calculation

Use only NumPy and standard Python to reconstruct the charged comparisons directly from the published archives. Output order is paired opportunity, four fitted-trajectory envelopes, six mixture limits, six frequency limits and five symmetry limits.

```python
from fractions import Fraction as F
import json
from pathlib import Path
import numpy as np

def read(name):
    return json.loads(Path("lift/results",name+".json").read_text())

columns = []
for name in ("setread","edits","align","horizon","factor","parse","lift"):
    with np.load(f"{name}/results/paths.npz",allow_pickle=False) as z:
        q = z["costs"][:,:,1,:,2]
        if columns:
            assert np.array_equal(q[:,:,:7],columns[0][:,:,:7])
            q = q[:,:,7:]
        columns.append(q)
        if name=="lift":
            bounds = z["bounds"]
book = np.concatenate(columns,axis=2)
assert book.shape==(16,9,377)
diag,sym = read("diagnostic"),read("symmetry")
data = diag["cells"]
margin = F(1,10**6)
gains,charges = [],[]
for w in range(9):
    charge = F(0)
    saved = [F(0)]*22
    floors = sum(data["bound"][w],[])
    for cells in (data,sym["cells"]):
        floors.extend(map(min,zip(*cells["floors"][w])))
    for v in book[:,w]:
        p = list(map(F,v.tolist()))
        charge += p[0]+F(5504)+F(25,32)
        saved[0] += max(0,min(p[:371])-p[371])
        for j,price in enumerate([*map(F,bounds[w].tolist()),*[F(f)-margin for f in floors]],1):
            saved[j] += max(0,min(p[:364])-price)
    gains.append(saved)
    charges.append(charge)
for omit in range(-1,9):
    include = [j for j in range(9) if j!=omit]
    paid = sum(charges[j] for j in include)
    totals = [sum(col[j] for j in include) for col in zip(*gains)]
    pct = [float(100*x/paid) for x in totals]
    assert pct[1:5]==read("summary")["history"]["capacity"]["bounds"][omit+1]
    assert pct[5:17]==diag["analysis"]["savings"][omit+1]
    assert pct[17:]==sym["analysis"]["rates"][omit+1]
    if omit==-1:
        assert totals[:2]==[0,0] and all(x*50<paid for x in totals[:2])
        print("Charge",float(paid),"bits. Savings in percent",pct)
print("Verified all omissions")
```

## Private replay and recovery

Use a disposable checkout with the same verified data, native build, numerical settings and original generation-four states. Move aside only its copy of `lift/results` and start with an empty `local/lift`. Preserve the existing worktree. Ensure the exclusive comparison lock is available.

```sh
set -e
python3 -m worlds.continuation --check --strict
python3 -m lift.screen
python3 -m lift.verify --private
python3 -m lift.order --run
python3 -m lift.order_check
python3 -m lift.report --run
python3 -m lift.figure
python3 -m lift.diagnostic --run
python3 -m lift.stability --run
python3 -m lift.symmetry --run
make -f coupled/Makefile coupled-test
```

For a controlled stop of the intended comparison in its own checkout use `python3 halt.py`. To resume an unfinished phase, confirm the lock is free and repeat the same command. Completed cells are checked against source, data and array digests. Drivers refuse to replace completed receipts. Use the public commands for checks or to regenerate missing tables. Pricing, decisions, work and forecast hashes should match. Timings and digests incorporating timings can differ.

## Costs

Each of 144 visits pays its column-zero query loss plus 5,504 program bits and 51,200 steps at 1/65,536 bit per step. The total was 959,601.435919 bits. Qualification required 19,192.028718 bits saved. The screening calculation grants free storage, fitting, extra inference, fallback and search. No equal-compute native trial qualified.

| Phase | Receipt CPU s | Receipt elapsed s | Command CPU s | Command elapsed s |
|---|---:|---:|---:|---:|
| [Screen](results/summary.json) | 324.996 | 115.175 | 326.611 | 116.775 |
| Independent private verification | — | — | 110.152 | 36.322 |
| [Orders](results/order.json) | 2.308 | 2.320 | 3.739 | 3.768 |
| Independent order check | — | — | 1.611 | 1.615 |
| [Tables and retention](results/tables.json) | 2.323 | 2.333 | 3.574 | 3.584 |
| Figure | — | — | 3.897 | 3.949 |
| [Representation and frequency limits](results/diagnostic.json) | 24.958 | 25.344 | 27.042 | 27.411 |
| [Stability](results/stability.json) | 1.630 | 1.650 | 3.216 | 3.242 |
| [Symmetry](results/symmetry.json) | 3.895 | 3.952 | 5.762 | 5.827 |
| **Sum before display rounding** | **360.110** | **150.775** | **485.604** | **202.493** |

Command totals include receipt work plus startup and output. Timings sum the individual phases. Validation overlapped some analysis. Coding, data preparation, donor construction, previous screens, tests and export are separate. The earlier Set, Edit, Align, Horizon, Factor and Parse primary receipts used 1,618.667, 550.359, 296.461, 340.379, 176.106 and 218.635 CPU seconds respectively.

* The [main inventory](results/RESULTS.md#computation-and-restart) reuses 308,448 prefix prices representing 164,505,600 earlier non-native path ticks. The native controls were rechecked on 460,800 packets. The sandbox ran 44,369,664 neuron steps including 132,864 for the seed 16 wake at support byte 81. All remaining 952 predictions and synchronized state agreed. The independent restoration also matched the three private width histories and all 952 remaining mixed forecasts.
* Historical price generation scored 7,962,624 program ticks. The screen fitted 1,224 policies from 132,192 program comparisons and formed 405 interventions or restricted refits. The two pairings used 6,220,800 recipient program ticks. Private replay selected 7,812 width rules including the opening decisions. Retention used 3,981,312 program ticks for 1,260 comparisons. The independent pass checked 126 private non-seed cells, 4,746,240 logical predictions including retention and another 1,944,000 fitted-policy predictions for independent envelopes.
* The judge checked 3,888 coordinate fits with 124,416 expectation maximization updates. Exact products were evaluated by two methods over all 108 fixed paths per home. Stability covered 6,885 training decisions and all 2,520 schedules. Two orbit counters each checked 4,860 integer sizes. Full work details are in the respective reports.

## Validation record

* The three-worker regression passed all 1,981 tests in the 382 modules present at launch in 1,079.598 CPU seconds over 376.789 elapsed seconds. Four later stability tests passed in 3.703 CPU seconds over 3.779 seconds. Four later symmetry tests passed in 2.863 CPU seconds over 2.878 seconds. Final discovery counted 1,989 tests in 384 modules. All six native checks passed in 0.209 CPU seconds over 0.212 seconds.
* The initial public export of 13 files took 59.695 CPU seconds over 60.124 seconds. The final clean export at db5f731 used 54.369 CPU seconds over 53.880 seconds. It built the sandbox, passed all 59 focused tests and reproduced all 15 evidence files byte for byte without private observations or checkpoints. The six receipts bind 102 distinct inputs.
* All 160 private receipts, about 4.5 MiB, stayed local. A fresh process reopened all 18 supplemental checkpoint cells, checked keys and digests and reconstructed the results in 4.349 CPU seconds over 4.366 seconds. All seven stop identities passed isolated checks in 1.045 CPU seconds over 1.214 seconds. The independent calculation above verified all omissions in 1.434 CPU seconds over 1.434 seconds.
