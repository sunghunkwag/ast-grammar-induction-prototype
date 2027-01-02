# Reproducing Parse

Use the `mind` directory on branch `mind/living-core`. The run used Linux x86-64, four CPUs, a 16 GiB limit, Python 3.12.14, GCC 14.2.0, NumPy 2.3.5, SciPy 1.17.0 and Matplotlib 3.10.8. Native build and image digests can depend on the compiler, libraries and fonts.

## Version history

1. [2b65e3a](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/2b65e3a3a7a075e4259887367f910cb2a7c490e3) registered the [screen](SCREEN.md) on c615420 before implementation.
2. [e1fa85e](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/e1fa85ee318092d38bc06dfa7baa35eb9ff7ba40) froze the two inference implementations, prices, controls, acquisition, retention and [depth tests](DIAGNOSTIC.md) before measurement. All 41 preflight tests passed. The two calculations matched on a full synthetic query, including 136 fits and the envelope prices.
3. [fec47c3](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/fec47c3359bfa63100433bbb84805f26cdc39975) froze the depth implementation and tests after the primary run and before the supplementary measurement.
4. [01d8876](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/01d88766654e795fde73e7d81084b3e952383b5d) registered the [post hoc routing test](ROUTING.md) after seeing the depth results. [3cc195b](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/3cc195b865b4ac56fb2f78b80c252ca894c4a59c) froze both solvers before that test.
5. [c266efb](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/c266efbea5d49f4e38e43ed61df7d18c365f0b97) contains all 13 compact result files. The primary decision was to omit this family. Neither supplemental analysis can change the decision.

## Inputs and archive layout

Use the [verified original data and generation-four checkpoints](../predictive/REPRODUCE.md) and [weather continuation](../worlds/CONTINUATION.md). The nine historical sources provided eight separate 128-byte segments each starting at byte zero. The study reused the [Factor pair](../factor/SCREEN.md) with support [18025,18225) and query [18225,18425). Only weather maps to [6400,6600) and [6600,6800) in the later period. The [summary](results/summary.json) records provenance, program hashes, seed checks, wake and work. No new home pair, newcomer or exam observation was used.

* The [archive](results/paths.npz) contains cumulative costs by seed, home, support or query, compact path, then 25, 100 and 200 byte prefix. Combine Set columns 0–298 with columns 7–19 from Edit, Align, Horizon, Factor and Parse in order to get 364 columns. The seven repeated native and neutral columns agree in cost and forecast digest. Only the new paths use the compact accuracy and change fields.
* Historical counts are indexed by home, segment, span length minus one, parent type and action. Each completed root contributes expected production uses individually rounded to units of 2⁻¹⁶. Unused entries are zero. The 136 fitted policies use eight single panels, 127 even nonempty subsets in increasing mask order, then Local. Policy digests bind padded grammar tables. The rules field hashes each series of 50 likelihood numerators over 2²⁴⁹ as 32-byte little-endian unsigned integers. Tags hash wire codes as little-endian unsigned 16-bit integers. Final controls are Shuffle, Flat and Leaf. Historical [retention](results/RETENTION.md) uses 2⁻²⁰-bit charges over entire reset segments.
* The [depth receipt](results/diagnostic.json) stores integer floors per home, choice class and ideal or rounded wire treatment. The other arrays index home and eight paired fits followed by the final fit. Prior mass uses units of 2⁻⁵⁷ and posterior means use probabilities. Loss columns cover one, two, three, four, at most two, at least three and all leaves. The [routing receipt](results/routing.json) stores summed integer prices in 2⁻⁴⁹ bits. Local columns follow the first ten [reported rows](results/ROUTING.md). Joint prices are indexed by home mask, hard or soft, then high and low 32-bit limbs. No answers, optimal assignments, raw donor streams or forecast sequences are published.

## Public replay

A clean export of the branch suffices. This verifies the published receipts, refits from historical statistics, checks the earlier prices, reconstructs all decisions and reports and regenerates the figure. Recomputing per-bit predictions, root likelihoods, optima and private states requires the original observations.

