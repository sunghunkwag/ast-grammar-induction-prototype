# Does a grammar learned on other streams make adaptation faster?

**No transfer gain on this sample.** A grammar that could recursively combine four private predictors saved 0.02031 bits per byte over a grammar limited to one split. Yet the same amount of training on a destination’s own history beat the transferred grammar on **all nine domains**. Transferring the grammar added **0% of the charged budget** across 144 visits. None of the 135 fitted foreign grammars could improve on the earlier alternatives, even with free selection after seeing the query.

Both [registered gates](SCREEN.md) required 2%. We omitted this family. These are exploratory results on previously scored observations. No new native learner, equal-compute development comparison, fresh pair or sealed exam qualified.

## What the system learned

[Factor](../factor/README.md) lost its early lead over private learning as more observations arrived. This time the historical procedure learned how to combine rules for spans of different lengths. A rule can emit through a private predictor or split a span and pass a type to each child. A 32-bit block has **176,520** possible typed trees. Only production probabilities travel. The recipient's four predictors use a recent bit context, a learned delay, a repeat of the previous block or a copy matched to the current prefix.

The [primary calculation](../judge/parse.py) pooled posterior production counts over completed training blocks. To issue a probability it summed over every possible parse, giving the undisclosed suffix total mass one. A [second implementation](direct.py) enumerated the training trees and collapsed predictive trees by their terminal assignments. It made every prediction before updating its state. Both calculations agreed, including after a restart inside a block.

## Adaptation

The [full tables](results/RESULTS.md) include every seed, ablation, support choice and omission. Each historical panel used one segment from each of eight donors. The 16 sandbox seeds repeat eight panels twice. Rates cover all 200 query bytes. Positive savings favor Parse. Descriptive Student intervals use nine home means. Donors overlap across homes.

| Comparison | Loss in bits per byte | Parse savings | Home 95% interval |
|---|---:|---:|---:|
| Transferred grammar | 5.85356 | — | — |
| No splits | 5.97113 | +0.11757 | [+0.09263, +0.14251] |
| Only one split | 5.87387 | +0.02031 | [+0.00177, +0.03885] |
| Swap child types | 5.85689 | +0.00333 | [−0.00103, +0.00769] |
| Fit the same volume from the destination | 5.79024 | −0.06332 | [−0.10186, −0.02477] |
| Retrain after each completed block | 5.80823 | −0.04533 | [−0.07325, −0.01741] |
| Mix five private controls | 5.81254 | −0.04102 | [−0.07915, −0.00290] |

Against retraining, Parse saved 0.01106 bits per byte in the first 25 bytes, then cost 0.03035 more in bytes 26–100 and 0.07066 more in bytes 101–200. The opening interval [−0.01784, +0.03997] includes zero. The late interval [−0.11515, −0.02617] favors retraining. The best complete reference per visit beat Parse by 283.61 bits on average. Adding Parse to the support menu changed no choice.

![Four historical rounds and paired early and late comparisons against eight controls](results/transfer.png)

The chronological gains in mean prefix loss were −0.001505, +0.000730 and +0.000183 bits per byte. Of [2,520 acquisition orders](results/ORDER.md), 1,530 improved from first to last, but only **three** sustained positive nonshrinking gains at every transition. All orders end with the same evidence. In [retention probes](results/RETENTION.md) the cumulative fit saved 0.00150 bits per byte against the latest pair on early donor material. Both checks on historical segments from the excluded domain failed.

## Why recursive splitting helped a little

The [depth study](results/DIAGNOSTIC.md) kept the same fitted probabilities and conditioned on allowed tree sizes before each block. The mixture over all sizes cost 5.85356 ideal bits per byte. Shallow trees alone cost 5.87817 and deep trees alone cost 5.90656. Deep trees cost more than shallow trees both overall and after every one-domain omission, in paired and final fits. The benefit came from allowing a range of depths. No consistent advantage of deep trees alone emerged.

The limiting factor for this grammar was the evidence its four predictors could supply over each eight-bit span. The [135 fitted trajectories](results/CAPACITY.md) offered zero charged savings even if an oracle switched between them after seeing every bit. An oracle that could choose **any terminal** after seeing each full eight-bit span could save at most **0.23217%** with rounding allowance. This bound also covers any mixture over those assignments fixed at block start, even if the mixture changes between blocks.

## Can the choice be made more frequently?

We [registered a follow-up](ROUTING.md) after observing the large difference between eight-bit and one-bit oracles. The [two independent calculations](results/ROUTING.md) let a judge choose an expert or blend on the basis of the four forecasts at each tick. The judge used the answers to optimize its choices. These ceilings measure how much room a restriction leaves.

| Information available to the judge | Charged ceiling |
|---|---:|
| Free choice every tick using exact wire prices | 6.78352% |
| One choice per home and exact forecast vector | 2.75751% |
| Same, discarding the lowest bit of each numerator | 0.86608% |
| Per-home choice using the longest matching prefix in donor history | 1.87766% |
| One shared choice per exact vector across domains | 2.11307% |
| One shared convex blend per exact vector across domains | 2.38410% |

Of 14,400 ticks, 11,638 had an exact forecast vector in another domain's training history. Within a query, 3,589 ticks had a vector seen only once. A lookup optimized on those answers can exploit singletons. The shared blend ceiling fell to 1.75251% on its weakest single-domain omission. **No causal rule attained these ceilings.** The follow-up gives no permission to promote the grammar or to spend either reserved pair.

[Reproduction, costs, artifacts and verification](REPRODUCE.md) · [Research ledger](../CONTINUE_RESEARCH.md)
