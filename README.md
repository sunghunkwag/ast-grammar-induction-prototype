# AST grammar induction prototype

This repository tests how programs learn to search and adapt. It combines Python abstract syntax tree (AST) search with Jiayi Weng's Go and Unitree code and a non-neural controller that learns across domains.

## Can the editor keep improving itself?

**No sustained advantage over a fixed editor emerged.** Six variants tested direct teaching, inherited code, edit history and repeated validation. Across 96 recursive lineages, the 12-generation experiment accepted 794 editor changes. Mean source validation utility rose, while cross-domain utility fell from 0.65953 at generation 4 to 0.65887 at generation 12.

Exhaustively evaluating 2,401 possible policies exposed a local optimum. Every single-coefficient change from the 0.65 control hurt at least one domain. Joint changes escaped it in 7 of 32 final searches for each writer. On a second evaluation bank the recursive editor scored 0.71094 against 0.71096 for the fixed writer. The extra search did not establish reliable recursive improvement.

[Experiments, live comparisons and limitations](results/successor/README.md) · [Reproduction guide](weng_hl/SUCCESSORS.md) · [Editor code](weng_hl/successor.py)

## Continual meta-reinforcement learning

The same controller selects Go move rules, timing adjustments for a simulated robotic hand, and DEFLATE settings. It keeps a history of observed rewards, learns a shared strategy for exploring unfamiliar options, and saves both its weights and selected past episodes. You can restart it and continue learning in a different domain.

**The new policy beat explore-once-then-greedy in all six transfer directions** on the original tasks and on new scenarios. The [original controller](results/meta/README.md) had lost all six. It repeated its first choice too early and spent about three of the last eight decisions trying new options. Version 2 learns the value of a new option and compares it with the best observed mean. It reduces the exploration bonus as the window closes.

On fresh recorded tasks, the new controller won 190 of 192 paired comparisons against greedy. A stronger fixed threshold still beat it in four directions. Shuffling source feedback barely changed the results. The clearest gain comes from the design of the decision rule. Live results favored v2 over greedy on pen passes (185 vs 170 of 256) and Go wins (68 vs 57 of 128). Neither live difference was conclusive across training seeds.

