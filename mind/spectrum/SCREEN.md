# Can donors teach how the populations of frequency classes evolve?

Register from fdf8a25. On first links to familiar values, [predicting the earlier count](../links/results/FACTORS.md) explained more than half the gap against local history. Test an adaptive correction for the population of values seen exactly r times and the recent net flow into that class. A static graph mixture cannot assign separate probabilities to all these classes.

## Visits and decision

Keep the [previous protocol](../links/SCREEN.md) with all nine homes and all 16 paired generation-four seeds. Support [15225,15425) and query [15425,15625) in logical bytes. Weather alone maps to [3600,3800) and [3800,4000) of the [2016–2025 continuation](../worlds/CONTINUATION.md), stream SHA-256 ea27aa5e5df757354d4d85eb68ea3ae575245ca52568a30b7a09c3355b5098c3. Check provenance and report exclusion of weather. Training uses only the first 1,024 original bytes per home split into eight independent 128-byte segments. For seed i train on segment (i−1) modulo eight of every other home. Local trains on all eight segments of the destination. Each fragment starts empty. No newcomers or sealed exams.

Add only Spectrum to Base, the cheapest whole-query path among columns 0–182, with free fallback in each of 144 visits. Require at least 2% savings against the original charge of pooled raw loss plus 144 × (5,504 + 51,200 / 65,536) bits, compared without rounding. Omit the family below threshold. This optimistic screen waives training, extra storage, inference, support, selection and search. Report those costs separately. Preserve the sandboxed C schedules and independent Python judge, 81-byte wake and all future gates. No diagnostic changes eligibility.

## Private prediction

Read nonoverlapping groups aligned at bit zero in widths 2 through 17, high bit first. Freeze the following quantities at each group start after t complete groups. A word y has previous count r. N(r,t) counts all words with count r, including never seen words by subtraction from 2^width. Each disclosure moves one word from r to r+1. The cell number equals 27b + 9p + 3s + l.

* b bins r into 0, 1, 2–3, 4–7, 8–15, 16 or more, indexed from zero.
* p bins the population of this occupied class into 1, 2–4, 5 or more, indexed from zero.
* s and l are the signs of N(r,t) minus N(r,max(0,t−h)), plus one, with h = 8 and 32 respectively. The initial population includes every value at count zero. Empty classes receive no mass.

Use integer word mass A(y) = B(y) + 4,096 × (r + 4D(y)), where B is the exact [private bit tree](../links/SCREEN.md#private-graph-and-five-proposals) including one token per word, and D counts earlier transitions from the last word to y, zero for missing history. Multiply each word mass by its cell's learned positive factor. At each tick sum compatible masses by next bit, multiply the fraction for one by 65,536, round half up exactly and clip to 1–65,535. Partial words are priced. Update counts, transitions, population and the private bit tree only after complete disclosure. Mix the 16 wire paths by interleave.mix.mixture using only past losses. No raw identities cross homes.

## Historical fit

For each complete group record a hit at the observed word's prior cell. For each occupied count r allocate a share of 4,096 exposure units proportional to the sum of A over that class by largest remainder, smaller r winning ties. Add the allocations within cells. No hit or exposure on an incomplete tail. For each width and cell fit a smoothed Poisson rate ratio of hits to expected hits under A. If H and E are total hits and integer exposure and v is the number of included historical segments divided by eight, use

    clamp(round_half_up(2048 × 4096 × (H + 2v) / (E + 8192v)), 128, 32768).

Transfer only the 16 × 162 uint16 factors (5,184 bytes). Private online fitting starts empty and uses the same rule on earlier completed groups with v = 1. No schedule or domain identifiers. A fragment has at most 800 earlier words per width, at most 799 edges and at most 41 occupied classes. A history of 33 population snapshots suffices. Use implicit unseen mass, bounded integer sums and fixed fits. At most 140 historical fits per recipient including acquisition and volume controls. A single correction can change relative odds by 256, leaving more than 132 bits of possible improvement in principle over 200 eight-bit groups. This does not predict the actual gain against Base.

## Controls, acquisition and diagnosis

Keep all 179 earlier paths. Append twelve columns in this order.

1. Empirical assigns total class mass rN(r,t) when r is positive and one to the unseen class if present. Distribute uniformly within classes.
2. Online, Local and Neutral use the online, historical local and constant 2,048 factors.
3. Spectrum uses the historical foreign fit. Shuffle applies the same PCG64(seed) permutation of nine movement codes 3s+l to each b,p and width at prediction.
4. No movement, No population and No long each pool the foreign hit and exposure counts across the removed axes before smoothing once, broadcasting the result. Remove both s and l, only p, or only l respectively.
5. No direct sets D to zero. No bits spreads the entire B mass uniformly over all words. Each keeps the original factors.
6. Smoothed Good–Turing assigns mass (r+1)(N(r+1,t)+1) to each occupied class including unseen and distributes uniformly inside it. For both uniform controls sum exact class fractions before wire rounding.

Base includes the first four additions. Full adds Spectrum, Null adds Shuffle. Repeat excluding 0–5. Keep Previous 0–178 and Native 0–6. Select forward paths only on whole support with lowest index winning ties. Report all prefixes at 25, 100 and 200 bytes, disjoint windows, paired descriptive intervals over seeds and eight historical panels, path changes, duplicates and every destination omission. Require positive late savings over Online, Local, Neutral and No movement including every omission. Preserve the [chronological and acquisition rules](../merging/ORDER.md) over 127 even nonempty subsets and 2,520 acquisition orders. Compare accumulating with retaining only the first or latest pair. Include four growing-volume controls using v = 1. No alternative order can qualify.

Check exact small alphabets, population and token conservation, label invariance of the count features, isolation of earlier evidence, changed suffixes, reset and restart. Independently replay the eight historical fits and final round, checking width paths, mixtures and copied state at bit 648. For each home and panel choose the lowest-loss Spectrum width on support, smallest width winning ties. Decompose complete query losses into count and identity given count, before rounding, against Online, Local, Neutral and all removals. Record the wire remainder. Require positive count savings against No movement and Online over the full query and after byte 25, including every omission. Assign complete groups by final bit.

Bound the opportunity from perfect selection of the true count class at each group, retaining A within the class. Also allow only perfect unseen status with A within each side. On the tail take the best compatible conditional probability. For each bound give free whole-query width choice and fallback, report ideal and conservative wire limits using the [shifted group inequality](../copula/results/WIRE.md) and one-unit posterior tolerance checked on replay. These controls use answer access only for diagnosis.
