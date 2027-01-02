# Reproducing Factor

Use the `mind` directory on branch `mind/living-core`. This exploratory replay used four CPUs and a 16 GiB limit on Linux x86-64, Python 3.12.14, GCC 14.2.0, NumPy 2.3.5, SciPy 1.17.0 and Matplotlib 3.10.8. Compilers, libraries and fonts affect executable and image hashes.

## Registration and verification history

1. [8dae76b](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/8dae76b) registered the [home screen](SCREEN.md) on top of db58d7f before implementation. Both opportunity measurements required 2% before a prospective registration could use a fresh pair.
2. [719d2a8](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/719d2a8) froze the [graph method](../judge/factor.py), [independent calculation](direct.py), controls, order, uncertainty, reports and tests before measurement. The initial synthetic Strip fixture wrongly removed an earlier parent. We corrected the test expectation before freezing. All 54 preflight tests passed. The two implementations also matched on a full synthetic query with 136 fitted policies.
3. [fc7454f](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/fc7454f) specified the [class bound and parent tests](DIAGNOSTIC.md) during the primary run before reading its outcome. [1362742](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/1362742) froze the diagnostic and independent calculation before measuring that bound.
4. The ideal free-group bound motivated a [post hoc extension](ADAPTIVE.md) to wire predictions registered in [362f654](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/362f654). [63ed426](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/63ed426) froze the independent integer product solvers before that measurement. Neither supplementary analysis can promote the candidate.

## Data and receipts

Use the [verified original data and generation-four checkpoints](../predictive/REPRODUCE.md) and [weather continuation](../worlds/CONTINUATION.md). Each original home contributed eight reset segments of 128 bytes at the beginning of its history. The foreign graph fits exclude the destination. Support and query used the spent pair [18025,18225) and [18225,18425). Only weather maps to [6400,6600) and [6600,6800) in the later period. Set, Edit, Align and Horizon previously scored these observations. No unused pair, development newcomer or sealed exam was used.

* The [summary](results/summary.json) pins sources, the native build, seed receipts, wake and work counts. The [public archive](results/paths.npz) contains aggregate statistics, counts and hashes. It excludes raw bits, issued probability sequences, learned graph checkpoints and private counts.
* Costs are indexed by seed, home, support or query, compact path and prefix (25, 100, 200 bytes). Combine Set columns 0–298 with compact columns 7–19 from Edit, Align, Horizon and Factor, in order. This gives 351 paths. The seven repeated native and neutral columns agree in prices and hashes.
* Training is indexed by home, segment, width minus two, child and candidate mask index. Legal parent masks are sorted by integer value. Unused entries are zero. The first eight fits use single historical panels, then 127 even nonempty subsets in ascending mask order, then Local. Policy digests bind padded graph sets. Rule digests bind the seven width trajectories before mixing. Final control order is Shuffle, Ordered, Forest. The [order analysis](results/ORDER.md) uses exact binary64 prefix prices. [Retention](results/RETENTION.md) uses 2⁻²⁰-bit charges over complete reset segments under the [original criteria](../partial/RETENTION.md).
* The [class receipt](results/diagnostic.json) contains integer lower prices in 2⁻¹²-bit units by home, width, then ideal unrestricted, ideal Ordered, ideal per group and wire before the final correction. Its paired tables index home, historical panel, treatment (Factor, Ordered, Strip), then width or edge direction. The [adaptive receipt](results/adaptive.json) contains whole-bit floors per home and width for ideal and rounded width codes plus digests of group maxima.

## Public replay

A clean checkout containing the previous studies suffices for these checks. The commands reconstruct choices, prices from archived summaries, order statistics, comparisons, bounds and graphics. Recomputing individual group optima and forecasts requires the private run.