```sh
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
make -s -f coupled/Makefile build/coupled
sha256sum parse/results/* > build/parse.sha
python3 -m unittest discover -s tests -p 'test_parse*.py'
python3 -m parse.verify
python3 -m parse.order
python3 -m parse.order_check
python3 -m parse.report
python3 -m parse.diagnostic
python3 -m parse.routing
python3 -m parse.figure
sha256sum -c build/parse.sha
```

### Independent decision calculation

This uses only Python, NumPy and the archives. The first two values are the complete-policy ceiling and paired opportunity. Next come the four wire ceilings and twelve routing limits. The script reoptimizes shared fallback for every seed and every omission.

```python
from fractions import Fraction as F
import json
from pathlib import Path
import numpy as np

def read(name):
    return json.loads(Path("parse/results",name+".json").read_text())

columns = []
for name in ("setread","edits","align","horizon","factor","parse"):
    with np.load(f"{name}/results/paths.npz",allow_pickle=False) as z:
        q = z["costs"][:,:,1,:,2]
        if columns:
            assert np.array_equal(q[:,:,:7],columns[0][:,:,:7])
            q = q[:,:,7:]
        columns.append(q)
        if name=="parse":
            whole = z["bounds"][:,0]
book = np.concatenate(columns,axis=2)
assert book.shape==(16,9,364)
diag,route = read("diagnostic"),read("routing")
scale = 2**49
margin = F(1,10**6)
cells = route["cells"]
pairs = [[F((a<<32)+b,scale) for a,b in line] for line in cells["shared"]]
served = [[j for j in range(9) if mask>>j&1] for mask in range(512)]
gains,charges,pools = [],[],[]
for seed in book:
    prior = [F(float(min(v[:351]))) for v in seed]
    charges.append([F(float(v[0]))+5504+F(25,32) for v in seed])
    rows = []
    for w,v in enumerate(seed):
        options = [F(float(whole[w])),F(float(v[358]))]
        options += [F(x[1])-margin for x in diag["cells"]["floor"][w]]
        options += [F(x,scale)-margin for x in cells["prices"][w]]
        rows.append([max(0,(F(float(min(v[:358]))) if k==1 else prior[w])-x)
                     for k,x in enumerate(options)])
    gains.append(rows)
    pools.append([[sum(prior[w]+margin for w in subset)-p for p in prices]
                  for subset,prices in zip(served,pairs,strict=True)])
for omit in range(-1,9):
    include = [w for w in range(9) if w!=omit]
    masks = [m for m,x in enumerate(served) if omit not in x]
    total = lambda a:sum(row[w] for row in a for w in include)
    paid = total(charges)
    saved = [sum(s[w][k] for s in gains for w in include) for k in range(16)]
    saved += [sum(max(s[m][k] for m in masks) for s in pools) for k in (0,1)]
    pct = [float(100*x/paid) for x in saved]
    assert pct[2:6]==[x[1] for x in diag["analysis"]["ceiling"][omit+1]]
    assert pct[6:]==route["analysis"]["rates"][omit+1]
    if omit==-1:
        assert saved[:2]==[0,0] and all(x*50<paid for x in saved[:2])
        print("Charged",float(paid),"bits. Upper limits in percent",pct)
print("All omissions reproduced")
```

## Private replay and recovery

Use a disposable checkout with verified inputs, generation-four states, the same single-thread environment and native build. Move only its copy of `parse/results` aside and start with an empty `local/parse`. Preserve all prior evidence. Check the exclusive comparison lock before starting.

```sh
set -e
python3 -m worlds.continuation --check --strict
python3 -m parse.screen
python3 -m parse.verify --private
python3 -m parse.order --run
python3 -m parse.order_check
python3 -m parse.report --run
python3 -m parse.figure
python3 -m parse.diagnostic --run
python3 -m parse.routing --run
make -f coupled/Makefile coupled-test
```

Use `python3 halt.py` only to request a controlled stop of the intended active driver in that checkout. With the lock available, repeat an interrupted command. A completed study refuses overwrites. Use the public commands to check a completed receipt and restore missing reports. Digest-bound temporary results are atomically replaced on successful writes. Compare charges, predictions by digest, decisions and work counts between runs. Timings and any hashes that bind timings can change.

