# When should private counts be discarded?

**Even perfect reset timing saved only 0.01897% of the original charged cost.** The [registered search](SCREEN.md) covers every one of the 2⁹⁹ boundary schedules for each of three fixed mixtures. Total savings were 181.11 bits on 954,955.65 charged bits, or 0.11161% relative to raw pool loss. Only 23 of 144 queries improved on the reference. This class falls below the 2% cutoff for native implementation.

## What transferred

After each 16-bit block, the judge compared short and long histories against a predictor that never resets. It estimated from other homes how often such evidence signals a useful fresh start, measured by the clipped loss difference in the following block. The recipient could use an earlier response only after that entire block ended. Its local counts, history and private outcomes stayed local.

The foreign rule mainly discouraged resets. It reset 0.96 times per 99 opportunities on average, against 11.56 with only previous local evidence. In isolation the foreign rule saved **0.17128%** over private timing, with an eight-panel 95% interval of [0.12092, 0.22164] percent. It also beat never resetting by 0.01778 raw bits per byte at 200 bytes. The isolated comparison shows an advantage against weaker choices. The best possible standalone schedule still needed 6.23338 bits per byte, well above the 5.45209 used by native forecasts selected on prior support.

Adding the adaptive rule to the full reference changed only **one of 144** support-selected query forecasts. It increased total cost by 0.00237%, with panel interval [−0.00798, +0.00324] percent for savings. Across both phases 1,962 of 10,656 feasible path entries repeated an existing forecast within their visit. The effective menu was smaller than its nominal size.

## Why the last gain is fragile

The cumulative standalone rule changed one of 891 boundary decisions from round one to two, none from two to three, and two from three to four. Mean cost across 25, 100 and 200 bytes fell by 0.000335, 0 and 0.020715 bits per byte. All of the final gain came from satellite observations. Removing that home eliminated it. Even these tiny changes were driven by a single deterministic sequence of historical panels, with extra training data at each round. There is no evidence of sustained transfer.

## Checks and cost

The external judge priced 30,394,368 conditional count estimates, 307,584 signal probabilities, 13,824,000 forward codes and 57,600 additional history predictions. It evaluated 4,363,200 candidate segments over 69,811,200 codes, then regenerated 1,382,400 winning codes. It used 44,369,664 native steps including the 81-byte restart. The complete screen took 276.17 CPU seconds and 97.88 elapsed seconds. A 16-value binary64 prior alone costs 1,024 bits. Resetting discards count data and preserves the raw suffix. The result applies to these count models, joint hard resets at 16-bit boundaries and fixed mixtures. Continuous age mixtures and selective per-cell forgetting remain outside this bound.

[All tables](results/RESULTS.md) · [Receipt](results/summary.json) · [Archive](results/paths.npz) · [Verification and replay](REPRODUCE.md)
