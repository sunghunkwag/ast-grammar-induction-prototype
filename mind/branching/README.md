# Does a conditional sequence of questions transfer?

**The best conditional trees saved 0.27037% of the charged cost against optimal fixed sets with native fallback.** This was 2,586.89 bits in 144 queries, or 1.57633% of raw pool loss. Even with the native options removed, the extra opportunity amounted to 0.97508% of the same denominator. The [2% rule](SCREEN.md) excludes this family from newcomer training.

At a branch the program inspects one previously observed bit. Its value determines which lag to inspect next, up to four questions. The alternatives consist of asking the same set of questions on every branch. Only the instructions are shared. Each new recipient must learn its own outcome frequencies from empty counts, with the forecast recorded before every outcome. The judge also measures the best structures available in hindsight, which cannot enter a learner.

## Where conditional search worked

For a tree fitted on 200 earlier destination bytes, searching ahead through all legal branches reduced query loss from 5.82691 bits per byte for greedy fitting to 5.76061. The destination's best fixed set learned on that support used 5.79997. When the same search used the other eight homes instead, the ordering reversed. The exact foreign tree needed **6.26187** bits per byte against **6.12010** for the foreign fixed set. Its excess was 0.42671% of charged cost, with an eight-panel interval of [0.18591, 0.66735] percent. It beat a lag permutation by 1.86431% but lost to the short local fit on all 16 seed means.

Offering the foreign tree alongside the previous forecasts and support fits changed **zero of 144** support-selected query trajectories. The support fits have an in-sample selection advantage. Removing them allowed the foreign tree to change three trajectories and increased cost by 0.00695%. There were 55 distinct foreign structures and 72 distinct foreign predictions when counted within destination across seeds. Across all 20 feasible query choices there were 48 duplicate entries within visits. Different search procedures can reach the same forecast.

## Why donor choice explains little of the gap

The [follow-up](SOURCES.md) was specified after seeing the primary results. Each destination received two menus of eight programs fitted on exactly the same donor segments. One menu trained each tree on a different mixture of all eight sources. The other fitted one tree per source. Selecting from the separate sources on prior support beat the mixed menu on six of nine destinations and saved 0.03532 bits per byte overall. The leave-one-home range was −0.01984 to +0.08994. This missed the predefined 0.10 threshold. The selected separate-source programs were worse in the first 25 bytes and better in each later window.

The earlier support found the best single donor in seven homes. Perfect hindsight selection from those donors could save only 0.01650 more bits per byte. **Even the cheapest donor still lost on all nine homes** to a tree trained on 1,024 bytes of the destination, by 0.39027 bits per byte on average. A newcomer would lack those historical destination bytes. The result limits how much choosing a better source can do within this menu. It leaves open whether a recipient can learn to build a useful representation faster.

![Cost of choosing the wrong donor and cost remaining after perfect choice](results/donors.png)

## More history changed the programs

Over three transitions the accumulated foreign trees changed on five, eight and five of the nine destinations. Corresponding prediction differences affected 1,942, 2,231 and 1,221 ticks out of 14,400. The three-prefix mean savings were +0.002706, −0.006968 and +0.004907 bits per byte. Every omission range crossed zero. These are single deterministic histories with growing historical work. The 16 matched native seeds reuse eight source panels. No independent claim about new domains follows.

## Accounting

The judge examined 2,517 lag subsets and 34,113 assignment states per fit. It computed 258,062,976 stop forecasts on 72 training segments and 18 recipient fragments. Across 135 fits it evaluated 339,795 fixed sets and 8,836,560 splits for each of exact and greedy search. The judge repriced 6,912,000 forecasts plus 57,600 cumulative history forecasts. The screen used 44,369,664 native steps, 286.82 CPU seconds and 114.42 elapsed seconds. One archived program occupies 15 bytes of lag indices with zero denoting a stop. Its private counts, search, training and the extra program were free in the gate. See the [cost and reproduction guide](../renewal/REPRODUCE.md) for replay work and caveats.

[All tables](results/RESULTS.md) · [Source comparison](results/SOURCES.md) · [Receipt](results/summary.json) · [Archive](results/paths.npz) · [Chronological audit](results/chronology.json)
