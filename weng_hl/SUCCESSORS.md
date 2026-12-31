# Repeated tests of editor self-improvement

[Results and interpretation](../results/successor/README.md) · [Editor and policy](successor.py) · [Selection and audit](successor_bench.py)

## What can evolve

Each executable policy has four coefficients selected from seven values each. For the best empirical mean among tried options, let `n` be the largest sample count among leaders. The policy tries a new slot if the best mean lies below this threshold.

```text
base + bonus * remaining_after_this_decision / horizon
     + reaction * largest_surprise - experience * (n - 1) / n
```

Surprise is the distance from 0.65 beyond 0.15, divided by 0.10 and clipped to [0,1]. New slots and ties are sampled uniformly. Once all slots have been tried, the policy reuses an empirical leader. The all-central program `(3, 3, 3, 3)` is exactly the previous study's fixed 0.65 control. The hand-written reference `(4, 2, 1, 3)` uses time and surprise. These choices reflect development on the original tasks. Neither program sees unselected rewards, task labels, future outcomes or semantic action names during a probe.

Each editor is a bounded arithmetic AST of the form `a + b + c * d` with 14 possible terminals per position. The terminals describe edit novelty, historical credit, frequency, size, position, direction, persistence, reversal, randomness and constants. The [interpreter](search.py) evaluates the arithmetic tree. Each slot proposes six changes on a shared random schedule. The author ranks proposals, evaluates one and keeps a strict improvement. The original AST engine credits that edit. The exact same procedure can edit a policy or an editor.

With recursive editing the incumbent editor selects its own next edit, including immediately after an accepted revision. The fixed writer always uses the original random ranking to select such edits. A second fixed writer uses novelty, credit and locality. The control writers can still improve the target editor. All writers have equal proposal and objective-call budgets within a variant. Caching can reduce actual evaluations. V2 and the hand-written policies are performance references with different training costs.

## What passes to a successor

- **Direct.** Score an editor by its ability to fit new policies on one part of the source training split that score well on another part. A graduate revises a new novice editor. The graduate and its search state are removed before the novice acts. Each subsequent novice also starts from the same initial code.
- **Nested.** First score candidate authors through the editor they teach. The teaching and scoring workshops use separate random schedules on the same source rows. Direct and nested variants change the founding writer. Subsequent novices in each arm are taught by that arm's graduates.
- **Inherited.** Begin each generation with a copy of the previous editor. The recursive and control writers now keep their respective roles throughout. Each graduate revises a new policy starting at 0.65.
- **Memory.** Also retain signed out-of-sample win counts for each coefficient value. For each exercise a changed value receives the sign of the validation gain, and the displaced value receives its negative. The estimated preference is the net count divided by trials plus two. Its change adjusts the proposal ranking. Inherited runs perform the same exercises but discard these preferences.
- **Checked.** Use the memory variant's proposal only if it beats the center on an additional source schedule. This is a deployment filter on the same lineage.
- **Persistent.** Keep both editor and incumbent policy for 12 generations. Use the first two thirds of the original training rows for practice and the last third for reusable validation. Accept a challenger only if its mean rises and it wins at least three of four 16-episode validation panels. The three stored comparison stages correspond to generations 4, 8 and 12. Validation utility is monotone by construction.

In the short runs the initial editor search gets 12 slots, each successor gets six, and final policy searches get six. Each workshop uses three panels with eight fitting and eight validation episodes per panel. Each deployment search uses 64 source episodes. Persistent runs use five editor slots per generation, two six-episode workshop panels and 32 proposal episodes. Distinct schedules can reuse rows. The recorded [source families](../results/successor/families) and [longer runs](../results/successor/long) contain the selected code and selection histories. Reproduction uses deterministic seeds. The source code, primitive vocabulary, objective functions, training budget and evaluation harness remain fixed.

## Reproduce

Run from the repository root with Python 3.12. Use the included banks or regenerate them using the commands below. NumPy is needed for the exhaustive calculation. For live execution use the [upstream setup](README.md#reproduce) with `WENG_ROOT` and a Python interpreter `sim` that has NumPy and MuJoCo. The output files must be new.

```bash
r=results/successor
work=$(mktemp -d)
sha256sum -c "$r/inputs.sha256"
sha256sum -c "$r/replication.sha256"
python3 -m weng_hl.successor_bench --workers 6 train --out "$work/families"
python3 -m weng_hl.successor_depth --workers 6 --out "$work/long"
python3 -m weng_hl.successor_bench audit --models "$work/families" \
  --bank results/meta_v2/fresh --probes 32 --output "$work/development.json"
python3 -m weng_hl.successor_bench audit --models "$work/families" \
  --long "$work/long" --bank "$r/bank" --output "$work/confirmation.json"
export OPENBLAS_NUM_THREADS=1
for target in go unitree; do
  "$sim" -m weng_hl.successor_live --models "$work/families" --upstream "$WENG_ROOT" \
    --target "$target" --output "$work/live-$target.json"
done
```

The next commands exhaust the finite grid on the first confirmation bank. That bank becomes selection data for the follow-up. Only the replication directory measures the selected rules on fresh examples.

```bash
python3 -m weng_hl.successor_ceiling --bank "$r/bank" --output "$work/ceiling.json"
python3 -m weng_hl.successor_replication select --grid "$work/ceiling.json" \
  --output "$work/frozen.json"
python3 -m weng_hl.successor_jump --grid "$work/ceiling.json" \
  --original "$work/frozen.json" --output "$work/joint.json"
for variant in frozen joint; do
  python3 -m weng_hl.successor_replication audit --frozen "$work/$variant.json" \
    --bank "$r/replication" --output "$work/audit-$variant.json"
done
```

## Generate separate scenario banks

Each bank uses 192 Go traces, 48 seeds with 12 full 60-second MuJoCo trials each, and 192 distinct header files with 12 lossless DEFLATE round trips each. The header collectors depend on the local glibc and libstdc++ 14 installation. Compare file hashes before claiming exact reproduction. The first bank uses public headers. The second uses implementation files. Neither corpus shares files with the earlier Python compression tables.

```bash
for folder in bank replication; do
  prefix=178
  extra=()
  if [ "$folder" = replication ]; then
    prefix=198
    extra=(--internal)
  fi
  python3 -m weng_hl.meta_go --upstream "$WENG_ROOT" --seed "${prefix}1000" \
    --count 192 --workers 2 --output "$work/$folder/go.json"
  "$sim" -m weng_hl.meta_pen --upstream "$WENG_ROOT" --seed "${prefix}2000" \
    --count 48 --workers 5 --output "$work/$folder/unitree.json"
  python3 -m weng_hl.meta_headers "${extra[@]}" --seed "${prefix}3000" \
    --count 192 --output "$work/$folder/compression.json"
done
```
