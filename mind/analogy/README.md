# Can a rule for applying past changes transfer across domains?

**No additional savings across 144 home visits.** The rule found a useful set of possible values, then struggled to choose among them. A second problem was how much probability to reserve for a first appearance. Changing the set of teachers helped, but local experience still produced better predictions on average.

[Decision registered before scoring](SCREEN.md) · [All 216 paths](results/RESULTS.md) · [Reproduction and costs](REPRODUCE.md)

## What moved between domains

Suppose one private observation changed from 3 to 5. Given a current value of 8, adding the same difference suggests 10. Flipping the same bits suggests 14. Either value could be new. At each of 16 possible word widths, the experiment used up to 128 earlier changes and merged duplicate proposals. The learner received no information about the source format.

Eight other homes supplied a total of 1,024 earlier bytes. Each trained table estimates which kinds of proposals receive more hits than a private model would expect. Its inputs include the two operations, votes, familiarity, similarity to the earlier context and support from previous bits. Only the 3,488 bytes of factors cross domains. Each recipient generates its own candidates and prices every possible outcome before disclosure. Even an unproposed word retains positive probability.

The Python judge tested this rule alongside sandboxed C reference predictions. The [opportunity test](results/RESULTS.md) gave the foreign rule a free choice in hindsight between its own complete forecast and the best of 207 reference paths per visit. It won **0 of 144**. Choosing on the preceding 200 bytes also selected it zero times. Either way the measured additional saving was zero. The registered threshold for building a new native learner is 2% of the charge.

![Adaptation and four rounds of historical acquisition](results/curve.png)

## What failed during adaptation

Each entry below is the foreign rule's saving in raw bits per byte. A negative value means the control was cheaper. The last column gives a descriptive paired 95% t interval across eight historical panels for the last 100 bytes. The 16 seeds reuse the eight panels and all panels reuse the same nine questions.

| Control | First 25 | Next 75 | Last 100 | Last 100 interval |
| --- | ---: | ---: | ---: | ---: |
| Private base without adjustments | +0.02226 | +0.12357 | +0.07073 | [+0.06659, +0.07487] |
| Online from scratch | −0.05073 | −0.07109 | −0.13639 | [−0.14053, −0.13225] |
| Equal-volume local history | −0.24198 | −0.15315 | −0.16835 | [−0.17249, −0.16421] |
| Foreign rule without context matching | −0.01995 | −0.01745 | −0.00642 | [−0.01522, +0.00237] |

Local history and online fitting each won all 16 seed averages in every window. Adding more historical evidence in chronological pairs gave successive gains of **−0.00924, −0.00095 and +0.00030** bits per byte on mean prefix cost. Of [2,520 orders](results/ORDER.md), 2,160 improved from the first round to the last, 678 improved at every round and 56 had three positive gains that never shrank. The chronological order failed. Reordering the same observations cannot establish replication.

## What the rule learned

The [independent replay](results/FACTORS.md) held word width fixed using preceding observations. It split the cost of each complete word into the cost of predicting a first appearance or return, the cost of identifying the word given that event and a small wire rounding term. Contributions below divide by all complete bytes and average equally over panels and homes. They describe a different forecast from the primary mixture.

* **Proposing a set.** On first appearances, the two operations together hit more often than the private base expected by 16.87 percentage points. Using the latest value increased that excess by 4.22 points over using its predecessor. The home interval for the latter difference was [−3.99, +12.43]. Both directions survived all single-home omissions. These estimates remain uncertain across homes.
* **Picking a value.** Given a first appearance, predicting membership in the set saved 0.02429 bits per byte relative to the private base. Choosing the particular word inside the set cost 0.00105 more, with a savings interval of [−0.00574, +0.00365]. Every missed proposal shared one factor. It cancels when comparing two unproposed words. The [two-stage test](results/REACH.md) failed.
* **Allowing for novelty.** The 0.02324 gain in conditional identity was smaller than the 0.05864 cost of underpredicting first appearances. Including rounding, first appearances cost 0.03542 more bits per byte while returns saved 0.13925. Local fitting beat the foreign rule on both first-appearance identity and actual return cost.

A [certificate for fixed factors](results/CAPACITY.md) puts an upper bound of **0.779723%** on additional savings even if each query and width receives its own factors in [128, 32768] with hindsight. This assumes the registered private masses, cells and rounding tolerance. Changing the underlying model or updating its factors within a query lies outside that bound.

## Can source selection recover the loss?

The [exploratory follow-up](SOURCES.md) reused these questions. It priced all 255 nonempty subsets of the eight eligible teachers for every home. Each teacher supplied its full earlier 1,024 bytes, so subsets differed in historical volume. Selecting once on support and keeping that choice through query saved 0.05765 bits per byte over all teachers together, with a home interval of [+0.00888, +0.10643]. The selected subset still cost 0.09117 more than Local, with a cost difference interval of [−0.04654, +0.22888]. Even the best subset chosen after seeing each complete query cost 0.06530 more on average. All 2,295 fits together added zero savings over the original reference menu. [Full analysis and omissions](results/SOURCES.md)

The results support retiring these fixed transformation weights. They leave open whether a recipient can learn to combine pieces of earlier changes to predict a word outside its exact proposal set. The 2% gate kept the study on familiar homes. No newcomer training, compute-matched development test, retention test or sealed evaluation took place in this iteration.
