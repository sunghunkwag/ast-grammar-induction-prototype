# Does the reader recover from a known shift?

Register this diagnostic after freezing the [opportunity study](SCREEN.md) and before inspecting its outcomes. If Align loses on natural sequences, a controlled intervention can separate failure to handle shifts from a poor match between the task and this mechanism. This question has no effect on eligibility. It uses only modified copies of historical observations. No new fitting or natural query data.

## Construction

Use the four cumulative fits per excluded home, each trained on the other eight homes. Divide that excluded home's first 1,024 historical bytes into 128 consecutive 64-bit pieces. In a private copy of each piece b replace bits [48,64) with b[12,28). This establishes a perfect lag-36 match for the initialization. Create five alternative 16-bit continuations. All begin with b[28,32). The remaining twelve bits are

* unchanged, b[32,44)
* one or three inserted bits, b[0,k) followed by b[32,44−k)
* one or three skipped bits, b[32+k,44+k).

There are 1,152 paired prefixes and 5,760 continuations including every constant and ambiguous case. Equal-weight the four shifts. Never supply a lag, treatment, copied-bit label, piece index or domain to the filter. Recompute the context using the observations revealed so far, and reset the state at tick 64. Because all reads and contexts use only the preceding 64 bits and the posterior resets every 16 ticks, batching cases in multiples of 80 bits is permissible. Verify this against isolated cases. Check every prediction with independent replay.

## Fixed questions

Compare four rounds of Align against Rigid and Fixed. At round four additionally compare Single, Short, Shuffle and Teacher. Score bits 5–16 of the continuation as raw bits saved per observed bit. Report early response (bits 5–8) and later recovery (9–16), separately for all five treatments and the average over four shifts. Verify identical pre-intervention codes on bits 1–4. Report descriptive paired 95% Student intervals over the nine destination means, every single-home omission range and aggregate counts of changed continuations. Each home has equal weight. Count tied outcomes. Keep integer loss units as in the training prices and report work separately.

Call the response shift-specific only if final savings against Rigid are positive on the four shifts overall, and greater there than on unchanged copies, in the full comparison and every single-home omission. Require separate positive savings on inserted and skipped cases averaged over the two lengths under the same checks. For evidence that experience helps this response, also require lower cost than Fixed on the four shifts and three positive nonshrinking improvements of shifted loss in the original chronology under every omission. Report the cost of gaps on unchanged copies regardless of direction. These constructed repetitions intentionally favor exact copying. A pass tests sensitivity to known shifts only. It cannot establish natural transfer, independent replication or a development pass.
