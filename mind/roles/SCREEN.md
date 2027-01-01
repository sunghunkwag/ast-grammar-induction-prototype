# Can a rule for choosing predictive roles survive a change of domain?

Conduct this second study only if [phrase admission](../phrases/SCREEN.md) misses the predeclared threshold. The [fixed-lag donor comparison](../branching/results/SOURCES.md) favored local structures on every destination. The [retrieval study](../neighborhood/README.md) found some value in a shared metric. Here the recipient can reassign the positions in its representation. Donors teach which *ranks* to combine, conditional on the strength of evidence in the recipient. All lag identities and episodic counts stay private.

## Fixed setup

Use the original 16 paired G4 checkpoints and nine verified homes. Support is [8825,9025), query [9025,9225), with fresh private counts for every fragment. Limit historical data to the first eight independent 128-byte segments of each home. Use segment (seed−1) modulo eight from each of the other eight homes and all eight segments of the destination for the matched historical local control. The Python judge handles candidate paths externally. Keep the seven original columns in order, pooled 0,14,7,8, fresh 0,14 and neutral. Recheck all pooled outputs and state with the alternate packet schedule and seed 16 first support wake at byte 81. No access to development or sealed families.

## Roles and decisions

Partition each private fragment into successive 128-bit blocks, including a short final block. At boundary t, use earlier positions 0 through t−1. For each lag 1 to 64, use the past bit at that lag as x and the outcome as y. Missing older history is zero. Set its strength to the Pearson chi-square statistic for the 2 by 2 table, t × (t sum(xy) − sum(x) sum(y))² divided by sum(x)(t−sum(x))sum(y)(t−sum(y)). Use zero when the denominator vanishes. Sort by decreasing strength and smaller lag first for ties. Use the first six ranks. This statistic is a descriptive feature with no significance test.

A mask from 0 to 63 selects any subset, first rank at the least significant bit. On **each block** rebuild counts on all private earlier examples using the currently chosen lags. Within the block continue updating after each observation. A match requires equality of every selected bit. Forecast (ones + 1/2)/(visits + 1). The empty mask uses unconditional counts. A change of rank must never reuse a count for the previous lag at that rank. All paths use only earlier outcomes. Round the standalone predictor to the nearest wire code with ties up and clip to [1,65535]. For the delayed mixture, average that rounded code with native slot 14, rounding half a unit up.

Define 16 decision cells. Bin the largest strength by cut points 4, 16, 64 with equality in the higher bin. Cell = 4 × bin + 2 × indicator(second ≥ half the largest) + indicator(t ≥ 512). Use this formula even at zero. The action in a cell cannot affect its future occupancy or its future mask prices. Learn the best mask per cell by minimizing summed standalone prequential wire loss over all corresponding historical blocks. Use exact integer wire costs on the existing grid, lowest mask first on every tie including empty cells. Permute the 16 learned actions with PCG64(seed) as the shuffle control. A private adaptation control starts empty on this fragment and selects using only earlier *completed* blocks of the same cell, learning all 64 costs after each block.

## Controls and search

Alongside dynamic ranking run three counterfactual banks of exactly the same width, lookback and number of candidate forecasts. Refit the foreign table separately for each. Anchored fixes its lag order from the boundary at 128 through the end, using the same initial order as dynamic at zero. Absolute uses lags 1,2,4,8,16,32 throughout. Both use the dynamic decision cells, isolating the indexing of memory. Excluded removes all lags divisible by eight before ranking and recomputes its own cells. This checks the timing effect seen in [cycle](../cycle/README.md). No domain labels are available.

After the original seven, include the following groups in order, each standalone then mixed with delayed. Use the same wire rounding rule for every blend.

1. The three fixed suffixes 2,5,8 and the interpolated suffix through depth 24 from the phrase study.
2. Seven dynamic top-k contexts for k = 0 through 6, the private online rule, then the absolute and anchored foreign rules.
3. The dynamic foreign rule, shuffled rule, historical local rule, excluded rule and an unconditional foreign mask minimizing summed loss without cells.
4. Hindsight diagnostics only, separately optimize standalone and blended loss for one fixed mask on the whole fragment, one fixed mask per occupied cell, and one unrestricted mask per block. Price all selected paths independently. The third search can choose an action after seeing each block and provides an optimistic upper bound for any policy constrained to switch these masks only at boundaries and keep a single blending mode throughout. Do not use any retrospective action for a forward selection.

## One prospective decision

Reference is the best complete query path among the seven originals and groups 1 and 2. Expand only by the two hindsight **cell** optima with free fallback. Take the sum of savings across 144 visits divided by the original pooled raw loss plus 5,504 program bits and 51,200 steps at 1/65,536 bit per step per visit. Only a result at or above **2% before rounding** permits a new registered native implementation and matched development study. Otherwise omit the cell rule. The other diagnostic bounds have no decision power. Extra fitting, reindexing, storage and search work are waived in this optimistic gate and must be reported separately.

## Exploratory contrasts

Choose each forward path by least loss over all of the earlier 200-byte support, first tie wins, then fix that choice on the query. Full adds dynamic foreign to the reference and Null adds the shuffle instead. Repeat without native options or blends except neutral. Compare every group with dynamic foreign and absolute with anchored. Report paired seed and donor-panel intervals, home omission ranges, 25, 100 and 200-byte curves, duplicate paths, cell occupancy, changes to the top six positions, selection of multiples of eight and actual mask widths. Report standalone savings in disjoint 25, 75 and 100-byte windows against private, anchored, absolute and excluded. Repeat standalone dynamic foreign with the same query and growing history from the first 2g segments of every other home at rounds g = 1 to 4. Report rule and wire changes and adjacent differences of mean prefix rates. These within-home interventions cannot validate the transfer wall.
