# Reproducing the alignment experiment

Run from `mind` on `mind/living-core`. The run used Linux x86-64, four CPUs, 16 GiB, Python 3.12.14, GCC 14.2.0, NumPy 2.3.5, SciPy 1.17.0 and Matplotlib 3.10.8. Toolchain, library and font differences can change binary or image digests.

## Sequence of decisions

1. [455beeb](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/455beeb) registered the [opportunity calculation](SCREEN.md) on the spent Edit sample before implementation. Only a pass on both tests would justify a new registration on a fresh support and query pair.
2. [74bc292](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/74bc292) froze the [primary filter](../judge/align.py), [independent implementation](direct.py), private replay, comparisons, controls, order calculations and figure before scoring. The first 44 synthetic tests passed before the run.
3. [762d556](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/762d556) registered the [controlled shifts](INTERVENTION.md) and published the public comparison code during the primary run before inspecting its results. [36d34d1](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/36d34d1) froze the shift code and tests before computing the intervention.
4. After seeing the loss against Teacher, [dad104f](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/dad104f) specified the [feedback diagnosis](FEEDBACK.md). [14f0564](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/14f0564) froze the two calculations and tests before that replay. Neither diagnostic can change the opportunity decision.

## Inputs and public evidence

All nine homes use only the original first 1,024 bytes for training. Each fit excludes the destination except the explicit Local control. The controlled shifts use modified copies of these excluded historical observations. Historical and recipient states start empty. The high bit arrives first. Only already revealed bits enter a prediction. Support uses bytes [18025,18225) and query [18225,18425). Weather alone maps to [6400,6600) and [6600,6800) in the [verified later period](../worlds/CONTINUATION.md). These fragments were scored in [Set](../setread/README.md) and [Edit](../edits/README.md). Neither remaining fresh pair was used.

[Summary](results/summary.json) pins the input files, seed receipts, restart identity, label order and cost counts. The [archive](results/paths.npz) indexes costs by seed, home, support or query, compact path and prefix (25, 100, 200 bytes). Reconstruct the full 325 columns from Set 0–298, Edit compact 7–19 and Align compact 7–19. Seven native and neutral prices and forecast digests must agree exactly across all three. The current archive preserves accuracy and change counts for 13 new paths. States, tags, policies and action sequences are digests. All observations, posterior checkpoints and per-bit codes remain private.

* Training contains the integer losses for 9 × 8 historical fragments, 16 contexts and 20 actions. Each fit minimizes the pooled cost at each context, with the first minimum breaking a tie. Eight single panels, all 127 even nonempty subsets by ascending mask, and Local comprise the 136 historical fits. The three final controls are Shuffle, Single and Flat. Action counts exclude the 64 fair opening ticks.
* Acquisition uses exact arithmetic on archived binary64 prefix prices. Retention uses integer units of 2⁻²⁰ bits over all 1,024 bits in a segment. Its [fold definition](../partial/RETENTION.md) has three sets, padded to 16 entries. The [opportunity ceiling](results/CAPACITY.md) uses exact price sums and deducts a millionth of a bit per visit before downward rounding.
* The [shift receipt](results/intervention.json) stores aggregate prices and counts by home, treatment, window and method. The [feedback receipt](results/feedback.json) stores home, historical panel, insertion order, position and downstream delay. Only triangular entries through the last bit before a block reset can be nonzero. All treatment code paths are independently recomputed on private replay.

## Public verification

A clean checkout with the earlier public archives suffices. These commands rebuild the sandbox, check the decision and recompute the analyses from aggregate prices. Reconstructing the filter trajectories and the individual envelopes requires private replay.

```sh
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
make -s -f coupled/Makefile build/coupled
sha256sum align/results/* > build/align.sha
python3 -m unittest discover -s tests -p 'test_align*.py'
python3 -m align.verify
python3 -m align.order
python3 -m align.order_check
python3 -m align.report
python3 -m align.intervention
python3 -m align.feedback
python3 -m align.figure
sha256sum -c build/align.sha
```

A separate direct check of the two 2% thresholds uses exact archived prices.

```python
from fractions import Fraction as F
import numpy as np

def read(group):
    with np.load(group + "/results/paths.npz", allow_pickle=False) as archive:
        return archive["costs"][:, :, 1, :, 2]

old,edit,new = map(read, ("setread","edits","align"))
assert np.array_equal(old[:,:,:7],new[:,:,:7])
assert np.array_equal(edit[:,:,:7],new[:,:,:7])
all_paths = np.concatenate((old,edit[:,:,7:],new[:,:,7:]),axis=2)
with np.load("align/results/paths.npz",allow_pickle=False) as archive:
    floor = archive["bounds"][:,1]
paid = ceiling = realized = F()
for i,w in np.ndindex(16,9):
    prices = list(map(F,all_paths[i,w].tolist()))
    paid += prices[0] + 5504 + F(51200,65536)
    ceiling += max(0,min(prices[:312])-F(float(floor[w])))
    realized += max(0,min(prices[:319])-prices[319])
print(float(100*ceiling/paid),float(100*realized/paid),50*min(ceiling,realized)>=paid)
```

