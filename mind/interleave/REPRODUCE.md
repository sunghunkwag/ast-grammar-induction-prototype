# Reproduce the switch and recurrence studies

Work from `mind` on branch `mind/living-core`, at a revision that includes the evidence. The original runs used Linux x86-64, GCC 14.2.0, Python 3.12.14 and NumPy 2.3.5 with Matplotlib 3.10.8 for the figure, four CPUs and 16 GiB. Exact comparisons use the same compiled worker and numerical stack.

## Frozen studies

| Measurement | Registration | Frozen implementation | Support | Query |
| --- | --- | --- | --- | --- |
| [Switch](SCREEN.md) | [d19c492](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/d19c492) | [018970e](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/018970e) | [9225, 9425) | [9425, 9625) |
| [Recurrence](../carry/SCREEN.md) | [9d04830](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/9d04830) | [cf575fe](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/cf575fe) | [9625, 9825) | [9825, 10025) |

The second study was registered conditionally while the first was running. Its driver requires the first study's omit decision. The [hindsight check](HINDSIGHT.md) was specified [after seeing the first result](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/f57329e) and [frozen](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/ee9b730) before replay. The [structural recurrence check](../carry/REDUNDANCY.md) was [registered](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/6030695) during the second study. Its [implementation and results](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/0a443fd) also include the switch replay. The [prior bound](../carry/PRIOR.md) was [specified](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/b005dab) after seeing the primary results and [frozen](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/b96ba76) before its own replay. None of the diagnostics changes a decision.

The primary data are the first nine homes in the pinned manifest. Offsets are bytes with an exclusive right endpoint. Every historical segment, support and query starts with a new private state. A foreign fit uses historical segment (seed−1) modulo eight from each other home, a total of 1,024 bytes. Historical local controls receive the same amount from the destination alone. Each segment contains 128 bytes. The 16 paired seeds therefore reuse eight training panels. The original native G4 baseline can reflect experience on these familiar streams. No new kind was examined.

## Public audit

