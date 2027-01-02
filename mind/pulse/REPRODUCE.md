# Reproducing Pulse

Run the commands in the `mind` directory on branch `mind/living-core`. The study used Linux x86-64 with four CPUs, 16 GiB, GCC 14.2.0, Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0 and Matplotlib 3.10.8. Compilers, libraries and fonts can affect build and figure hashes.

## Evidence history

1. [94d9aed](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/94d9aed36d3667de4fc6730c11581fc89242e55e) registered the [screen](SCREEN.md) before implementation from 774bf59. [527b305](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/527b305edcb39ac20b9d7c8991ebb3aa6d99d377) froze the primary and independent calculations, diagnostics, controls, order and retention checks, tests and reporting before home measurement. [924bd93](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/924bd93f805fe5826cd34cb78e25c80b5d18429a) published the failure.
2. [6c3ce78](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/6c3ce78b7276542d914df2e423e9e5da9fc5cbc1) specified the post hoc [matching and switching checks](PAIRING.md). [87d1fc2](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/87d1fc2399228cbbb094e64936497052267140d8) froze both checks before calculation and [197ac33](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/197ac33a1eca29d95ce22e02d8cef68d29fd7952) published the results.
3. [0841d53](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/0841d531f23f3fec02ab83b87e0197c1a65ee6c6) specified the [nested menu diagnostic](ATTRIBUTION.md). [a753800](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/a753800f078b91e260be22ef324e550728aa706c) froze the calculation before measurement and [7b48163](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/7b48163c53c716725a05c740e623a7bb69f40934) published its results. No follow-up can change the primary decision.

## Inputs and public evidence

Use the [verified generation-four states and original observations](../predictive/REPRODUCE.md) and the separate [weather continuation](../worlds/CONTINUATION.md). Historical fitting used eight separate 128-byte segments from the first 1,024 original bytes per home. Support [18025,18225) and query [18225,18425) were the spent pair reused by Lift. Only weather used the later snapshot at [6400,6600) and [6600,6800). The [primary summary](results/summary.json) binds program and source digests, costs, work, weather provenance, seeds and restarts. Both unspent home pairs and the sealed observations remain reserved.

* The [compact archive](results/paths.npz) indexes cumulative costs by seed, home, support or query, path and 25, 100 or 200 byte prefix. Combine Set columns 0–298 with columns 7–19 from Edit, Align, Horizon, Factor, Parse, Lift and Pulse in that order. This reconstructs all 390 alternatives. Repeated control costs and forecast digests agree. No raw streams, individual forecasts or checkpoints are published.
* Training counts index home, segment, width minus two, proxy state, row and outcome. The first four rows count displacement values, then come temporal and reordered transitions. The [protocol](SCREEN.md) specifies padding and quantization. Policy digests hash the fitted tables as little-endian signed 64-bit integers. Rule tags hash the tick-major width codes before mixing. Forecast tags hash the final path. Both use little-endian unsigned 16-bit codes. The 136 policies are the eight panels, 127 nonempty even subsets in mask order, then Local. Final controls are Shuffled, Independent and Reset.
* The [diagnostic](results/diagnostic.json) indexes prices by home, event type, panel and path. State limits index home, width, shared ideal, shared wire, separate ideal and separate wire. The [paired analysis](results/pairing.json) indexes effects by home, matching method, panel and first or return. Its switch prices index home, panel and menu with span in [report order](results/PAIRING.md). The [attribution](results/attribution.json) indexes home, panel, nested menu and answer access or normalized probability. The last dimension of each supplementary switch price stores the whole and fractional limbs in 2⁻⁴⁹ bit units.

## Public replay

The following commands need a clean checkout with the prior published studies. They verify receipt digests, historical fits, charges, counterfactuals, acquisition sensitivity and retention. They regenerate tables and the plot. Recomputing individual forecasts, state bounds and matched events requires private observations.

