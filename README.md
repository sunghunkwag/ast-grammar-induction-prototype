# AST grammar induction prototype

This repository tests how programs learn to search and adapt. It combines Python abstract syntax tree (AST) search with Jiayi Weng's Go and Unitree code and a non-neural controller that learns across domains.

## Continual meta-reinforcement learning

The same controller selects Go move rules, timing adjustments for a simulated robotic hand, and DEFLATE settings. It keeps a history of observed rewards, learns a shared strategy for exploring unfamiliar options, and saves both its weights and selected past episodes. You can restart it and continue learning in a different domain.

Across six recorded transfer directions, the transferred policy earned higher mean utility than a fresh learner. Trying every option once and then choosing the best observed mean scored higher in all six. In live simulation the Go-trained controller passed 98/128 pen drops, compared with 91/128 from scratch and 104/128 for the original controller. In the reverse direction the transferred learner won 29/64 games versus 32/64 from scratch. The [results](results/meta/README.md) include matched controls and forgetting measurements.

Run a complete offline comparison from the repository root with Python 3.12 and the included outcome tables.

```bash
data=results/meta/tables
python3 UNIFIED_RSI_EXTENDED.py meta-rl benchmark \
  "$data/go.json" "$data/unitree.json" "$data/compression.json" \
  --repeats 16 --probes 24 --workers 4 --output /tmp/meta-benchmark.json
```

[Training, resumption and simulator instructions](weng_hl/META_RL.md) · [Shared learner](weng_hl/meta.py) · [Trained checkpoint](results/meta/learner.json)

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

From the repository root, use Python 3.12 with `WENG_ROOT` unset. These checks use the standard library. Seven integration tests skip without the upstream files.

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
