# Why only a few phrase rules are distinct

This is a structural audit after seeing the [primary results](RESULTS.md). It does not alter any predictor. Let n denote earlier visits to the current prefix and m the number of those visits with the same previous phrase. On the first occurrence of either extension, all n earlier outcomes at this prefix were the opposite bit. Measured as probabilities of the new bit, the short and long estimates are

    p0 = 1 / (2(n+1))
    p1 = 2 p0 / (m+2)
    |p1 − p0| = m / (2(n+1)(m+2)) ≤ n / (2(n+1)(n+2)) ≤ 1/12

The last inequality follows from (n−1)(n−2) ≥ 0 for integer n. Binary complementation leaves the absolute gap unchanged. The high-disagreement threshold is 1/8. Cell 1 therefore cannot be reached.

All 32 masks accepting cell 0 insert every eligible extension at its first occurrence. Length and capacity limits cannot subsequently relax. Of the other masks, ignoring bit 1 leaves 16 choices. Four of these always admit at the second occurrence, making their higher bits irrelevant. That leaves at most **1 + 16 − 3 = 14** distinct behaviors.

The [offline check](../aliases.py) compared all historical cost vectors, recipient usage counters and standalone and blended digests within each predicted group. The structural groups contain 2, 32, 2, 2, 8, 2, 2, 2, 2, 2, 2, 2, 2, 2 nominal masks. The actual counts of distinct query paths in manifest order were 10, 10, 10, 9, 11, 9, 11, 11, 10. Exactly 32 masks matched immediate admission on every query. The highest-weight foreign rule matched no admission in **106 of 144** query visits.

Keeping one representative per structural group reproduced every retrospective minimum and all 1.919991 bits of saving. This establishes invariance of the fixed-mask search with the two mixtures held unchanged. Duplicate actions can still affect the weight of a mixture. The [history intervention](HISTORY.md) separately varies the initial mass assigned to identical historical loss profiles.
