"""Retest every differing pair of deployed expressions on fresh color swaps."""

import argparse
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

from .engine import build, game
from .inventor import paired
from .search import ranker
from .source import REVISION


def recheck(summary, work, seed, pairs, workers):
    if summary["upstream"] != REVISION or pairs < 1 or not 1 <= workers <= 32 or seed < 0:
        raise ValueError("Invalid revision, seed or resource limit")
    cfg = summary["settings"]
    records = []
    for index, row in enumerate(summary["runs"]):
        if row["deployed_rule"] == row["fixed_rule"]:
            continue
        start = seed + index * pairs
        rules = [ranker(row[k]) for k in ("deployed_rule", "fixed_rule")]

        def trial(game_seed):
            outcomes = []
            for rule in rules:
                wins = 0
                for side in (1, 2):
                    _, result = game(work, game_seed, cfg["visits"], 0, cfg["stride"], side, rule)
                    margin = result["black_margin"]
                    if margin is None:
                        raise ValueError("Unfinished game in matched follow-up")
                    wins += (margin > 0) == (side == 1)
                outcomes.append(wins)
            return outcomes

        with ThreadPoolExecutor(workers) as pool:
            scores = list(pool.map(trial, range(start, start + pairs)))
        recursive, fixed = zip(*scores)
        records.append(dict(training_seed=row["seed"], first_match_seed=start,
                            recursive_rule=row["deployed_rule"], fixed_rule=row["fixed_rule"],
                            recursive_wins=sum(recursive), fixed_wins=sum(fixed),
                            by_pair=paired([a - b for a, b in scores]),
                            wins_per_color_pair=scores))
    return dict(upstream=REVISION, pairs=pairs, visits=cfg["visits"],
                total_lineages=len(summary["runs"]), differing_rules=records)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("summary", type=Path)
    parser.add_argument("--upstream", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--pairs", type=int, default=64)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    summary = json.loads(args.summary.read_text(encoding="utf-8"))
    with TemporaryDirectory(prefix="weng-recheck-") as tmp:
        build(args.upstream, Path(tmp))
        report = recheck(summary, Path(tmp), args.seed, args.pairs, args.workers)
    args.output.parent.mkdir(exist_ok=True, parents=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    for r in report["differing_rules"]:
        print(r["training_seed"], r["recursive_wins"], r["fixed_wins"], r["by_pair"])


if __name__ == "__main__":
    main()
