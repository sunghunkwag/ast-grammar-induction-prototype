# Can experience teach a recipient to follow a repeated sequence across errors?

The [step scale study](../plasticity/SCREEN.md) found a small benefit over private adaptation. Its cumulative advantage reversed in round three. A fixed lag applies to every tick, even when the span of a repetition changes. Instead test a transferable estimate of when a **moving pointer** is reliable. Every address and symbol remains local. The external judge measures complete paths. No new native learner is authorized by this document alone.

## Inputs and disclosure

Use the original generation-four coupled states and paired seeds 1 through 16. Verify hashes. Use only the nine familiar homes with independent 200-byte recipients for support [6425,6625) and query [6625,6825). Preserve the pool packet columns 0,14,7,8 and fresh columns 0,14. Repeat the pooled trajectory with a different packet schedule and compare every packet and the final state. Verify the seed 16 first support restart at byte 81. Demonstrate suffix independence synthetically. No newcomer or exam.

At tick s greater than zero find the most recent j in [0,s) maximizing the common suffix length of the two histories strictly before j and s, capped at 64. Even length zero is legal. Save the lag s−j and length. At t, consult pointers born at s=t−a for ages a in [0,1,2,4,8,16,32,64], skipping s below one. Each pointer advances one position per tick, even through mismatches. It predicts the private bit at t minus its saved lag. Its past errors compare the last min(a,8) disclosed outcomes with bits at that lag. Count reliability by a 96-cell table. The index is 12 times the zero-based age index plus three times the birth length bin (0–3, 4–7, 8–15, 16–64) plus the number of past errors capped at two. Each eligible pointer contributes one trial, successful if its proposed bit equals the revealed bit, **after** its forecast. The same observations train all rules irrespective of the pointer selected.

## Estimation and controls

Use the first eight disjoint 128-byte segments of each home, resetting pointers for each segment. For seed i take panel (i−1) modulo eight from every other home, excluding the destination. This gives 1,024 training bytes and eight distinct source panels. A local historical diagnostic uses all eight destination segments. For each cell with H hits in N trials use p=(H+4)/(N+8). In the fresh recipient maintain additional local hits h and trials n, initially zero. Compare the following eight copy paths.

1. **Exact** uses the new pointer only with local reliability (h+4)/(n+8).
2. **Clean** considers all pointers with no errors over their checked past, with local reliability.
3. **Private** considers all pointers with local reliability.
4. **Fixed** uses the foreign p unchanged throughout the fragment.
5. **Adapt** uses (h+32p)/(n+32), with p from other homes.
6. **Shuffle** uses the same adaptation after applying PCG64(seed) permutation of 96 entries to p.
7. **Local** uses the same adaptation from historical destination p.
8. **Restart** uses adaptation from other homes but always reacquires the new pointer.

Choose the eligible pointer with largest reliability, youngest first on ties. Use max(0.5,reliability) as the probability that its proposed bit is correct. Without any pointer use 0.5. For each path score its standalone probability of one, then the arithmetic mixture giving that path weight 1/4, 1/2 or 3/4 with the pooled delayed column, then the same three weights with the fresh delayed column. Mix unrounded copy probability and decoded native wire probability. Apply the original 16-bit rounding once (nearest, ties up, clipped to [1,65535]). No copy decision affects the native worker.

## Single decision

The reference consists of six native columns in the order above, neutral half, and all 21 Exact, Clean and Private paths. Expand by the seven Adapt paths only. Compare the best whole-query trajectory before and after expansion, giving free fallback. Divide summed savings across all 144 visits by summed pool loss plus 5,504 program bits and 51,200 steps at 1/65,536 bit per step per query. Only at an unrounded **2% or more** proceed to a preregistered native implementation and the original matched 16-seed transfer wall. Otherwise omit this family. This generous opportunity test waives the additional code, memory, search and training costs and applies only to these trajectories.

Also compare equally sized expansion with Shuffle, individual groups, and standalone predictions. Freeze each forward choice on the preceding support by total 200-byte loss, first exact tie in listed order. Measure changed forecasts, age and mismatch use, prefixes 25, 100 and 200, paired seed and paired-panel uncertainty, omission sensitivity, work and duplicate paths. In a separate deterministic history diagnostic, fit foreign p from cumulative panels 0 through 2g−1 in each other home for rounds g=1 through 4. Use only the standalone Adapt path with identical query histories. Report changes in its mean across three prefix rates, omission ranges and comparisons to Private and Restart. This exploratory history check has no decision power. No outcome here establishes transfer to new families.
