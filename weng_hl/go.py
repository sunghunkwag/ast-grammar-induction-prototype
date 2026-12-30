"""Run the original Go policy with an evolved, low-budget root reranker."""

import json
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .engine import build, game
from .search import evolve, measure, ranker
from .source import REVISION
from . import inventor


def add_arguments(parser):
    parser.add_argument("--upstream", type=Path, required=True,
                        help="Root of Weng's pinned checkout including the selected 6.3 policy")
    parser.add_argument("--output", type=Path, required=True, help="JSON run record")
    parser.add_argument("--seed", type=int, default=20261230)
    parser.add_argument("--visits", type=int, default=8)
    parser.add_argument("--teacher", type=int, default=48)
    parser.add_argument("--stride", type=int, default=5)
    parser.add_argument("--games", type=int, default=8, help="Games per split (train, dev, test)")
    parser.add_argument("--pairs", type=int, default=4, help="Color-swapped match pairs")
    parser.add_argument("--generations", type=int, default=8)
    parser.add_argument("--width", type=int, default=16)
    parser.add_argument("--inventor-rounds", type=int, default=0,
                        help="Enable self-editing and a fixed-author control")
    parser.add_argument("--select-descendants", action="store_true",
                        help="Select inventors by performance after removal on development panels")
    parser.add_argument("--panels", type=int, default=8, help="Four new games per inventor audit")
    parser.add_argument("--workers", type=int, default=2)


def experiment(args, core, work):
    if not 2 <= args.visits < args.teacher <= 3072:
        raise ValueError("Require 2 <= visits < teacher <= 3072")
    if not 0 <= args.seed < 2**32 or not 1 <= args.workers <= 32:
        raise ValueError("Use an unsigned 32-bit seed and 1 to 32 workers")
    if min(args.games, args.stride, args.width, args.generations) < 1 or args.pairs < 0:
        raise ValueError("Use positive budgets and a nonnegative number of match pairs")
    if args.inventor_rounds < 0 or (args.inventor_rounds and args.panels < 1):
        raise ValueError("Invalid inventor budget")
    if args.select_descendants and (not args.inventor_rounds or args.games % 2):
        raise ValueError("Descendant selection requires inventor rounds and even split sizes")
    build(args.upstream, work)
    settings = {k: v for k, v in vars(args).items() if type(v) is int}
    if args.select_descendants:
        settings["select_descendants"] = True
    report = dict(upstream=REVISION, settings=settings, games={})
    n = args.games

    def trace(seed):
        return game(work, seed, args.visits, args.teacher, args.stride)

    with ThreadPoolExecutor(max_workers=args.workers) as workers:
        def split(name, offset):
            start = args.seed + offset * n
            games = list(workers.map(trace, range(start, start + n)))
            report["games"][name] = [summary for _, summary in games]
            return [states for states, _ in games]

        train_games, dev_games = split("train", 0), split("dev", 1)
        train = [p for states in train_games for p in states]
        dev = [p for states in dev_games for p in states]
        runs = {"original": dict(expression="visits")}
        for name in ("fixed", "adaptive"):
            runs[name] = evolve(core, train, dev, args.seed, args.generations,
                                args.width, adaptive=name == "adaptive")
        selected = "adaptive"
        if args.inventor_rounds:
            # Four independent search seeds. This is development data only.
            episodes = [(train[i::4], dev[i::4], args.seed + i) for i in range(4)]
            if not all(a and b for a, b, _ in episodes):
                raise ValueError("Need at least four train and dev positions")
            objective = None
            if args.select_descendants:
                if not all(train_games + dev_games):
                    raise ValueError("Empty development game. Increase visits or reduce stride.")
                panels = [(train_games[i:i+2] + dev_games[i:i+2], (1 << 38) + args.seed + 2*i)
                          for i in range(0, n, 2)]
                objective = inventor.descendant_objective(core, panels)
            authors = {"ancestor": inventor.ANCESTOR}
            histories = {}
            for name in ("fixed", "recursive"):
                line = inventor.lineage(core, episodes, args.inventor_rounds,
                                         args.seed + 100, name == "recursive", objective)
                authors[name] = line["expression"]
                histories[name] = line["history"]
            report["inventors"] = dict(authors=authors, histories=histories,
                                       drafts=inventor.DRAFTS, attempts=inventor.ATTEMPTS,
                                       children=inventor.CHILDREN)
            # Keep the final search and audit streams disjoint from lineage
            # updates even when their game indices happen to coincide.
            final_seed = (1 << 36) + args.seed
            report["inventors"]["final_seed"] = final_seed
            for name, author in authors.items():
                runs["inventor_" + name] = inventor.invent(core, author, train, final_seed)
            selected = "inventor_recursive"
        report["match_rule"] = selected
        test = [p for states in split("test", 2) for p in states]
        if not test:
            raise ValueError("No test positions. Increase visits or game counts.")
        for run in runs.values():
            run["test"] = measure(run["expression"], test)
        report["rules"] = runs

        # Keep the decision frozen before playing any matches. The opponent
        # uses the upstream visit-count argmax on the same per-turn budget.
        rule = ranker(runs[selected]["expression"])

        def match(pair):
            seed, side = pair
            _, summary = game(work, seed, args.visits, 0, args.stride, side, rule)
            margin = summary["black_margin"]
            summary["result"] = ("unresolved" if margin is None else
                                 "win" if (margin > 0) == (side == 1) else "loss")
            return summary

        pairs = [(args.seed + 3 * n + i, side) for i in range(args.pairs) for side in (1, 2)]
        matches = list(workers.map(match, pairs))
        report["matches"] = matches
        report["record"] = {r: sum(m["result"] == r for m in matches)
                            for r in ("win", "loss", "unresolved")}
        if args.inventor_rounds:
            start = args.seed + 3 * n + args.pairs
            audit_games = list(workers.map(trace, range(start, start + 4 * args.panels)))
            if not all(states for states, _ in audit_games):
                raise ValueError("Empty audit game. Increase visits or reduce stride.")
            report["games"]["audit"] = [summary for _, summary in audit_games]
            panels = [([p for p, _ in audit_games[i:i+4]], (1 << 40) + start + i)
                      for i in range(0, len(audit_games), 4)]
            report["audit"] = inventor.audit(core, authors, panels)
    return report


def run(args, core):
    with tempfile.TemporaryDirectory(prefix="weng-go-") as tmp:
        report = experiment(args, core, Path(tmp))
    args.output.parent.mkdir(exist_ok=True, parents=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    for name, run in report["rules"].items():
        print(name, run["expression"], run["test"])
    print(report["match_rule"], "vs original", report["record"])
    if "audit" in report:
        print("Inventors", report["inventors"]["authors"])
        print("Paired audit", report["audit"]["comparisons"])