**Forgetting fell in severity.** On 288 returns to earlier tasks, the controller without a task label reduced average lost utility by 66.7% relative to the same learner without protection. Both declined on 137 returns. With a known task label, a protected snapshot reproduced all 288 earlier scores exactly. The [retention study](results/meta_v2/README.md#forgetting-and-adaptation) also measures the cost of preserving old decisions.

[Failure analysis, controls and limitations](results/meta_v2/README.md) · [Policy](weng_hl/index_policy.py) · [Reproduction and training guide](weng_hl/INDEX.md) · [Resumable checkpoint](results/meta_v2/online-state.json)

Run the new comparison from the repository root with Python 3.12 and the included evaluation tables.

```bash
python3 -m weng_hl.index_bench --fresh results/meta_v2/fresh --output /tmp/transfer.json
python3 -m weng_hl.index_bench --retention --fresh results/meta_v2/reserve \
  --seed 88500 --repeats 16 --probes 48 --output /tmp/retention.json
```

Use `--index` with `meta-rl train`, `meta-rl online` and `meta-rl live` to select v2. The [original commands](weng_hl/META_RL.md) remain available for v1.

## Earlier self-editing experiment

**The inventor rewrote its own editing rule, but the changes did not reliably improve its successors.** One lineage accepted a new rule in five consecutive rounds. Across 16 paired training runs, 13 pairs produced identical Go move rules.

[Experiment record](results/weng/README.md) · [Reproduction guide](weng_hl/README.md#reproduce) · [Inventor code](weng_hl/inventor.py)

## How the inventor evolves

The experiment combines the [grammar induction engine](UNIFIED_RSI_EXTENDED.py) with Jiayi Weng's [trained 19×19 Go player](https://github.com/Trinkle23897/beating-neural-nets/tree/bbf62bc062c414a93d293769867ca0a9adfae2ae/go/6.3/selected).

1. A **move rule** ranks moves that Weng's search has already visited.
2. An **inventor** chooses which edits to try on a move rule. It can also choose edits to its own expression. The last accepted expression directs the next round.
3. A **successor test** lets the inventor edit a fresh inventor, then removes the original. The successor must invent a move rule and score it on new games.

The fixed-author control uses the same proposal budget and always lets the initial random selector choose edits. Both arms can improve their target expressions. The arithmetic grammar, available features, scoring function and acceptance rule stay fixed.

## Self-editing results

Each live policy played Weng's original player with colors swapped on each seed. The first two batches used different training seeds. Compare the two policies within each row.

| Experiment | Recursive policy wins | Fixed-author policy wins |
| --- | ---: | ---: |
| [Select for direct invention](results/weng/direct.json) | 73/128 | 67/128 |
| [Select for successor quality](results/weng/descendants.json) | 58/128 | 62/128 |
| [Fresh matches for the three pairs with different rules](results/weng/README.md#fresh-match-follow-up) | 165/384 | 190/384 |

The six extra wins in the first batch came from two training seeds. On fresh games, one retained a small advantage and the other reversed. The follow-up covers three trained pairs, so the 768 games tell us little about how often independent training runs will improve.

A separate [Unitree replay](results/weng/pen.json) reproduced Weng's published thick-pen edit on 576 synthetic camera inputs. In CPU MuJoCo, the edited policy passed 118 of 128 drops versus 113 for the original. The edit came from the published reference and provides no evidence of independent invention.

## Run the checks offline

From the repository root, use Python 3.12 with `WENG_ROOT` unset. Seven integration tests skip without the upstream files. One grid check additionally requires NumPy.

```bash
python3 UNIFIED_RSI_EXTENDED.py selftest
python3 -m hybrid_bridge.selftest_bridge
python3 -m unittest discover -s tests -v
```

## Try a short experiment

Follow the [checkout instructions](weng_hl/README.md#reproduce) to set `WENG_ROOT` and fetch the pinned files with Git LFS. The Go bridge requires a C++17 compiler. This example reproduces the five self-edits from seed 741000 with a shorter match and audit schedule. It also runs the pen replay.

```bash
out=$(mktemp -d)
python3 UNIFIED_RSI_EXTENDED.py weng-go --upstream "$WENG_ROOT" \
  --output "$out/go.json" --seed 741000 --games 12 --pairs 2 \
  --generations 12 --width 24 --inventor-rounds 8 --panels 2
python3 UNIFIED_RSI_EXTENDED.py weng-pen --upstream "$WENG_ROOT" \
  --output "$out/pen.json" --trials 0
```

Inspect `inventors.histories.recursive` in `go.json` for the accepted edits in rounds 4 through 8. Under `audit.comparisons`, `nested_vs_fixed` tests whether recursive authors produce stronger successors than fixed authors. The pen command checks control outputs only. For physics, see the [MuJoCo setup and full runs](weng_hl/README.md#reproduce).

## Other experiments

The core engine supports expression and program search, operator evolution and transfer benchmarks. Run `python3 UNIFIED_RSI_EXTENDED.py --help` for the available commands. To use ARC tasks, supply local task JSON files in [ARC_GYM](ARC_GYM/). This checkout includes no ARC task data.

**Execution caution.** Some experimental modes execute generated Python. Use an isolated environment without sensitive files or credentials. The Go experiment interprets [bounded arithmetic expressions](weng_hl/search.py) and compiles verified external C++ source.

## Citation

```bibtex
@software{rsi_experiment_2025,
  author = {Kwag, Sunghun},
  title = {AST-Guided Grammar Induction: An Experiment in Fragile RSI},
  year = {2025},
  url = {https://github.com/sunghunkwag/ast-grammar-induction-prototype}
}
```

## License

MIT License