```sh
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
make -s -f coupled/Makefile build/coupled
sha256sum factor/results/* > build/factor.sha
python3 -m unittest discover -s tests -p 'test_factor*.py'
python3 -m factor.verify
python3 -m factor.order
python3 -m factor.order_check
python3 -m factor.report
python3 -m factor.diagnostic
python3 -m factor.adaptive
python3 -m factor.figure
sha256sum -c build/factor.sha
```

### Independent decision calculation

This snippet uses exact fractions directly on the public files. The five results are whole-policy ceiling, paired opportunity, fixed-graph wire upper bound, adaptive wire upper bound and adaptive nearest-only sensitivity. The extra 18.1356893905 bits needed to meet 2% under the fourth comparison refer to an upper bound, not measured savings.

```python
from fractions import Fraction as F
import json
from pathlib import Path
import numpy as np

def receipt(name):
    return json.loads(Path("factor/results",name+".json").read_text())

chunks = []
for study in ("setread","edits","align","horizon","factor"):
    with np.load(f"{study}/results/paths.npz",allow_pickle=False) as f:
        query = f["costs"][:,:,1,:,2]
        if chunks:
            assert np.array_equal(query[:,:,:7],chunks[0][:,:,:7])
            query = query[:,:,7:]
        chunks.append(query)
        if study == "factor":
            floor = f["bounds"][:,0]
q = np.concatenate(chunks,axis=2)
assert q.shape == (16,9,351)
adaptive = receipt("adaptive")
fixed = receipt("diagnostic")["cells"]["bounds"]
fees = [[],[],[],[],[]]
costs = []
for j in range(9):
    fixed_price = F(min(v[3] for v in fixed[j]),4096)
    free_price = min(v[1] for v in adaptive["prices"][j])
    for i in range(16):
        p = list(map(F,q[i,j].tolist()))
        costs.append(p[0]+F(5504)+F(25,32))
        candidates = [F(float(floor[j])),p[345]]
        for amount,ratio in ((fixed_price,F(15,16)),(free_price,F(15,16)),(free_price,F(77,80))):
            candidates.append(amount*ratio-F(25,512)-F(1,10**6))
        for k,v in enumerate(candidates):
            fees[k].append(max(0,min(p[:345 if k==1 else 338])-v))
for omit in range(-1,9):
    take = lambda values:sum(v for i,v in enumerate(values) if i//16!=omit)
    paid = take(costs)
    savings = [take(f) for f in fees]
    pct = [float(100*v/paid) for v in savings]
    assert pct[2] == receipt("diagnostic")["analysis"]["ceiling"]["rates"][omit+1][3]
    assert pct[3:] == adaptive["analysis"]["rates"][omit+1][1:]
    if omit==-1:
        print("Charged denominator",float(paid),"percentages",pct)
        print("Remaining bits to threshold",float(paid/50-savings[3]))
        assert all(g*50<paid for g in savings)
print("Verified all omissions")
```

## Full replay and recovery

In a disposable checkout with verified inputs, original states, numerical settings and native build, move only its copy of `factor/results` aside. Use an empty `local/factor` there. Preserve the original worktree and all prior studies. Ensure the exclusive comparison lock is available.

```sh
set -e
python3 -m worlds.continuation --check --strict
python3 -m factor.screen
python3 -m factor.verify --private
python3 -m factor.order --run
python3 -m factor.order_check
python3 -m factor.report --run
python3 -m factor.figure
python3 -m factor.diagnostic --run
python3 -m factor.adaptive --run
make -f coupled/Makefile coupled-test
```

The controlled stop command for the active comparison driver is `python3 halt.py` in its worktree. After an interruption, check the lock before repeating an unfinished command. The drivers verify completed cells and refuse to overwrite completed studies. Use public verification and rendering commands without `--run` once a receipt exists. Check prices, tags, work counts and decisions across reruns. CPU and elapsed times and hashes incorporating those timings can differ.

## Cost accounting