```sh
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
make -s -f coupled/Makefile build/coupled
sha256sum pulse/results/* > build/pulse.sha
python3 -m unittest discover -s tests -p 'test_pulse*.py'
python3 -m pulse.verify
python3 -m pulse.order
python3 -m pulse.order_check
python3 -m pulse.report
python3 -m pulse.diagnostic
python3 -m pulse.pairing
python3 -m pulse.attribution
python3 -m pulse.figure
sha256sum -c build/pulse.sha
```

### Independent calculation of the charge

Run in the same directory with Python and NumPy. This reads the stored prices and integer limits directly, without any project imports. It checks both gates and the supplementary limits under every omission.

```python
from fractions import Fraction as F
import json
from pathlib import Path
import numpy as np

def read(name):
    return json.loads(Path("pulse/results",name+".json").read_text())

columns = []
for name in ("setread","edits","align","horizon","factor","parse","lift","pulse"):
    with np.load(f"{name}/results/paths.npz",allow_pickle=False) as z:
        q = z["costs"][:,:,1,:,2]
        if columns:
            assert np.array_equal(q[:,:,:7],columns[0][:,:,:7])
            q = q[:,:,7:]
        columns.append(q)
        if name=="pulse":
            bounds = z["bounds"]
book = np.concatenate(columns,axis=2)
assert book.shape==(16,9,390)
diag,paired,nested = map(read,("diagnostic","pairing","attribution"))
margin = F(1,10**6)
gains,charges = [],[]
for w in range(9):
    charge = F(0)
    saved = [F(0)]*23
    floors = list(map(min,zip(*diag["cells"]["bound"][w])))
    for seed,v in enumerate(book[:,w]):
        p = list(map(F,v.tolist()))
        charge += p[0]+F(5504)+F(25,32)
        saved[0] += max(0,min(p[:384])-p[384])
        selector = paired["cells"]["floors"][w][seed%8]
        menus = nested["cells"]["cost"][w][seed%8]
        other = [whole+F(part,2**49) for whole,part in selector+sum(menus,[])]
        prices = list(map(F,bounds[w].tolist()))+[F(f)-margin for f in floors+other]
        for j,price in enumerate(prices,1):
            saved[j] += max(0,min(p[:377])-price)
    gains.append(saved)
    charges.append(charge)
for omit in range(-1,9):
    include = [j for j in range(9) if j!=omit]
    paid = sum(charges[j] for j in include)
    totals = [sum(col[j] for j in include) for col in zip(*gains)]
    pct = [float(100*x/paid) for x in totals]
    assert pct[1:5]==read("summary")["history"]["capacity"]["bounds"][omit+1]
    assert pct[5:9]==diag["analysis"]["savings"][omit+1]
    assert pct[9:15]==paired["analysis"]["savings"][omit+1]
    assert pct[15:]==nested["analysis"]["rates"][omit+1]
    if omit==-1:
        assert pct[0]==read("summary")["pooled"]["opportunity_pct"]
        print("Charge",float(paid),"bits. Savings in percent",pct)
print("Verified all omissions")
```

## Private replay and recovery

Use a disposable checkout with the same verified data, native build, numerical settings and original generation-four states. Move aside only its copy of `pulse/results` and start with an empty `local/pulse`. Preserve the existing worktree. Ensure the exclusive comparison lock is available.

```sh
set -e
python3 -m worlds.continuation --check --strict
python3 -m pulse.screen
python3 -m pulse.verify --private
python3 -m pulse.order --run
python3 -m pulse.order_check
python3 -m pulse.report --run
python3 -m pulse.figure
python3 -m pulse.diagnostic --run
python3 -m pulse.pairing --run
python3 -m pulse.attribution --run
make -f coupled/Makefile coupled-test
```

For a controlled stop of the intended comparison in its own checkout use `python3 halt.py`. To resume an unfinished phase, confirm the lock is free and repeat the same command. Completed cells are checked against source, data and array digests. Drivers refuse to replace completed receipts. Use the public commands for checks or to regenerate missing tables. Pricing, decisions, work and forecast hashes should match. Timings and digests incorporating timings can differ.

