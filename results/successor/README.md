# Do better editors produce better successors?

**No sustained advantage emerged.** Editors changed their own code, taught new editors and sometimes found higher-scoring policies. Additional generations raised the score used for selection while performance on unfamiliar scenarios fell. A separate test found a concrete limitation of single-coefficient mutation. Changing several coefficients together escaped that limitation, but the fixed writers benefited too.

[Reproduction guide](../../weng_hl/SUCCESSORS.md) · [Editor implementation](../../weng_hl/successor.py) · [First confirmation](confirmation.json) · [Second evaluation](audit-joint.json)

## Experiment 1 · Transfer after successive edits

Train on one source and test on each of the other two. The original training rows supply every proposal, validation exercise and rehearsal. The [development run](development.json) used previously studied scenarios. The [first confirmation bank](bank) used 192 new Go games, 576 new Unitree simulations and 192 public GNU C and C++ headers in place of Python files. Only the two frozen procedures being compared and the scenario schedule determine their scores. Each policy can observe the reward of its last action. No target training occurs.

The table shows average utility across six directions, each with 32 training seeds and 64 probes per seed. Compare against the last column to isolate recursive editing. The fixed writer has the same search budget and can improve the target editor too. Direct and nested studies change the founding writer. The inherited studies change the writer throughout.

| Variant | First | Second | Third | Fixed writer, third | Third vs fixed writer |
| --- | ---: | ---: | ---: | ---: | ---: |
| Teach a novice | .658433 | .659017 | .658649 | .658706 | −.000057 |
| Select for teaching ability | .658595 | .658934 | .658571 | .658582 | −.000011 |
| Inherit the editor | .658433 | .658526 | .658872 | .658609 | +.000263 |
| Also inherit evidence about edits | .658904 | .658303 | .658226 | .658668 | −.000442 |
| Check that policy before deployment | .659909 | .659908 | .659556 | .659907 | −.000351 |
| Persistent policy at generations 4, 8, 12 | .659527 | .659053 | .658867 | .658997 | −.000130 |

The original greedy rule scored .640868, v2 scored .658001, the fixed 0.65 threshold scored .660623, and the hand-written time and surprise rule scored .661680. All six terminal variants beat greedy in all six directions. None beat 0.65 in more than two directions. The one positive terminal comparison against a matched fixed writer, +.000263, had a two-sided sign test p = .701.

### Three reasons improvement stalled

1. **Editing changes disappeared on succession.** For [direct selection](families), the recursive and fixed arms produced different policy coefficients in 20 of 96 source-seed pairs at the first stage, six at the second and two at the third. Selecting for teaching ability left one difference at the third stage. Inheriting the code retained 49 differences and carrying edit evidence retained 50. Different coefficients do not guarantee different actions.
2. **The selection objective rewarded local progress.** Across 96 [persistent recursive runs](long), editors accepted 794 changes to their own code and 83 replacements of the policy. Mean source validation utility rose from .699796 to .702380. The same validation split was used repeatedly, and acceptance requires a gain. Mean transfer fell by .000660 from generation 4 to generation 12.
3. **The best attainable gains were small in this policy family.** After completing the first comparison, we evaluated every one of the 2,401 possible policies on the same target schedules. Only 24 beat the fixed 0.65 rule in all three domains. The highest average was .662368, just .001745 above that baseline. This [exhaustive calculation](ceiling.json) is an empirical upper bound for one shared policy on these schedules. It cannot bound other policy languages or predict unseen results.

### Decision criteria

For each seed we average the six directions before computing paired differences. A sustained result requires both transitions to improve, the final policy to beat the matching fixed writer, credit-based writer, shuffled source and fixed 0.65 rule, and a positive mean against 0.65 in every direction. Each required aggregate contrast must have a positive mean and more wins than losses with a two-sided sign p below .05/141, accounting for all reported first-experiment contrasts. The [audit](../../weng_hl/successor_bench.py) computes this test. The outcome was **0/6 variants**. The three domains share an anonymous discrete interface and similar reward ranges. Neither a passing result nor more iterations would establish a technological singularity.

### Live control

The third-generation memory editor was also evaluated in both simulators, with 16 source training seeds. Each arm faced the same starts, color pairs and option subsets. Go decisions changed the subsequent game. The recorded Go measure above tests agreement with a search teacher on fixed traces.

| Policy | [Go](live-go.json) wins | [Unitree](live-unitree.json) passes |
| --- | ---: | ---: |
| Recursive | 64/128 | 193/256 |
| Fixed writer | 64/128 | 188/256 |
| Fixed 0.65 | 61/128 | 193/256 |

Compared with the fixed writer, the recursive policy won one Go seed group and lost one. In Unitree it won two groups and lost none. Fourteen groups tied in each test. The respective two-sided p-values were 1 and .5.

## Experiment 2 · Escaping a local optimum

The first bank became selection data for this follow-up. Define the objective as the **smallest gain over 0.65 across the three domains**. Starting at the central program, every one of the 24 single-coordinate neighbors had a negative objective. The least harmful change lost .002035 on its weakest domain. Strict single-coordinate search could never accept the first edit.

Among the 24 policies with a positive minimum gain, seven require changing two coefficients, seven require three, and ten require all four. The [joint mutation operator](../../weng_hl/successor_jump.py) proposes changes to one through four coefficients in a single step. Each writer gets six editor training panels per round with twelve policy edits per panel, eight editor revisions per round, three rounds and 24 fresh deployment edits. The single-change variant found no improvements. Joint moves found a positive minimum in **7/32 final searches for each writer**. The controls support a benefit from changing the mutation operator. They do not show an advantage from self-editing.

After freezing the [single-change](frozen.json) and [joint](joint.json) rules, the [replication bank](replication) supplied another 192 games, 576 simulations and 192 distinct C++ implementation headers. It uses 32 seeds and 96 probes per seed. The all-domain selection variants have seen earlier scenarios from every domain. Only the omitted-domain control excludes the target family from its grid objective.

| Selection rule | Go | Unitree | Compression | Average |
| --- | ---: | ---: | ---: | ---: |
| Fixed 0.65 | .705521 | .723761 | .703448 | .710910 |
| Highest prior average | .705623 | .723080 | .701430 | .710044 |
| Highest prior minimum gain | .706517 | .723779 | .702731 | .711009 |
| Highest minimum using the other two domains | .687578 | .723729 | .702731 | .704680 |
| Joint recursive, round 3 | .705890 | .723763 | .703159 | .710937 |
| Joint fixed writer, round 3 | .705830 | .723733 | .703323 | .710962 |

The maximum-minimum selection beat 0.65 on 16 seeds and lost on 16. The omitted-domain rule lost on all 32 aggregated seeds. In the joint search, round 3 was .000024 below the fixed writer, with three wins, three losses and 26 ties. No positive aggregate comparison passed the nine-contrast correction within either follow-up. See the [single-coordinate results](audit-frozen.json) and [joint results](audit-joint.json).

The robust objective exposed a structural obstacle, and joint mutation removed it. The remaining limitation is that optimizing the editor on the source still does not reliably improve its descendants on a different task. No new default policy was promoted.
