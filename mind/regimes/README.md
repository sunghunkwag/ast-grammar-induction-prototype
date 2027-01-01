# Dormant profiles help prediction. Can another domain teach when to use them?

**Access to private memory helped, but a recipient learning on its own did better than the transferred rule.** The [registered search](SCREEN.md) tested 256 read rules on nine familiar homes. Even choosing the cheapest rule after seeing each full query improved **0 of 144** paired comparisons against the complete reference. Earlier support never selected the transferred addition. The gate was 0% of charged cost against the required 2%. We omit this family from native development.

![Historical loss rises slightly in chronological order, with direct reads helping against denial while trailing private adaptation](results/curve.png)

## What was trained?

At each candidate spacing the recipient models changes in successive groups of bits. It keeps one active profile and up to two dormant profiles of how often each position changes. A dormant profile can win the current group, then become active again. Access decisions use the profile's previous fit, time since activation and sample size. Training on earlier observations from eight other homes selects one eight-bit rule. All profile contents stay private. Permission affects prediction while unrestricted assignments determine how the archive is written.

The paired screen uses one 128-byte segment per donor and compares with 1,024 bytes of local training. Each of eight historical panels appears under two of the 16 sandbox seeds. The [full comparison](results/RESULTS.md) includes a fresh local worker, a recipient with no dormant storage, restarts, missing features, swapped identities, shuffled rules and a private online mixture. Savings below are raw bits per byte. Positive values favor the transferred rule.

| Compared with | First 25 | Next 75 | Last 100 | Last 100 panel 95% |
| --- | ---: | ---: | ---: | ---: |
| Deny both reads, keep the archive | +0.15281 | +0.36378 | +0.32470 | [+0.31745, +0.33194] |
| No dormant archive | +0.15308 | +0.39268 | +0.25965 | [+0.25240, +0.26689] |
| Always allow both | −0.00298 | −0.02011 | −0.00699 | [−0.01424, +0.00025] |
| Matched historical local training | +0.00798 | −0.06598 | +0.04500 | [+0.03775, +0.05225] |
| Private online adaptation | −0.02405 | −0.06375 | −0.02714 | [−0.03439, −0.01989] |

**The choice of control matters.** All 16 seed means beat local historical fitting in the last window. Over all 200 bytes the transferred rule cost 5.51245 bits per byte, local fitting 5.51121 and private adaptation 5.47197. Private adaptation won all 16 seed means in all three windows. The intervals describe variation over the same familiar destinations. They do not establish performance on independent domains.

## What did memory contribute?

The [controlled replay](results/CARRYOVER.md) rebuilt 14,776 reactivations across overlapping spacings on nine queries. One copy kept a profile's old counts when it returned. Another cleared the returning profile after predicting that group and before learning from it. Both had identical assignment decisions and access cells. In the last 100 bytes, access with counts retained saved 0.32470 bits per byte versus denial. Keeping counts when reads were denied saved 0.10768. Their combined gain over disabling both was 0.43238. The effect of allowing reads was 0.24464 larger with the old counts retained, with descriptive panel interval [+0.22924, +0.26003].

All four effects passed the [secondary criteria](CARRYOVER.md). They were uneven. In a [post hoc sensitivity over all 36 pair omissions](results/OMISSIONS.md), excluding EEG and microscopy reduced the combined saving to 0.04921 and reversed the counts-only effect to −0.03150. This diagnostic measures reuse within a familiar query with the writer held fixed. It cannot establish lifelong retention or an advantage from transferred knowledge.

## What limited progress?

* **Timing.** Even allowing the analyst to pick any of four read options for every group after seeing its answers gave a [ceiling of 0.453644%](results/BOUND.md), at most 0.512407% after any single omission. This calculation covers the fixed archive, once-per-group decisions and Bayesian width mixing with the specified rounding tolerance. A different writer could produce different profiles.
* **Accumulation.** Four chronological fits added 256 bytes per donor per round. Mean prefix savings were −0.000840, zero and −0.000464 bits per byte. Across [all orders](results/ORDER.md) 1,980 of 2,520 improved the endpoint, but only 23 had three positive nonshrinking gains. The average gains shrank from 0.00910 through 0.00698 to 0.00498. All orders reused the same observations.
* **Scope.** Weather used the second reserved pair of the 2016–2025 continuation. Omitting weather left primary opportunity at zero. No newcomer or sealed family was opened. The registered gate did not authorize native training, matched-compute development, forgetting tests or independent confirmation.

[Reproduction and costs](REPRODUCE.md) · [Research ledger](../CONTINUE_RESEARCH.md)