No raw streams, saved donor states or tokens are needed. Keep the published result directories intact.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
make -f coupled/Makefile build/coupled
python3 -m unittest discover -s tests -p 'test_interleave*.py'
python3 -m unittest discover -s tests -p 'test_carry*.py'
python3 -m interleave.verify
python3 -m interleave.report
python3 -m interleave.hindsight
python3 -m carry.verify
python3 -m carry.report
python3 -m carry.redundancy
python3 -m carry.prior
python3 -m interleave.plot
```

The [common auditor](../judge/home.py) checks the source and binary digests, archive identity, exact history and menu summaries, restart record and all per-seed work receipts. The additional independent decision calculation operates on exact fractions of the published binary64 prices. Each verifier checks consistency of the archived evidence. Reconstructing the forecasts from observations requires private replay.

For a query compare the complete-trajectory minima before and after the allowed expansion. Sum those savings over 144 queries and divide by summed original pooled loss plus 144 × (5,504 + 51,200 / 65,536) bits. Only an unrounded result ≥ 2% qualifies a learner. The instrumented native worker checks 14,752 program bits separately. Search, support, fitting, extra program storage and diagnostic calculations are waived at this favorable gate. These measurements cannot establish an equal-compute advantage.

For forward comparisons choose solely by the preceding 200-byte support loss and retain that index through all query prefixes. The code constructs candidate prices in batches before applying this index. There is no separate time-stamped record of a pre-query commitment. Synthetic suffix interventions check the candidate forecasts and the independence of selection from query prices. The hindsight options never affect a recipient or a forward choice. Shared observations across panels and multiple descriptive comparisons limit interpretation of all t intervals.

## Read the archives

Load each `results/paths.npz` with `numpy.load(path, allow_pickle=False)`. The cost axes are 16 seeds, nine homes, support then query, candidate, and cumulative wire losses after 25, 100 and 200 bytes. The hashes omit the last axis and cover little-endian unsigned 16-bit codes. State digests cover the pooled trace, final pooled state and fresh trace. Each `results/summary.json` includes exact column labels, costs, work units, seed timing and digests. All column ranges below are zero based with the right endpoint excluded.

**Switch.** [Costs](results/paths.npz) and [receipt](results/summary.json). Base is [0,21). Expand with [21,23), [27,29) and [35,85). Forward menus use only [0,35). The final pair [85,87) bounds arbitrary convex switching per tick between the same two forecasts, holding the blend mode fixed. Regular and scrambled training costs have axes home, segment, assignment, transition pair. The prior rows are foreign, shuffled, historical local and scrambled foreign. The `removed` array uses home, fragment, mode, excluded residue, prefix. The 36 history paths cover nine homes and four sample sizes.

The two-state forward calculation carries exact integer joint masses. For 1,600 ticks, each state has at most 38,402 bits of numerator before forecasting. The common denominator cancels. Bayesian mixtures over candidate forecasts use binary64 cumulative losses and shifted exponentiation. The additional [answer-access receipt](results/hindsight.json) gives the expected advantage at the observed histories and sums of conditional variances. Replay checks all archived selection digests, including repeated panels. Once present the receipt permits a data-free recomputation of its [summary](results/HINDSIGHT.md).

**Recurrence.** [Costs](../carry/results/paths.npz) and [receipt](../carry/results/summary.json). The prospective Base uses [0,34). For the retrospective decision alone add column 41 to the reference. Expand by 34, 37, 42 and 43. The grid price of XOR alone is column 44. No support menu uses columns from 41 onward. Column 11 is XOR averaged over widths, also included in the 16 memoryless rules. Their repeated trajectories contribute no additional choices to a minimum.

The grid uses axes home, fragment, program and width minus two. The program array drops the last axis after online Bayesian width averaging. The training axes are home, segment, regular or displaced predecessor and program. All three arrays store uint64 sums on the exact 2⁻⁴⁹-bit price grid. Divide by 2⁴⁹ to read total bits. The comparison uses the normalized segment votes, with an independent restricted fit on the memoryless set. For every fragment the driver reprices the four selected retrospective paths from their raw wire codes. The offline [symmetry check](../carry/results/REDUNDANCY.md) works from the public totals and a joint state construction.

The [prior certificate](../carry/results/prior.json) stores only rounded-up log likelihood ratio bounds per home and the resulting summary. Offline verification rechecks the universal caps, tariff and consistency with individual path prices. Reconstruct the empirical bounds from the two query banks with both primary archives present and this certificate absent. The [figure](results/steps.png) is descriptive. Its source reads published switch prices and labels only.

## Cost and restart checks

The two primary screens used 1,053.20 CPU seconds and 343.78 elapsed seconds in total, including historical fits, controls, support, search, native work, validation inside the run and restart. The two additional forecast replays used 152.33 CPU seconds and 52.76 elapsed seconds. These sums exclude earlier donor training, the later archive audits, unit tests, offline structural enumeration, rendering and repository operations. See individual [switch](results/RESULTS.md), [recurrence](../carry/results/RESULTS.md), [conditional](results/HINDSIGHT.md) and [likelihood](../carry/results/PRIOR.md) reports for work units and memory. Each primary screen repeated the last 952 packets of the designated support after waking the worker at byte 81. The packets and synchronized state matched in both cases. Primary native work totaled 88,739,328 neuron steps, including the two restart checks. The 32 local seed receipts stay outside Git.

## Private replay and interruption

Use a separate disposable checkout of the same revision. Preserve the original receipts. Follow the [restoration guide](../predictive/REPRODUCE.md) to restore the nine checked home files, native controls and the original 16 generation-four coupled checkpoints. Recreating the original donors would require the original development inputs. Keep those inputs outside these measurements. Set the single-thread variables and build the worker as above.

In that separate checkout set aside the published result directories and start with empty corresponding local checkpoint directories. Run sequentially.

```sh
python3 -m interleave.screen
python3 -m interleave.verify --private
python3 -m interleave.report
python3 -m interleave.hindsight
python3 -m carry.screen
python3 -m carry.verify --private
python3 -m carry.report
python3 -m carry.redundancy
python3 -m carry.prior
python3 -m interleave.plot
make -f coupled/Makefile coupled-test
```

The driver holds an exclusive comparison lock. Use `make stop` for an intentional halt. On interruption repeat the original command when the lock is free. It rebuilds shared inputs and verifies each finished seed against pinned files before reuse. Each study retains one atomic receipt per seed, repeats interrupted seeds, and refuses to replace a completed summary. Timings and digests including timing can differ on replay. Compare numeric arrays, forecast and state hashes, restart evidence and decisions. All worker predictions use the original Linux sandbox. The Python judge alone computes the external hypothetical paths.

Run each phase one at a time. The private hindsight replay needs only the first study, the verified nine homes and an absent secondary receipt. An interruption before its atomic write requires repeating that short diagnostic. The second screen pins the complete first summary, including timings. Regenerating the first study therefore changes the second signature. Keep the paired regenerated files together and do not mix in receipts from the original run. The original [coupled experiment](../coupled/README.md) accounts for the reused donor training.
