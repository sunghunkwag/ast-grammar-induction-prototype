"""Compare independent inventor training runs, counting each training seed once."""

import argparse
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

from .engine import build, game
from .search import ranker
from .inventor import ANCESTOR, paired
from .source import REVISION


def summarize(reports):
    """Keep the edit chain and panel scores sufficient to audit the comparison."""
    if not reports:
        raise ValueError("Need at least one report")
    settings = dict(reports[0]["settings"])
    del settings["seed"]
    seen_games = set()
    seen_panels = set()
    rows = []
    for report in sorted(reports, key=lambda r: r["settings"]["seed"]):
        seed = report["settings"]["seed"]
        if report["upstream"] != REVISION or report["settings"] != dict(settings, seed=seed):
            raise ValueError("Mismatched upstream or budgets")
        pairs = report["matches"]
        paired_seeds = {m["seed"] for m in pairs}
        if (len(paired_seeds) != settings["pairs"] or len(pairs) != 2 * len(paired_seeds)
                or {(m["seed"], m["side"]) for m in pairs} !=
                {(s, side) for s in paired_seeds for side in (1, 2)}):
            raise ValueError("Missing or duplicate match side")
        lengths = {k: len(v) for k, v in report["games"].items()}
        if lengths != dict.fromkeys(("train", "dev", "test"), settings["games"]) | {
                "audit": 4 * settings["panels"]}:
            raise ValueError("Incomplete split")
        games = [g["seed"] for group in report["games"].values() for g in group]
        games.extend(paired_seeds)
        if len(games) != len(set(games)) or seen_games.intersection(games):
            raise ValueError("Repeated game seed")
        seen_games.update(games)
        inventors = report["inventors"]
        chains = {}
        for name in ("recursive", "fixed"):
            expr = ANCESTOR
            changes = []
            history = inventors["histories"][name]
            if len(history) != settings["inventor_rounds"]:
                raise ValueError("Incomplete lineage")
            for step in history:
                author = expr if name == "recursive" else ANCESTOR
                if step["parent"] != expr or step["author"] != author:
                    raise ValueError("Invalid author or parent")
                if expr != step["expression"]:
                    expr = step["expression"]
                    changes.append(dict(round=step["round"], author=author,
                                        expression=expr, score=step["score"]))
            if expr != inventors["authors"][name]:
                raise ValueError("Final author differs from recorded lineage")
            chains[name] = changes
        panels = report["audit"]["panels"]
        if len(panels) != settings["panels"]:
            raise ValueError("Incomplete audit")
        for panel in panels:
            draws = set(range(panel["seed"], panel["seed"] + 3))
            if seen_panels.intersection(draws):
                raise ValueError("Repeated audit search seed")
            seen_panels.update(draws)
        scores = {name: {metric: [p["results"][name][metric] for p in panels]
                         for metric in ("direct", "nested")}
                  for name in ("ancestor", "fixed", "recursive")}
        deltas = {}
        for other in ("ancestor", "fixed"):
            for metric in ("direct", "nested"):
                deltas[f"{metric}_vs_{other}"] = (
                    sum(scores["recursive"][metric]) - sum(scores[other][metric]))
        deltas["nested_vs_unedited"] = sum(scores["recursive"]["nested"]) - sum(
            scores["ancestor"]["direct"])
        rows.append(dict(seed=seed, changes=chains, authors=inventors["authors"],
                         panel_scores=scores, deltas=deltas,
                         deployed_rule=report["rules"][report["match_rule"]]["expression"],
                         changed_moves=sum(m["moves_changed"] for m in report["matches"]),
                         record=report["record"]))
    comparisons = {metric: paired([r["deltas"][metric] for r in rows])
                   for metric in rows[0]["deltas"]}
    return dict(upstream=REVISION, settings=settings, training_runs=len(rows),
                comparisons=comparisons, runs=rows)


def compare_matches(reports, results, upstream, workers):
    """Run the fixed author's frozen policy against the same original opponent."""
    if not 1 <= workers <= 32:
        raise ValueError("Use 1 to 32 workers")
    settings = results["settings"]
    by_seed = {r["settings"]["seed"]: r for r in reports}
    with TemporaryDirectory(prefix="weng-control-") as tmp, ThreadPoolExecutor(workers) as pool:
        work = Path(tmp)
        build(upstream, work)
        for row in results["runs"]:
            report = by_seed[row["seed"]]
            if report["match_rule"] != "inventor_recursive":
                raise ValueError("Expected matches by the recursive inventor")
            expr = report["rules"]["inventor_fixed"]["expression"]
            row["fixed_rule"] = expr
            rule = ranker(expr)

            def control(m):
                # Same engine, expression, color and seed imply the same result.
                if expr == row["deployed_rule"]:
                    return m["result"]
                _, stats = game(work, m["seed"], settings["visits"], 0,
                                settings["stride"], m["side"], rule)
                margin = stats["black_margin"]
                if margin is None:
                    return "unresolved"
                return "win" if (margin > 0) == (m["side"] == 1) else "loss"

            ordered = sorted(report["matches"], key=lambda m: (m["seed"], m["side"]))
            actual = [m["result"] for m in ordered]
            fixed = list(pool.map(control, ordered))
            if "unresolved" in actual + fixed or not ordered:
                raise ValueError("Paired win counts require completed matches")
            row["fixed_wins"] = fixed.count("win")
            row["recursive_only_wins"] = sum(a == "win" and b == "loss"
                                             for a, b in zip(actual, fixed))
            row["fixed_only_wins"] = sum(a == "loss" and b == "win"
                                         for a, b in zip(actual, fixed))
    results["comparisons"]["match_wins_vs_fixed"] = paired([
        r["recursive_only_wins"] - r["fixed_only_wins"] for r in results["runs"]])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reports", type=Path, nargs="+")
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--upstream", type=Path, help="Also run matched fixed-author controls")
    parser.add_argument("--workers", type=int, default=2)
    args = parser.parse_args()
    reports = [json.loads(p.read_text(encoding="utf-8")) for p in args.reports]
    results = summarize(reports)
    if args.upstream:
        compare_matches(reports, results, args.upstream, args.workers)
    args.output.parent.mkdir(exist_ok=True, parents=True)
    args.output.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(results["comparisons"])


if __name__ == "__main__":
    main()
