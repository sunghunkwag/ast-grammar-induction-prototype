# Can experience teach a recipient to build a private graph?

Register at 9f9c5be before implementing or inspecting new fragments. [Changing only the prior](../carry/results/PRIOR.md) has limited value in the previous fixed banks. Yet displacing a predecessor cost about a bit per byte. Here a transferred function repeatedly decides which dependencies to activate from evidence in a new stream. A useful function should improve late predictions against a private graph, survive comparison with shuffled choices and keep improving with more history.

## Paired screen

Use all 16 original coupled G4 seeds and the nine verified home streams. Training comprises the first eight 128-byte fragments per stream. Seed i receives fragment (i−1) modulo eight from each of the other eight homes. Historical local fitting receives all eight fragments from the destination. Start each fragment empty. Use support [10025,10225) and query [10225,10425) in bytes. No newcomer, sealed, label or query input enters a historical fit. Repeat the original external Python judge, native seven options, paired schedule verification and seed 16 wake at byte 81. No changes to sandbox, rewards or original charges.

## Directed dependencies

Consider every width s from 2 through 33, counting t from zero. A node is a position p = t modulo s. Its target is the change bit d[t] = y[t] XOR y[t−s], with missing observations and changes zero. A node may use a parent d[t−l] from an earlier position in this group or any position in the previous group. Candidate lags l run from 1 through s+p. Each incoming edge has a private count of past changes at this node conditional on its parent bit. The marginal counts all earlier visits to this node. At each tick compute the marginal and every conditional probability with a half-count per outcome. Invert the change probability with y[t−s] to predict the original bit. Round after inversion to the nearest integer in units of 1/65536, ties upward, clipped to [1,65535]. Only then reveal y[t] and update all edge and node statistics. Earlier positions in the first group can have zero-padded parents. No position or selected identity travels across homes.

Rank edges by cumulative earlier marginal loss minus conditional loss at that node, highest first, shorter lag first on ties. For ranking alone use individual wire losses rounded to the nearest 1/1024 bit, half up. Call the first two edges A and B. Index the rule by the following integers in order, combining by mixed radix with the last changing fastest.

* Is A the nearest parent (lag one)?
* Prior visits at this node matching A's current parent bit, binned as 0–3, 4–15, 16 or more.
* Absolute wire disagreement between A and the marginal, at least 8192 units or smaller, coded one for at least.
* A's earlier advantage in bits, binned below 0, [0,2), [2,8) or at least 8.

Each of the 48 cells takes one of five actions. In order these emit the marginal, A, B, the nearest edge, or the mean of A and the marginal rounded half up. At most one incoming edge is active. All proposals are updated even when inactive. For the matched null map a selected lag l to 1 + ((l−1+r) modulo (s+p)), where r is sampled uniformly from 1 through s+p−1 in tick order using a fresh PCG64(89000+s) generator per width and fragment. Keep the action, degree, blend amount and cell fixed. This preserves graph construction work but breaks the selected relation. For the matching predecessor control use l=s.

## Learning and menu

Accumulate exact price totals per cell and action across all widths on training fragments. Use the existing wire grid in units of 2⁻⁴⁹ bits with sufficiently wide sums. At every cell choose the action with least accumulated loss, first tie, also for empty cells. This table alone transfers. Compare with a PCG64(seed) permutation of its 48 entries, a destination fit, and private online refitting from zero using the same sums across all widths through the preceding tick only. For each policy average the 32 widths online using the [same uniform initial Bayesian mixture](../interleave/mix.py) on the policy's earlier wire probabilities. No query-selected widths or policies enter support decisions.

In order use these complete paths.

1. Columns 0–33 are the original seven and the feasible [recurrence Base](../carry/SCREEN.md) including Phase, Split, XOR, arithmetic and all memoryless choices including program 60, the learned memoryless mixture and full private mixture. Use the original historical votes. Then include its full foreign online option at 34.
2. Add the five constant graph actions, matching predecessor, a private test taking A only for strictly positive cumulative advantage, and private online refitting in that order (35–42).
3. Foreign fitted graph, shuffled table, historical local and degree-matched null (43–46).
4. Two paths used only for the optimistic decision (47–48). Choose the best fixed action among the five constants, matching predecessor and positive-advantage test at any single width. Then choose the best of all 5⁴⁸ fixed tables at any single width by independently minimizing each cell's exact prices. Break ties by smaller width then earlier action. Reconstruct and independently reprice both winners. Preserve cost evidence for all widths. These paths can use future outcomes and never enter an agent.

## Decision and diagnostics

For each complete query take the cheapest of 0–42 and 47. Expand with 43 and 48 with free fallback. Divide the total savings over 144 visits by the original pooled loss plus 5,504 program bits and 51,200 steps at 1/65,536 bit per step per visit. Use exact fractions of the recorded prices. Only at an unrounded **2% or higher** may a C learner be registered and tested. Otherwise omit this family. This favorable search waives support, fitting, storage, extra operations and selection. It covers all fixed tables at a fixed width and the actual foreign mixture. It does not bound arbitrary adaptive graphs.

For feasible decisions select by least whole support loss with first ties, keeping that index through all query prefixes. Compare Base 0–42 against Full adding 43 and Null adding 44. Compare with previous 0–34, native seven and single paths. Repeat Base, Full and Null without the first six options. Report 25, 100 and 200-byte rates, disjoint windows against private online, positive-advantage test, nearest, historical local and degree-matched controls. Report per-home differences, paired seed and eight-panel descriptive 95% t intervals, leave-one-home sensitivity, duplicate paths, selected actions and structural changes, edge updates, storage and full measured cost. Exclude each residue of widths modulo eight in turn from both foreign and private online averaging with equal removal counts. For four fixed rounds fit on the first 2g fragments per foreign home. Report changes in tables, forecasts and average prefix losses. Keep every outcome. The history intervention shares queries across rounds. All results here are exploratory.