## Costs

Each of 144 visits pays its column-zero query loss plus 5,504 program bits and 51,200 steps at 1/65,536 bit per step. The total was 959,601.435919 bits. Qualification required 19,192.028718 bits saved. The screening calculation grants free storage, fitting, extra inference, fallback and search. No equal-compute native trial qualified.

| Phase | Receipt CPU s | Receipt elapsed s | Command CPU s | Command elapsed s |
|---|---:|---:|---:|---:|
| [Screen](results/summary.json) | 245.298 | 79.750 | 246.677 | 81.119 |
| Independent private verification | — | — | 148.560 | 44.185 |
| [Orders](results/order.json) | 1.394 | 1.403 | 2.399 | 2.410 |
| Independent order check | — | — | 1.294 | 1.301 |
| [Tables and retention](results/tables.json) | 1.865 | 1.880 | 3.311 | 3.326 |
| Figure | — | — | 2.892 | 2.914 |
| [State limits and events](results/diagnostic.json) | 2.976 | 3.057 | 4.131 | 4.220 |
| [Matching and switching](results/pairing.json) | 4.649 | 4.683 | 7.257 | 7.324 |
| [Attribution](results/attribution.json) | 4.762 | 4.785 | 6.291 | 6.322 |
| **Sum before display rounding** | **260.943** | **95.559** | **422.812** | **153.121** |

The command figures include the corresponding receipt times, startup and output. The elapsed column sums phases. Validation overlapped some analyses. Coding, original data preparation and donor construction, prior screens, tests and export are separate. Prior Set, Edit, Align, Horizon, Factor, Parse and Lift primary receipts used 1,618.667, 550.359, 296.461, 340.379, 176.106, 218.635 and 324.996 CPU seconds respectively.

* The [full inventory](results/RESULTS.md#computation-and-restart) includes 319,680 previously stored prefix prices for 170,496,000 non-native ticks. The judge rechecked 460,800 packets. The sandbox used 44,369,664 neuron steps including 132,864 for the restart at support byte 81. The remaining 952 native forecasts and synchronized state agreed. Independent restoration of filtered weights, values, partial blocks and width evidence also reproduced the 952 remaining Pulse predictions.
* Training used 19,944 completed blocks across widths and 39,456 transitions in the two orders. The judge built 1,224 historical fits and 405 interventions. Private controls used 31,248 width refits. The main screen priced 3,456,000 predictions and 1,290,240 retention predictions before seed duplication. Independent replay checked 126 non-seed cells, 4,746,240 predictions and 1,944,000 additional shadow prices for the policy bounds. The supplementary reports include work counts for the two state calculations, event attribution, matching and normalization.

## Validation record

* Before home measurement 43 primary tests and four diagnostic tests passed. The two implementations agreed on a synthetic query for all 136 fits and on restart. The three-worker regression passed 2,036 tests in 392 modules using 881.185 CPU seconds over 301.959 elapsed seconds. Four later matching tests passed in 2.132 CPU seconds over 2.152 seconds and three attribution tests passed in 1.692 CPU seconds over 1.695 seconds. Final discovery counted 2,043 tests in 394 modules. All six native checks passed in 0.107 CPU seconds over 0.110 seconds.
* A clean Git export at 7b48163 built the sandbox, passed all 54 focused tests and reproduced all 15 evidence files byte for byte without private data or checkpoints. This used 48.387 CPU seconds over 48.222 elapsed seconds. Six receipts bind 105 distinct inputs.
* All 169 private receipts stayed local, about 6.7 MiB. A fresh process reopened 27 supplementary checkpoints, verified keys and digests and reconstructed all three analyses in 3.897 CPU seconds over 3.904 seconds. All seven halt identities passed isolated checks in 0.557 CPU seconds over 0.649 seconds. The independent calculation above verified all omissions in 1.114 CPU seconds over 1.127 seconds.