Each of 144 visits pays the original column-zero query price plus 5,504 program bits and 51,200 steps at 1/65,536 bit per step. The total was 959,601.435919 bits. The threshold required 19,192.028718 bits saved. The opportunity calculation grants free fallback, fitting, storage and search. Equal-compute native development did not qualify.

| Stage | Receipt CPU seconds | Receipt elapsed seconds | Command CPU seconds | Command elapsed seconds |
|---|---:|---:|---:|---:|
| [Home screen](results/summary.json) | 176.106 | 60.608 | 177.346 | 61.840 |
| Independent private replay | — | — | 170.750 | 49.979 |
| [Acquisition orders](results/order.json) | 1.612 | 1.617 | 2.694 | 2.709 |
| Independent order check | — | — | 1.399 | 1.402 |
| [Reports and retention](results/tables.json) | 1.595 | 1.596 | 2.912 | 2.914 |
| Figure | — | — | 2.667 | 2.674 |
| [Fixed graph bounds and parent tests](results/diagnostic.json) | 3.629 | 3.659 | 5.172 | 5.228 |
| [Adaptive bounds](results/adaptive.json) | 2.710 | 2.742 | 5.204 | 5.264 |
| **Sum before rounding** | **185.652** | **70.221** | **368.144** | **132.010** |

Command totals include the work timed by the receipts plus startup and output. Earlier donor construction, data preparation, engineering, validation and export are separate. The 331 inherited non-native paths reuse 152,524,800 prices. Earlier primary receipts record 1,618.667 CPU seconds for Set, 550.359 for Edit, 296.461 for Align and 340.379 for Horizon. The [primary inventory](results/RESULTS.md#computation-and-restart) gives the logical counts. Equivalent graphs and factor tables can share computations.

* The screen used 6,698,016 historical factor observations, 10,269 historical graph searches, 1,476 online refits before another tick, 23,990,400 recipient width predictions and 9,031,680 retention width predictions. Enumerating assignments without sharing corresponds to 260,707,104 recipient and 98,239,680 retention slots.
* The native controls made 864 visits, compared 460,800 packets and used 44,369,664 neuron steps including 132,864 for the seed 16 wake at byte 81. All remaining 952 native predictions and synchronized state matched. A separate streaming graph wake reproduced all 952 remaining predictions including partially observed groups.
* The independent replay checked 126 private cells and 4,746,240 path predictions, including 4,717,440 width mixtures within one unit of exact posterior likelihoods and 28,800 five-way mixtures with exact rounding. For the first bound two implementations each solved 24,723 group problems and 189 whole-query optimizations. The second bound checked all 24,723 optimum products and 126 price floors with two implementations. No graph selected by hindsight entered an actual path.

## Validation record

The [evidence commit](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/8686945f71eb3f0f9cdf698d69ae144eb48617e3) was exported without private observations or checkpoints. The build, 72 focused tests, both decision and order checks, supplementary audits, reports and plot took 63.275 CPU seconds over 63.198 elapsed seconds. All 13 evidence files matched byte for byte. The five receipts bind 84 distinct files.

The three-worker regression passed all 1,871 tests in 362 modules present at launch in 912.540 CPU seconds over 312.571 elapsed seconds. One further diagnostic test passed in a six-test subset in 4.594 CPU seconds over 4.842 seconds. Eight new adaptive tests passed in 5.230 CPU seconds over 5.346 seconds. All nine were repeated in the focused export. Final discovery counted 1,880 tests in 364 modules. The six native checks passed in 0.131 CPU seconds over 0.139 seconds. Regression overlapped single-worker analysis and the export.

All 160 local receipts stayed private. A new process reopened the 18 supplementary cells and matched the saved prices, keys and digests in 2.209 CPU seconds over 2.211 seconds. The six driver identities passed isolated stop checks with disposable processes in 0.569 CPU seconds over 0.695 seconds. The independent decision snippet above ran in 0.474 CPU seconds over 0.476 seconds.
