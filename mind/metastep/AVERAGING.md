# Does averaging independently trained policies explain the apparent acceleration?

Post hoc question after seeing the [primary order table](results/ORDER.md). The chronological prefix metric improved by 0.001064, 0.001096 and 0.001366 bits per byte, but the all-order average gains shrank and only 20 of 2,520 orders sustained the pattern. Check whether retaining the component forecasts would work as well as averaging policies. This is an attribution on the spent queries. No new training, decisions on implementation, searches for a better order or changes to the original gate.

Use every registered order of four disjoint segment pairs. Each pair contributes two historical segments from each donor. Each round contains the pairs seen so far. Compare three quantities on exactly the same evidence and recipient data.

1. Parameter uses the original cumulative policy from the primary archive, including its one integer rounding after averaging the underlying learned vectors.
2. Draw is the expected cost if one of the component pair policies seen so far were chosen uniformly once for the whole query. Average their individual costs. No sampling.
3. Blend keeps all of those component policies and their independent private histories. Average their mixed wire forecasts with equal weights before disclosure, rounding ties up once. No posterior between policies. Each component still uses its own causal width mixture.

Use all 28 original pair trajectories per home without retraining. Verify every wire digest and prefix price. Price each distinct unordered collection of disjoint pairs once per home. Independently replay the forecasts and charges. Preserve aggregate prices only. Account for Blend's additional prediction work and storage. It is a diagnostic with unmatched inference costs.

Write loss of Parameter as Draw minus (Draw − Blend) minus (Blend − Parameter). Each adjacent gain is exactly the change in the quality of the included components plus the change in the benefit of combining forecasts plus the change in Parameter's advantage over Blend. Report this identity for the original order and the mean of all orders. Mean Draw must stay constant across rounds under uniform reordering. This is a symmetry identity, not independent replication.

Check chronological and all-order losses on the original prefix metric, full queries and final 100 bytes. Count positive nonshrinking orders for Parameter and Blend, and for their paired difference. Include home omission ranges and descriptive paired intervals. Report how many single-home omissions retain all chronological gains. Require lower final Parameter cost than Blend on all three metrics for the original and average order, including every single-home omission, to call a robust advantage beyond blending. Separately test the reverse. Neither result proves or excludes skill acquisition.
