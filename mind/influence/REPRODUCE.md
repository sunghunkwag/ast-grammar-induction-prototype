# Reproducing signed error transfer

Use the `mind` directory on `mind/living-core`. The run used Linux x86-64, four CPUs, 16 GiB, Python 3.12.14, GCC 14.2.0, NumPy 2.3.5, SciPy 1.17.0 and Matplotlib 3.10.8. Different toolchains, linear algebra libraries and fonts can affect hashes.

## Frozen versions and cost

The [primary decision](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/12a8278) preceded the [fit, scoring, replay and dual solver](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/924f3ef). The [analysis drivers](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/0d8f39b) were frozen during scoring. The [historical comparison](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/8a853fb) was registered before opening the scores and [implemented](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/c34660f) afterward. It does not change eligibility.

| Measurement | Receipt | CPU seconds | Elapsed seconds |
| --- | --- | ---: | ---: |
| Preparation, historical fits, paired screen and wake | [summary](results/summary.json) | 622.55 | 198.86 |
| Acquisition orders | [order](results/order.json) | 4.99 | 5.01 |
| Query replay, solver and certificate | [diagnostic](results/diagnostic.json) | 35.52 | 20.46 |
| Single-source forward comparisons | [alignment](results/alignment.json) | 4.91 | 4.95 |
| **Total from unrounded measurements** | | **667.97** | **229.27** |

These are production costs, including fitting, search, scoring and evaluation inside the four jobs. Earlier [coupled training](../coupled/REPRODUCE.md), separate audits, builds, regression tests, rendering, engineering and publication are outside the receipts. No incomplete job contributed work. The original denominator charges 159,184.699490 raw pooled bits plus 144 × (5,504 + 51,200 / 65,536), or 951,873.199490 bits. The threshold therefore required 132.20461 bits saved per visit on average. It waives search, support, extra inference, fitting and storage. Equal training volume in the local and foreign comparison does not amount to a compute-matched native evaluation.

The [production inventory](results/RESULTS.md#computation-memory-and-restart) counts 864 native visits, 460,800 paired packets, 1,224 solves, 5,673,600 matrix dot products and 44,369,664 native neuron steps including the 132,864-step wake. Order enumeration reuses all subset fits. Diagnostic replay checked 1,224 query paths and their 952-bit continuations, then ran nine 256-step optimizations. The follow-up added 63 solves and 5,160,960 price lookups. Source and receipt hashes bind the published versions.

## Public checks

Use a clean export of the [evidence commit](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/d2b2205) or a later revision with the same files. Neither private streams nor learned checkpoints are needed.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
make -s -f coupled/Makefile build/coupled
python3 -m unittest discover -s tests -p 'test_influence*.py'
sha256sum influence/results/* > build/influence.sha
python3 -m influence.verify
python3 -m influence.report
python3 -m influence.order
python3 -m influence.order_check
python3 -m influence.diagnostic
python3 -m influence.alignment
python3 -m influence.plot
sha256sum -c build/influence.sha
```

The working checkout passed 855 Python tests and the native checks. A clean export passed 48 study tests and reproduced all 12 hashes. The reported False in the order analysis means the robustness test failed. The public checks verify sources, hashes, metrics, arithmetic, aliases, schedules and reports. Recomputing observations, estimates and the per-bit certificate requires the original private inputs.

Read archives with `allow_pickle=False`.

* [Primary](results/paths.npz) contains prefix losses for 16 seeds × 9 homes × 2 fragments × 137 paths × 3 prefixes, SHA-256 digests of forecasts and states, changes versus the foreign path, training hashes and quantized historical matrices. The first eight fits use single segments. Next come the 127 nonempty even subsets in increasing mask order and finally the historical local fit. Query prices and hashes cover all 136 per home.
* [Certificate](results/diagnostic.npz) contains integer microbit floors and rounding allowances, squared witness norms in packed units, witness prices in 2⁻⁴⁹ bits and digests. The [independent replay](replay.py) uses scalar counts and integer products. The [bound](dual.py) uses outward-rounded decimal arithmetic with exact integer dot products.
* [Historical](results/alignment.npz) stores prices, ideal savings, slopes and path digests for all 28 ordered forward pairs per home, in lexicographic order. Columns are nine single-source fits, their shuffled equivalents and pooled foreign. Prices and hashes add the private baseline last. No raw stream or per-tick dual vector is published.

## Private replay

Use only a disposable checkout. Follow the [restoration instructions](../predictive/REPRODUCE.md) for the original data, worker and 16 generation-four states. Keep previous study archives through branching memory. Restore and verify the [weather continuation](../worlds/CONTINUATION.md). Apply the thread limits and build above. Start with the disposable checkout's `influence/results` moved aside and no `local/influence`. Preserve the original study.

```sh
python3 -m worlds.continuation --check --strict
python3 -m influence.screen
python3 -m influence.verify --private
python3 -m influence.report
python3 -m influence.order --run
python3 -m influence.order_check
python3 -m influence.diagnostic --run
python3 -m influence.diagnostic --private
python3 -m influence.alignment --run
python3 -m influence.alignment --private
python3 -m influence.plot
make -f coupled/Makefile coupled-test
```

The four drivers use the comparison lock and support the halt utility. Resume only an incomplete command with the lock free. Per-home moments, fits, diagnostic and historical receipts and per-seed primary receipts are atomic. The order study has one atomic completion record. All 16 paired receipts and every private fit were checked. Seed 16 resumed on the first support after 81 bytes and exactly matched the 952 remaining predictions and final state. The nine independent query replays matched after the same cut. Compare numeric arrays, hashes, decisions and states across runs. Timings and dependent receipt hashes vary.

Training was limited to original bytes [0,1024). Logical support [13225,13425) and query [13425,13625) map only for weather to continuation [1600,1800) and [1800,2000). The station snapshot matched exactly. These familiar pairs are spent. No newcomer or sealed observation was used.
