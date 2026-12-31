"""Collect action rewards on baseline Go traces for a sequential meta-learner.

A row is one whole game. Its scores describe agreement with an independent
deeper search at sampled positions, not the result of playing a reranked game.
"""

import argparse
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

from . import engine, search
from .source import REVISION


# Fixed before collection. Each expression uses the same bounded arithmetic AST
# interpreter as the inventor. No candidate sees the teacher's move or visits.
ACTIONS = (
    "visits", "visits + prior", "visits * prior", "prior",
    "prior + 0.125 * mean", "mean", "mean + rave", "rave",
    "rave + area", "area", "area + 8 * urgency", "urgency",
)
VISITS, TEACHER, STRIDE = 8, 48, 5


def score_game(seed, positions):
    """Keep inaccessible teacher favorites in the shared denominator."""
    if not positions:
        raise ValueError(f"No eligible positions in Go game {seed}")
    metrics = [search.measure(expr, positions) for expr in ACTIONS]
    peak = metrics[0]["full_peak_mass"]
    if peak <= 0:
        raise ValueError(f"Empty teacher search in Go game {seed}")
    return dict(seed=seed, positions=len(positions), peak=peak,
                values=[m["teacher_mass"] / peak for m in metrics],
                top1=[m["top1"] for m in metrics])


def collect(root: Path, seeds: list[int], workers: int) -> dict:
    """Score all actions on identical traces in input order."""
    if not 1 <= workers <= 32:
        raise ValueError("Expected 1 to 32 workers")
    if not seeds or len(set(seeds)) != len(seeds) or any(
            type(s) is not int or not 0 <= s < 2**32 for s in seeds):
        raise ValueError("Expected distinct unsigned 32-bit game seeds")
    with TemporaryDirectory(prefix="meta-go-") as directory:
        work = Path(directory)
        engine.build(root, work)

        def play(seed):
            positions, _ = engine.game(work, seed, VISITS, TEACHER, STRIDE)
            return score_game(seed, positions)

        with ThreadPoolExecutor(max_workers=workers) as pool:
            rows = list(pool.map(play, seeds))
    return dict(domain="go", actions=list(ACTIONS), rows=rows, upstream=REVISION,
                visits=VISITS, teacher=TEACHER, stride=STRIDE)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--upstream", type=Path, required=True)
    parser.add_argument("--seed", type=int, default=281000)
    parser.add_argument("--count", type=int, default=512)
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not 1 <= args.count <= 100000:
        parser.error("Use a count between 1 and 100000")
    table = collect(args.upstream, list(range(args.seed, args.seed + args.count)), args.workers)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(table, allow_nan=False) + "\n", encoding="utf-8")
    print(f"Collected {len(table['rows'])} games with {len(ACTIONS)} rules each")


if __name__ == "__main__":
    main()
