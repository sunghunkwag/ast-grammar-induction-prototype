# Can a learner teach another learner how to edit a predictor?

**Composing edits helped, but transferring the proposal rule gave no advantage over local learning.** In this exploratory [home study](SCREEN.md), Edit added **0% charged savings** in 144 visits. Even a judge with all the answers could recover zero by choosing the best sequence of extensions for each width. Both tests needed 2% to justify spending a fresh pair of samples. We omitted this family and left both remaining pairs, development data and exams untouched.

## What the recipient learned

After [the set experiment](../setread/README.md), the question was whether experience could change the structure of the computation a new learner builds. Each recipient began with new counts of private bits by position. Each edit could refine a context or predict the mistakes of the current program. An accepted program became the parent of future edits up to depth three.

The external judge trained a 768-byte proposal table on 72 historical segments. It estimated how well an edit would do on the next block given its recent performance, depth and operation. The 4,709,376 targets overlap because many edits use the same bits. A recipient received only a table fitted on eight other homes. It tried a proposed edit on the following 128 bits while the parent kept forecasting. Only a decrease in loss on those bits authorized a change to future predictions. All policy comparisons use causal forecasts. Only the separate bounds and free fallback use answers in advance.

## What helped on the reused queries

The [full results](results/RESULTS.md) price the same nine 200-byte queries previously used by Set. For each of 16 paired seeds, all editing arms used the same candidate bank. Local had equal historical exposure, Replay fitted from scratch as observations arrived. Positive savings below favor Edit. Intervals summarize paired differences across nine home means. The 16 seeds repeat eight panels twice, and the homes share donors. These are descriptive comparisons.

| Comparison | Raw bits per byte | Edit savings | Home 95% interval |
|---|---:|---:|---:|
| Edit | 5.62045 | — | — |
| Unedited parent | 6.41878 | +0.79833 | [+0.14053, +1.45614] |
| One edit at most | 5.95435 | +0.33390 | [+0.09851, +0.56929] |
| No error models | 5.62758 | +0.00713 | [−0.01364, +0.02791] |
| Local historical fit | 5.53504 | −0.08540 | [−0.26278, +0.09197] |
| Scratch replay | 5.48834 | −0.13211 | [−0.40089, +0.13667] |
| Exhaustive immediate edits | 5.50082 | −0.11963 | [−0.44360, +0.20434] |
| Earlier distance kernel | 5.34946 | −0.27099 | [−0.65860, +0.11662] |

Deeper programs beat the single-edit ablation in eight of nine homes. The mean losses against Local and Replay persisted in every single-home omission. The paired panel intervals on savings were [−0.11595, −0.05486] and [−0.16265, −0.10156] respectively. The corresponding home intervals include zero. The earlier support fragment never selected Edit. Adding it to the reference menu left every chosen query forecast unchanged.

![Cost over four rounds of donor history and comparisons before and after adaptation](results/transfer.png)

## What accumulated

In the [original order](results/ORDER.md), savings on the equally weighted mean of the 25, 100 and 200-byte rates were −0.00664, +0.00136 and −0.00059 bits per byte. Of 2,520 acquisition orders, 990 improved the final rate over the initial rate. Just seven achieved three positive nonshrinking gains. Four did so over 200 bytes and one over the last 100. These orders share observations.

All three [retention checks](results/RETENTION.md) passed overall and in every single-fold omission. Accumulating history saved 0.01346 bits per byte on early donor data and 0.01384 on early excluded data relative to keeping only the last pair. On late excluded data it saved 0.00324 over freezing the first pair. The donor check reuses training data. Both excluded-domain intervals include zero. Retaining prior performance did not establish accelerating acquisition.

## Two distinct limits

**Which programs could win?** The [capacity calculation](results/CAPACITY.md) considers 116,961 schedules per width, allowing immediate extensions and perfect selection. Two exact dynamic programs agree. On these observations the 585 alternatives per width produced just 309 distinct program forecast sequences. Even 135 different fitted tables yielded only 3 to 72 different mixed forecasts per home. Granting arbitrary replacement at every block, including the first, raised the shared-program ceiling to just 0.01513% of charges. Dropping weather erased this gain. This limits the chosen grammar, clock, replay convention and mixture on these queries only.

**When could the policy act?** The study specified an impossible early comparison in the [original design](SCREEN.md). The first 25 bytes end at bit 200. A delayed policy needs 128 bits to propose and 128 more to validate, so the earliest change is bit 257. The joint requirement remains failed. The [timing diagnostic](OPENING.md) was added before inspecting results and has no role in eligibility.

The [first 25 bytes where edits could act](results/OPENING.md) showed a 0.05243 advantage over Local that reversed under omission and a 0.05997 deficit against Replay. In the last 100 bytes Edit lost 0.22188 against Replay. Of 3,425 accepted edits, [2,364 beat the same parent again](results/SURVIVAL.md) on the following block. That 69.02% compares with 70.23% for Local and 69.75% for the shuffled policy. The events overlap across widths and panels. Success on selected edits alone gives weak evidence of an advantage for the transferred rule.

## Would specialization overcome the limit?

[Choosing separate programs at each position](results/SPECIALIZATION.md) gave an optimistic ceiling of 0.01053% with validation and 0.02647% with immediate extensions. Both vanished when weather was omitted. Even allowing a different program at every position and block from the first bit gave **at most 1.07520%**. Every single-home omission stayed below 2%. This diagnostic allowed the judge to choose with hindsight at no extra charge. The evidence points to limited predictive capacity in the available programs. Faster validation or a better proposal policy within this class cannot close the gap on these samples.

[Reproduction and work accounting](REPRODUCE.md) cover the external training and search, the existing C sandbox controls, all 312 paths, private restart and independent checks. The experiment never reached a native equal-compute transfer trial. [The original development and replication requirements](../lens/PLAN.md) remain in force.