## Full replay

Use a disposable worktree with the [verified streams and original generation-four states](../predictive/REPRODUCE.md), [later weather period](../worlds/CONTINUATION.md) and the numerical settings and build above. Move only that disposable copy of `align/results` aside. Use an empty `local/align` in that worktree. Preserve the original receipts and checkpoints. Do not disturb another running job.

```sh
set -e
python3 -m worlds.continuation --check --strict
python3 -m align.screen
python3 -m align.verify --private
python3 -m align.order --run
python3 -m align.order_check
python3 -m align.report --run
python3 -m align.figure
python3 -m align.intervention --run
python3 -m align.feedback --run
make -f coupled/Makefile coupled-test
```

The study drivers use the exclusive comparison lock and recognize `python3 halt.py`. After interruption, verify the lock and run the identical unfinished command with unchanged inputs. The drivers validate completed cells and refuse to overwrite completed receipts. Compare policy, price, trajectory and action digests, exact decisions and work counts. Elapsed time and receipts incorporating timestamps or CPU measurements may differ.

## Work and accounting

Each visit pays the column-zero raw query cost plus 5,504 program bits and 51,200 steps at 1/65,536 bit per step. The total was 959,601.435919 bits. Extra fitting, search, storage and comparison costs are waived only for this optimistic opportunity measurement. No compute-matched native development result follows from this experiment.

| Stage | Receipt CPU seconds | Receipt seconds elapsed | Command CPU seconds | Command seconds elapsed |
|---|---:|---:|---:|---:|
| [Primary screen](results/summary.json) | 296.461 | 100.181 | 297.745 | 101.458 |
| [Order analysis](results/order.json) | 1.151 | 1.153 | 2.482 | 2.495 |
| [Tables and retention](results/tables.json) | 1.094 | 1.095 | 2.780 | 2.784 |
| [Controlled shifts](results/intervention.json) | 62.887 | 63.880 | 64.343 | 65.323 |
| [Feedback interventions](results/feedback.json) | 50.407 | 51.636 | 53.049 | 54.382 |
| Private replay | — | — | 56.396 | 20.307 |
| Exact order check | — | — | 1.129 | 1.130 |
| Figure | — | — | 3.068 | 3.072 |
| **Sum before rounding** | **412.001** | **217.945** | **480.992** | **250.951** |

Command times include process startup and writing. The two pairs of columns overlap. Original [native donor training](../coupled/REPRODUCE.md), data preparation, software development, tests and export verification are separate. The 305 inherited non-native paths reuse 140,544,000 prices. Earlier primary receipts record 1,618.667 CPU seconds for Set and 550.359 for Edit. Some tests ran alongside single-worker analyses.

* The [primary inventory](results/RESULTS.md#computation-and-restart) covers historical training, all shadow filters, full search, recipient paths and 1,260 retention passes. It includes 1,042,108,416 mode and lag slots. This counts algorithmic work with shared inputs. It is not a CPU instruction count.
* The existing sandbox made 864 visits with 460,800 packet comparisons. It used 44,369,664 neuron steps including the 132,864-step wake from the first support on seed 16. The remaining 952 predictions and synchronized state matched. An independent replay checked all 126 private training, fragment and retention cells and 4,746,240 predictions. A separate mid-block alignment restart restored 64 bits and the quantized posterior, then reproduced all 952 suffix predictions.
* Two implementations independently priced 921,600 continuation codes each for the controlled shifts and 3,686,400 predictions each for the feedback comparison. The [shift](results/INTERVENTION.md#audit) and [feedback](results/FEEDBACK.md#reproduction) reports give separate work inventories. All 160 checkpoints stayed local, including 16 seed receipts and nine cells per supplementary experiment.

## Verification record

The [evidence commit](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/1003b1329d667d2fb16e2ffb9dbb7981da710345) was exported to a clean directory without private inputs or checkpoints. Rebuilding the sandbox, running all 60 focused tests and verifying the primary decision, both order calculations, tables, two supplementary analyses and plot took 52.468 CPU seconds over 52.251 seconds. All 13 evidence files matched byte for byte. The five receipts bind 65 distinct inputs.

The three-worker regression run passed all 1,729 tests discovered in 341 modules at launch. It took 1,107.732 CPU seconds over 380.546 seconds, including discovery. Four additional feedback tests added during that run passed separately in 3.194 CPU seconds over 3.278 seconds. Final discovery counted 1,733 tests in 342 modules. The 60 focused tests in the clean export overlap this coverage. The native sandbox, invariant, hiring, trust, fusion and coupled checks passed in 0.588 CPU seconds over 0.603 seconds.
