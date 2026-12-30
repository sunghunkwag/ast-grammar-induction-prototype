# Can a program improve the way it invents programs?

The test combines this project's AST grammar induction and operator credit with Jiayi Weng's [Beating Neural Nets with Code](https://github.com/Trinkle23897/beating-neural-nets/tree/bbf62bc062c414a93d293769867ca0a9adfae2ae). The Go policy supplies a working domain, a source of training signals and an opponent. This repository adds the editable inventor and the tests of succession. The experiment uses no neural network or external model calls during search.

## What can change

1. A move rule ranks moves already visited by Weng's selected 6.3 player. Its inputs are low-budget visits, prior, mean value, RAVE, urgency and area. The initial rule chooses the most visited move.
2. An inventor ranks possible edits. It sees a random draw, whether the expression is new, inverse tree size, recent operator credit, inverse trial count and the fraction of available variables used. The initial inventor ranks by the random draw alone.
3. At the start of a recursive round, the current inventor ranks edits **to its own expression**. A strict gain on the development objective replaces the target. The last accepted expression controls the next round. In the fixed-author arm the target can still evolve, but the random ancestor always chooses its edits. Both arms start with the same expression and random seed schedule.

Each slot ranks five drafts and evaluates one. Each round has four inventor slots. Each new Go search has eight rule slots starting from `visits`. An initial score is also computed. Repeated choices consume slots. Identical development scores can be cached. Proposal counts are matched within each comparison. Wall time, distinct proposals and training costs can differ.

Both levels use [the same bounded interpreter](search.py) for arithmetic ASTs with up to 24 nodes. Addition, subtraction, multiplication, replacement, rescaling and pruning are fixed primitives. Generated expressions cannot call Python functions or see labels. Human-written code fixes the mutation kernel, feature sets, scoring, resource limits and acceptance rule. This limits what the system can invent.

The core engine now credits a synthesized operator once when an isolated child and its parent are evaluated in the same solver or program batch. Mixed edits and missing pairs are skipped. The Go experiments reuse the core's grammar update, credit and sequence breeding with local state. The additional `fixed` and `adaptive` **move searches** compare static single edits with learned edit weights and composite edits. They are separate from `inventor_fixed` and `inventor_recursive`.

## What counts as improvement

The [C++ bridge](go_bridge.cc) compiles against the original headers and loads the trained binary policy. The cheap search gets up to eight simulations. For training traces, a separate fresh tree gets up to 48 every fifth ply with a seed-dependent offset. The teacher never plays a move. The client leaves visit-argmax passes and positions with fewer than two visited moves unchanged.

The score sums teacher visits assigned to the move picked by the cheap rule. A missed teacher favorite can still earn partial credit. A favorite outside the cheap candidate set still counts in the top-choice denominator. Teacher agreement is a proxy for move quality. In live games the two sides have the same search cap, the teacher is absent and colors swap on the same seed. Identical policies give a mechanically even record in completed pairs.

**Selection** uses train and development games only. Direct selection scores how well a candidate invents move rules across four interleaved partitions within the two splits. With `--select-descendants`, each development panel instead uses two train games to revise a fresh random inventor and two development games to train and score the resulting move rule after the candidate is removed.

**Audit** freezes the authors and uses four new games per panel. The direct test trains a fresh move rule on game 3 and scores it on game 4. The nested test uses games 1 and 2 to let each author edit an identical new inventor. Only that edited inventor sees games 3 and 4 for rule fitting and evaluation. The audit never updates the lineages. The implementation separates random streams for development panels, final deployment and audit.

- `nested_vs_fixed` measures the difference between successors produced by the recursive and fixed-author lineages.
- `nested_vs_ancestor` compares with a successor edited by the random ancestor.
- `nested_vs_unedited` compares the recursive successor with the initial inventor left untouched. This catches a case where both editors cause regressions.
- `match_wins_vs_fixed` compares each deployed rule's wins against the same original opponent, seeds and colors. The control reuses identical rule results. It plays distinct expressions separately.

[Replications](replications.py) sum audit scores over eight panels per training seed, then count wins, losses and ties over training seeds. Each two-sided exact sign test drops ties. The mean difference is in summed teacher visits per run, or wins for the match comparison. The small samples, multiple exploratory comparisons and shared policy domain limit the conclusions.

## Reproduce

Use a Linux shell from this repository's root. Tested with Python 3.12.16 and GCC 14.2. The Go commands need the Python standard library and a C++17 compiler. The upstream files stay in an external checkout and are [verified by SHA-256](source.py) before use. The two large objects require Git LFS.

```bash
export WENG_ROOT=../beating-neural-nets
GIT_LFS_SKIP_SMUDGE=1 git clone --no-checkout https://github.com/Trinkle23897/beating-neural-nets.git "$WENG_ROOT"
GIT_LFS_SKIP_SMUDGE=1 git -C "$WENG_ROOT" checkout --detach bbf62bc062c414a93d293769867ca0a9adfae2ae
git -C "$WENG_ROOT" lfs pull -I 'go/6.3/selected/policy.bin,unitree/scene.npz'

python3 UNIFIED_RSI_EXTENDED.py weng-go --upstream "$WENG_ROOT" --output /tmp/go.json \
  --workers 5 --games 24 --pairs 32 --generations 12 --width 24 --seed 20261230
python3 UNIFIED_RSI_EXTENDED.py weng-go --upstream "$WENG_ROOT" --output /tmp/inventor-731000.json \
  --workers 6 --games 24 --pairs 32 --generations 12 --width 24 --inventor-rounds 12 --panels 32 --seed 731000
```

Run both replication batches in Bash. The two batches use different seeds and training costs. Compare authors within each batch.

```bash
set -e
out=$(mktemp -d)
for batch in direct descendants; do
  start=741000
  flags=()
  if [[ $batch == descendants ]]; then
    start=751000
    flags=(--select-descendants)
  fi
  for i in {0..7}; do
    seed=$((start + 1000 * i))
    python3 UNIFIED_RSI_EXTENDED.py weng-go --upstream "$WENG_ROOT" \
      --output "$out/$batch/$seed.json" --workers 2 --games 12 --pairs 8 \
      --generations 12 --width 24 --inventor-rounds 12 --panels 8 --seed "$seed" "${flags[@]}"
  done
  python3 -m weng_hl.replications "$out/$batch/"*.json --output "$out/$batch.json" \
    --upstream "$WENG_ROOT" --workers 4
done
```

For the follow-up, replay all distinct deployed pairs on fresh seeds. Each seed is played twice against the original per rule, once per color. The two columns of `wins_per_color_pair` are the recursive and fixed wins. Pairs with identical expressions have zero possible difference and are skipped.

```bash
python3 -m weng_hl.recheck "$out/direct.json" --upstream "$WENG_ROOT" --seed 910000 \
  --output "$out/recheck-direct.json" --workers 6
python3 -m weng_hl.recheck "$out/descendants.json" --upstream "$WENG_ROOT" --seed 920000 \
  --output "$out/recheck-descendants.json" --workers 4
```

The separate Unitree check extracts signed changes from the two published policies and reapplies them to the original AST. It tests equivalence on synthetic camera inputs, then runs Weng's evaluator on the 17.6 mm pen. Use `--trials 0` to skip physics. The two Python packages below are only required for physics.

```bash
python3 -m venv /tmp/weng-sim
/tmp/weng-sim/bin/python -m pip install numpy==2.2.6 mujoco==3.15.0
export OPENBLAS_NUM_THREADS=1
/tmp/weng-sim/bin/python UNIFIED_RSI_EXTENDED.py weng-pen --upstream "$WENG_ROOT" \
  --output /tmp/pen.json --trials 128 --seed 845230 --workers 8
/tmp/weng-sim/bin/python -m unittest discover -s tests -v
python3 UNIFIED_RSI_EXTENDED.py selftest
python3 -m hybrid_bridge.selftest_bridge
```

Without `WENG_ROOT`, offline unit tests skip the upstream checks. Full results and limitations are in [the experiment record](../results/weng/README.md).