## Cost accounting

Each visit paid column-zero query loss plus 5,504 program bits and 51,200 steps at 1/65,536 bit per step. The 144 visits paid 959,601.435919 bits. Reaching 2% required 19,192.028718 bits saved. Fitting, search, storage, inference and fallback were free in the opportunity test. The physical effort below is real. No equal-compute native comparison qualified.

| Phase | Receipt CPU s | Receipt elapsed s | Command CPU s | Command elapsed s |
|---|---:|---:|---:|---:|
| [Primary](results/summary.json) | 218.635 | 72.660 | 220.246 | 74.260 |
| Independent private replay | — | — | 77.241 | 24.111 |
| [Order study](results/order.json) | 1.362 | 1.384 | 2.238 | 2.262 |
| Independent order check | — | — | 1.274 | 1.274 |
| [Reports and retention](results/tables.json) | 1.161 | 1.162 | 2.579 | 2.590 |
| Figure | — | — | 2.455 | 2.460 |
| [Depth and assignment bounds](results/diagnostic.json) | 10.009 | 10.250 | 11.046 | 11.287 |
| [Routing study](results/routing.json) | 6.380 | 6.416 | 7.531 | 7.563 |
| **Sum** | **237.548** | **91.872** | **324.610** | **125.807** |

The command columns include the corresponding receipt work, startup and output. Times are sums over individual phases. Regression and some analysis overlapped. Environment setup, original state generation, earlier screens, coding, testing and export are separate. Set, Edit, Align, Horizon and Factor primary receipts record respectively 1,618.667, 550.359, 296.461, 340.379 and 176.106 CPU seconds. The [primary inventory](results/RESULTS.md#computation-and-restart) covers its four forecast envelopes. The two supplementary studies are timed separately above.

* The 344 inherited non-native paths represent 158,515,200 path ticks through 297,216 reused cumulative prices. The C and neutral paths were rechecked. The sandbox used 44,369,664 neuron steps including 132,864 for the seed 16 restart after byte 81. All 952 remaining predictions and the synchronized state matched.
* The judge fitted 1,224 historical grammars and 405 controls, used 900 replay fits and evaluated 143,820 forecast roots plus 3,204 training or replay posteriors. The logical inventory counts 23,523,840 inside production slots before memoization or removal of zero weights. A packed grammar would need 80 active bytes. Each actual padded 64-bit array occupies 1,024 bytes before interpreter overhead.
* The independent verifier checked 126 non-seed cells and 4,746,240 logical predictions, plus 1,944,000 additional envelope predictions and two 1,600-tick restart trajectories. The independent grammar wake restored partial-root evidence and reproduced the last 952 codes. The [depth check](results/DIAGNOSTIC.md) evaluated 115,200 assignments, 60,750 forecast roots and 4,050 depth decompositions. The [routing check](results/ROUTING.md) used two implementations each processing 88,128 historical and query ticks, 90 local prices and 1,024 joint prices.

## Validation record

The clean export omitted all private checkpoints and raw observations. Its native build, 50 focused tests, independent audits, reports and chart took 38.123 CPU seconds over 37.934 elapsed seconds. All 13 result files matched byte for byte. The five JSON receipts pin 87 distinct inputs.

The three-worker regression passed all 1,925 tests in 372 modules present at launch in 799.571 CPU seconds over 276.085 elapsed seconds. The five later routing tests passed separately in 5.613 CPU seconds over 5.652 elapsed seconds and again in the clean export. Final discovery counted 1,930 tests in 373 modules. The six native checks passed in 0.195 CPU seconds over 0.205 seconds.

All 161 local receipts, about 6.9 MiB, stayed private. A fresh process reopened the 19 supplementary receipts and matched their keys, digests, integer depth signs and results in 4.245 CPU seconds over 4.258 elapsed seconds. Disposable processes in isolated directories passed all six stop checks in 0.430 CPU seconds over 0.568 seconds. The independent calculation above took 0.730 CPU seconds over 0.733 seconds.
