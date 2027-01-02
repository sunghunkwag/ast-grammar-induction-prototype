# Can the timing of first appearances and returns transfer?

Register on ce6491e before implementing or measuring. In the [rank study](../copula/results/WARM.md), the recipient's own frequency history accounted for most of the benefit of earlier observations. Instead of predicting transitions between numerical ranks, transfer a law for events in a private dictionary. A value can be entirely different in two streams and still follow the same pattern of recurrence. A separate private model predicts the bits within each event. A key failure mode is that portable event probabilities may be too weak to compensate for poor predictions within events.

## Decision and samples

Keep all nine familiar homes and the original 16 paired generation-four seeds. Use support [14425,14625) and query [14625,14825) in logical bytes. For weather use the already [reserved continuation](../worlds/CONTINUATION.md) from 2016–2025 at [2800,3000) and [3000,3200), stream SHA-256 ea27aa5e5df757354d4d85eb68ea3ae575245ca52568a30b7a09c3355b5098c3. Report sensitivity to omitting weather. Verify digests. Fit only on the first 1,024 original bytes per home, in eight separate 128-byte fragments with independent starts. Seed i pools segment (i−1) modulo eight from each other home. Local uses all eight segments of the destination. Train and score from unlabelled raw bits alone. Preserve the [sandbox and independent pricing](../copula/SCREEN.md), matching native packet schedules and the 81-byte restart. Reset all private states per fragment. No newcomers or sealed tests.

Only the single historical foreign forecast added to Base decides eligibility. Sum the savings with free fallback to the cheapest Base path on each whole query. Require at least 2% of pooled raw query loss plus 144 × (5,504 + 51,200 / 65,536) bits, using the unrounded comparison. Otherwise omit this family. This optimistic calculation waives support, search, fitting, additional inference, selection and storage. Count work and measure costs separately. No diagnostic or alternative order can qualify. Preserve all development and exam requirements.

## Private state and event tree

Read nonoverlapping groups of w bits from tick zero for w = 2 through 17, high bit first. Each width retains counts and last occurrence of every distinct complete value, the most recent value, per-position flip counts over adjacent groups and the last eight first-appearance flags. There are at most 800 prior groups. Freeze these quantities when a group begins. Group index t starts at zero. Partition all possible values before disclosure into five disjoint leaves in this order.

0. Never observed.
1. Last observed at t−1.
2. Last observed two to four groups ago.
3. Last observed at least five groups ago and seen at least twice.
4. Last observed at least five groups ago and seen once.

Four binary nodes choose the left branch versus the right branch. Node 0 chooses novel versus all returns. Node 1 chooses recent (1,2) versus older (3,4) among returns. Node 2 chooses 1 versus 2. Node 3 chooses 3 versus 4. Force the only possible branch wherever its sibling is empty. With both branches empty assign zero to both children. Use only actual decisions with both branches possible on the observed route when updating counts. In particular the empty dictionary forces novelty and full occupancy forces a return. Exclude incomplete groups from updates.

Index each width's node probabilities by context 8b + 2e + f. For the number of first appearances among the last eight groups use b = 0,1,2,3 for 0, 1, 2–3, 4–8. Let e be the preceding group's event (0,1,2,3 for novel, immediate, other recent, older, default 0 at start). Set f to one when at least half of the distinct observed values have appeared at least twice and the dictionary is nonempty. Otherwise use zero.

## Private distribution within events

Start with one token for each of the 2ʷ possible words plus 2²⁰ additional tokens at the root. Distribute only the additional tokens recursively. At position j with m completed adjacent transitions and c changes at j, set a = 2c+1 if the previous value has bit zero at j and a = 2(m−c)+1 otherwise. Use zeros as the missing predecessor. Of R extra tokens reaching any prefix send round-half-up(Ra/(2m+2)) to its one child and the rest to zero. This private bitwise estimate of change supplies positive integer weights for every word.

Normalize those weights separately inside each nonempty event. For a candidate prefix its mass equals the sum over leaves of event probability times the fraction of that leaf's tokens matching the prefix. Use binary64 in leaf order, multiply by integer matching mass before dividing by the leaf total. For each bit compute masses for the zero and one completions. Divide the one mass by the sum, multiply by 65,536, round half up and clip to codes 1–65,535. Price every partial group. Combine all 16 member wire paths via interleave.mix.mixture with equal prior and updates solely from earlier prices. Update the dictionary only after the last bit is revealed.

## Fitting and controls

For each width, context and node collect left and right counts L,R on eligible decisions. Use the smoothed binary likelihood estimate (L+s)/(L+R+2s) with s equal to the number of included fragments divided by eight. Store the nearest integer multiple of 1/256, ties upward, clipped to 1–255. Only these 2,048 bytes of branch probabilities travel. Online updates from zero at the destination with s = 1. At width eight alone there are 128 potential binary parameters. On a path with 190 genuine decisions, moving probability from 1/2 to 255/256 permits more than 180 bits of likelihood change, compared with roughly 133 bits needed per visit in the prior study. This is a scale check. Occupancy, private competitors and Base could sharply restrict the attainable savings.

Keep all 157 earlier causal paths. Add these ten, at indices 157–166.

* Prefix uses the private token distribution directly with no event conditioning.
* Online and Local use the event model with private online counts and equal-volume historical local counts respectively.
* Recency uses fixed left probabilities (1/2, 3/4, 3/4, 1/2), subject to the same forced branches.
* Novelty uses the historical foreign fit. Shuffle applies one NumPy PCG64(seed) permutation of the 32 context rows to that fit across all widths and nodes.
* Private novelty substitutes Online at node 0 only. Private returns substitutes Online at nodes 1–3 only.
* Flat uses the historical foreign fit with one token per value and no additional tokens. Fair uses 1/2 at every available split with the ordinary private distribution.

Base is 0–160. Full adds 161. Null adds 162. Repeat excluding 0–5. Also report Previous 0–156 and Native 0–6. Choose forward trajectories on the entire preceding support, lowest-index tie breaking. Report path changes, aliases, all individual costs and prefixes at 25, 100 and 200 bytes, disjoint windows, paired 95% descriptive intervals over seeds and eight distinct source panels and every single destination omission.

Use the [registered acquisition criteria](../merging/ORDER.md) on all 127 nonempty even subsets, 2,520 ordered pair schedules and original chronology. Each round adds two fragments from every donor. Require chronological positive nonshrinking gains and order robustness, plus positive final late advantage over Prefix, Online and Local including each omission. Report most recent pair, first pair and growing-volume controls. The latter set s = 1 in all four rounds.

## Failure analysis

Verify small alphabets exhaustively, forced branches, no suffix dependence, correct fit scope and causal restart. Independently replay all eight foreign fits and the last pooled fit on every query, copying state after bit 648. Separately measure costs on first appearances and returns at the width chosen on support by the foreign fit, lowest width breaking ties. Compare against Online, Local, Prefix and both substitutions at the same width. Use complete groups only, charge the full code of each group and report coverage. This decomposition has no role in selecting forecasts for the main comparison.

Compute a separate optimistic ceiling with perfect knowledge of which of the five leaves contains each observed group. Keep the private distribution within each leaf and include the final partial observation. The best possible ideal group mass is the largest fraction of a leaf's tokens matching the observed bits. Allow a different width on each whole query and the original fallback. Also allow one wire unit at each rounding stage using the [previous inequalities](../copula/results/WIRE.md). Compare with perfect knowledge of novelty alone under unchanged foreign return probabilities. These post-disclosure calculations cannot teach the learner or alter the gate.
