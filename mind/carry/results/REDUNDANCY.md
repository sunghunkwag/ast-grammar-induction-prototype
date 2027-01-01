# Structural equivalence of carry programs

The [registered check](../REDUNDANCY.md) compares every ordered pair of truth tables. Start in joint state (0,0). At each position take the union of next states over the four possible inputs shared by both programs. A pair passes when its reachable states always have a constant XOR within each position. The constant can vary across positions. This is a sufficient test because the symmetric count prior and inversion cancel any consistent complementation. The test allows more input sequences than some actual streams can produce.

The joint partition across all 32 widths has **225 classes among 256 programs**. All 32 pair relations passed the transitivity check. Their intersection equals the width-33 relation because each wider test retains every earlier position. This comparison holds width fixed within a pair.

Keeping one representative per class and width left **6,976 of 8,192** fixed candidates and **318 of 576** restricted candidates. Each restricted representative is the smallest permitted program in its class. All four optimum identities and prices were unchanged on each of 18 support and query fragments. The [primary gate](RESULTS.md), priors and online mixtures retain their original definitions.

## Structural classes and observed prices

Classes and control classes count equivalence groups from the state test. Profiles count distinct vectors of exact loss totals over all 18 fragments. The last two columns count distinct losses within a single fragment. All price counts include the full bank. Every structural class passed the exact price check. Equal whole-path prices alone cannot establish equal predictions.

| Width | Classes | Control classes | Profiles | Min distinct | Max distinct |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 8 | 8 | 8 | 8 | 8 |
| 3 | 218 | 10 | 218 | 210 | 218 |
| 4 | 225 | 10 | 225 | 203 | 225 |
| 5 | 225 | 10 | 225 | 221 | 225 |
| 6 | 225 | 10 | 225 | 217 | 225 |
| 7 | 225 | 10 | 225 | 181 | 225 |
| 8 | 225 | 10 | 225 | 41 | 225 |
| 9 | 225 | 10 | 225 | 163 | 225 |
| 10 | 225 | 10 | 225 | 207 | 225 |
| 11 | 225 | 10 | 225 | 225 | 225 |
| 12 | 225 | 10 | 225 | 215 | 225 |
| 13 | 225 | 10 | 225 | 225 | 225 |
| 14 | 225 | 10 | 225 | 225 | 225 |
| 15 | 225 | 10 | 225 | 225 | 225 |
| 16 | 225 | 10 | 225 | 169 | 225 |
| 17 | 225 | 10 | 225 | 225 | 225 |
| 18 | 225 | 10 | 225 | 225 | 225 |
| 19 | 225 | 10 | 225 | 225 | 225 |
| 20 | 225 | 10 | 225 | 213 | 225 |
| 21 | 225 | 10 | 225 | 225 | 225 |
| 22 | 225 | 10 | 225 | 221 | 225 |
| 23 | 225 | 10 | 225 | 198 | 225 |
| 24 | 225 | 10 | 225 | 48 | 225 |
| 25 | 225 | 10 | 225 | 177 | 225 |
| 26 | 225 | 10 | 225 | 223 | 225 |
| 27 | 225 | 10 | 225 | 225 | 225 |
| 28 | 225 | 10 | 225 | 214 | 225 |
| 29 | 225 | 10 | 225 | 225 | 225 |
| 30 | 225 | 10 | 225 | 225 | 225 |
| 31 | 225 | 10 | 225 | 225 | 225 |
| 32 | 225 | 10 | 225 | 165 | 225 |
| 33 | 225 | 10 | 225 | 217 | 225 |

## After averaging over widths

Every member of a joint class had the same exact price on each recipient fragment and each training segment of both layouts. The table distinguishes program identities that happen to share an observed price profile from the joint equivalences guaranteed above.

| Bank | Fragments | Profiles | Min distinct | Max distinct |
| --- | ---: | ---: | ---: | ---: |
| Regular recipients | 18 | 225 | 225 | 225 |
| Regular training | 72 | 225 | 225 | 225 |
| Displaced training | 72 | 225 | 225 | 225 |

[Verification code](../redundancy.py) · [Synthetic chronological tests](../../tests/test_carry_redundancy.py) · [Archive](paths.npz)
