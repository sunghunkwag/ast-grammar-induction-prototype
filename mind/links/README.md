# Can a rule learned elsewhere predict new links between familiar values?

**The foreign graph rule helped for 25 bytes against a learner starting from scratch. By the last 100 bytes the private learner led in all 16 seed means.** Giving the graph rule free fallback never improved on the strongest available whole-query comparison in 144 visits. Earlier support also selected it zero times. At **0%** additional charged savings, this family missed the [2% gate](SCREEN.md). No new native learner, newcomer trial or sealed test qualified.

![Four rounds of graph learning and paired adaptation differences](results/curve.png)

## What the donor teaches

The [preceding study](../novelty/README.md) traced much of the loss to returning values. Here each recipient builds a private directed graph at every width from 2 through 17 bits. A vertex represents a completed value and an edge records an observed transition. If two vertices have led to the same successor, perhaps they also share other successors. A peer vote predicts a value by this rule. Four more proposals use changes in individual bits, frequency, direct transitions and reverse transitions.

The [historical fit](../judge/links.py) learns how to weight the five proposals in 16 contexts per width. Only the weights can transfer. Each candidate forecasts using earlier observations, and the external judge scores each bit before updating the private history. The foreign fit receives one earlier 128-byte segment from each of eight other domains. The historical local control receives eight such segments from the destination. Private online fitting begins empty. Every recipient starts a fresh graph for each fragment.

The [screen](results/RESULTS.md) compares 179 paths, retaining 167 earlier paths. Base also includes a smoothed direct graph, online and local fits and a uniform mixture. The optimistic calculation chooses the cheapest Base path after seeing each query and asks how much adding the foreign fit saves. A separate forward comparison locks each selection on preceding support. This exploratory screen waives extra search, inference and storage costs. It cannot establish equal-compute transfer.

## The early advantage disappeared

Positive entries mean fewer raw bits per byte for the foreign fit. The descriptive 95% intervals use eight paired historical panels. Seeds eight apart share a panel and all panels reuse the nine destinations. These are familiar homes, with no unseen families in the comparison.

| Alternative | First 25 | Next 75 | Last 100 | Last 100 interval |
| --- | ---: | ---: | ---: | ---: |
| Smoothed direct transitions | +0.342540 | +0.396210 | +0.263668 | [+0.25785, +0.26948] |
| Private online graph | +0.053997 | −0.054776 | −0.148197 | [−0.15401, −0.14238] |
| Historical local graph | −0.133702 | −0.137145 | −0.224962 | [−0.23078, −0.21915] |
| Graph with rewired endpoints | +0.121066 | +0.332813 | +0.261073 | [+0.24179, +0.28036] |
| Peer votes replaced by frequency | +0.010678 | −0.005848 | −0.013778 | [−0.01541, −0.01215] |

The early saving against online learning was 0.053997 bits per byte with interval [+0.04371, +0.06429]. Local history won all three windows. Excluding weather left the early online advantage and late deficit intact.

## Which predictions failed?

[Independent replay](results/EVENTS.md) used the width chosen by the foreign rule on earlier support for all alternatives. On complete words, the foreign rule saved 0.023381 bits per byte against online fitting on first appearances. It lost 0.113931 when a known value followed a predecessor it had never followed before and 0.019714 on repeated links. All three contributions use the same denominator. Rounding the components separately changes their sum slightly.

The new links accounted for more than the entire net deficit. Of 4,208 such cases across panels, peer votes existed in 1,920 and varied among equally frequent alternatives in 1,016. Replacing the peer channel with frequency cost only 0.000172 bits per complete byte on new links, with interval [−0.000544, +0.000887]. Rewiring the graph cost 0.044264 but also changed direct and reverse votes. The [matched assignment test](results/IDENTITY.md) found that averaging peer votes within each frequency class **saved** 0.004505 bits per complete byte over the original assignment.

A [post hoc decomposition](results/FACTORS.md) asked whether the main loss on a first link came from predicting the event itself. It did against online fitting, but the largest loss against the historical local fit came from predicting **how often the next value had appeared**. This distinction survived every single-home omission. Positive values in this table mean extra cost for the foreign fit.

| First-link contribution | Against online | Against local |
| --- | ---: | ---: |
| Event class | +0.068385 | +0.025253 |
| Earlier count given class | +0.043589 | +0.051399 |
| Value given class and count | +0.001956 | +0.012828 |
| Wire rounding | +0.000002 | +0.000002 |

The analysis held histories fixed and decomposed existing losses. It gives no causal way to know the next class or frequency. The same words recur in multiple panels. The trials cannot be treated as independent.

## What more history and better weights could buy

Four chronological rounds improved the equal-weight mean of the three prefix rates by +0.000881, +0.000592 and +0.001275 bits per byte. The second gain shrank. Among [2,520 schedules](results/ORDER.md), 1,890 improved the endpoint and only 36 sustained all three positive, nonshrinking gains. Retaining all history saved 0.002228 on average over retaining only the latest pair. That measures the value of prior observations on the same queries. Retention of earlier capabilities remains untested. With eight times the local training volume, round four still cost 0.220082 more per byte than Local in the final window.

The [likelihood bound](results/CAPACITY.md) allowed a separate hindsight fit at every width, context and destination. Even that relaxed fixed model could add at most **0.134098%** ideal savings, or **0.738235%** allowing for rounding under the checked one-unit tolerance. The maximum wire ceiling after dropping a home was 0.828604% to six decimals. Selecting a proposal separately after seeing every word raised the ideal ceiling to 2.070582%. That choice leaks the outcome. A causal rule with different private state would need a fresh test.

[Reproduction and compute](REPRODUCE.md) · [All costs](results/RESULTS.md) · [Research ledger](../CONTINUE_RESEARCH.md)
