# Can a prior over anonymous transition rules transfer?

The [pooling study](../pooling/results/RESULTS.md) lost to private updates when native mixtures were allowed. All its local summaries discarded the order of the observations at a recurring context. Test whether one can transfer a distribution over small programs for how outcomes change **between visits**. Each recipient infers a separate latent program at each key. No lag, key, address, outcome or posterior is transferred.

## Fixed home sample

Use the same 16 checked coupled states as the pooling study. Open only the nine original homes. Use independent private recipients and empty counts on support bytes [8025,8225) and query [8225,8425). Keep the first seven columns in the original order, pooled worker slots 0,14,7,8, fresh slots 0,14 and neutral half. Compare all pooled outputs and final state under two wire schedules. Check the seed 16 first home support at the 81-byte wake. Check synthetic suffix causality. Only the external judge sees hypothetical predictions. No development or sealed family participates.

## Candidate model

Test suffix depths 2, 5 and 8 of earlier raw bits, zero padded. Each suffix has its own sequence of visits within a fragment. The first visit predicts one half. At each later visit a program predicts whether this outcome will differ from the last outcome at this key. The index for the program is the last three *completed* changes at this key, newest in the least significant bit, padding with zero. Program j in 0 through 255 proposes change exactly when bit index i of j is one. Its actual change probability is 1−e if proposing change, e otherwise. Use all programs in order at e=1/8 then e=1/4 and finally one constant half program. For a reduced orderless control keep only indices 0,255,256,511,512.

For each key start with the same mixture weights. After a transition, update its posterior by multiplying by the probability assigned to the observed transition under each program and renormalizing. Average proposed change probabilities using the posterior before disclosure and convert to a probability of one using the previous outcome. Round at the wire only, nearest 16-bit code with ties up and clipping to [1,65535]. Use stable normalized likelihoods. No posterior from one private key enters another's likelihood.

## Training and comparisons

Build the final vector of transition likelihoods per key on each of eight disjoint 128-byte segments per home, starting from empty history on every segment. Ignore keys with no transition and normalize each row by its largest likelihood. Starting uniform, perform 16 expectation-maximization steps per depth on the eligible rows. Each step averages posterior responsibilities across rows then mixes in 0.001 uniform mass. Use uniform on an empty pool. This estimates an empirical distribution across private programs, with no labels beyond raw bits. For paired seed i train on segment (i−1) modulo eight of each other home only. Historical local controls use the destination's first eight segments. Fit the reduced model separately on the same foreign data, using reduced row normalization. Shuffle the fitted foreign weights within each group of 256 rules using two consecutive PCG64(seed) permutations reset per depth. Keep the last weight fixed.

After the seven original columns, use these groups, three standalone trajectories each in increasing depth order.

1. Private Beta(1/2,1/2) frequency of ones at the key, then private Beta(1/2,1/2) frequency of change at the key with neutral first outcome.
2. Uniform prior with posterior updates, then a private empirical prior refitted from scratch on this fragment every 400 completed ticks using the same 16 steps. For each block combine the new prior with that key's entire earlier likelihood. Start uniform. The next 400 ticks may use only disclosed outcomes.
3. Learned foreign prior with posterior updates, shuffled prior with updates, historical local prior with updates, foreign prior without posterior updates, and reduced foreign prior with updates.
4. Hindsight only, a prior fitted on this fragment with 128 iterations and 0.00001 uniform mass. Include the learned foreign prior itself as fallback when measuring the expanded family. No hindsight prior may be selected on support.

Use one depth throughout a trajectory. Keep priming and search work visible. Controls with differing program counts and training budgets are diagnostic. They do not establish matched-compute superiority.

## Single decision and optimization check

Reference is the best whole-query trajectory among the first seven columns and the four private or uniform groups. Expand by the three fitted hindsight paths and three ordinary foreign paths, preserving free fallback. Sum differences of minima over 144 visits and divide by original pooled raw loss plus 5,504 program bits and 51,200 steps at 1/65,536 bit per step per query. Only at an unrounded **2% or higher** proceed to a preregistered native implementation and matched 16-seed transfer wall. Otherwise omit this proposal. The decision is for this fixed search. It waives all additional costs and grants knowledge of query outcomes for the diagnostic fit.

Check how much better an arbitrary shared prior could do. The unrounded mixture probability of the visit sequences is the product of the per-key prior-weighted likelihoods times one half for each first outcome. For likelihood rows L and a fitted prior w, sum log(Lw) is concave. Bound further improvement by the largest gradient component minus the number of rows, in nats, clipped below at zero. Translate to bits and allow 1,600 times log2(1 + 1/(131,072 × 0.125)) for favorable wire rounding. Check the telescoping likelihood directly. Report this numerical upper estimate separately. It is a diagnostic on this model family and never a new decision.

Use cheapest whole support trajectory, first tie, for forward selection. Compare adding foreign to the reference against adding shuffled, with and without native options. Compare each ablation, short and long prefixes (25, 100, 200 bytes), trajectory duplication, panel and seed uncertainty, omission sensitivity and full physical work. Separately fit on the first 2g segments from each other home in rounds 1 to 4. Choose a depth by the first round's support loss and freeze it. Report adjacent changes in mean prefix cost, prior movement and prediction differences. Growing history has one deterministic trajectory per destination and no decision power.
