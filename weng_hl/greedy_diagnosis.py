"""Replay v1 probes and intervene on exploration and ranking at decision nine."""

import argparse
import json
import random
from pathlib import Path
from statistics import fmean

from .inventor import paired
from .meta import History, dot
from .meta_tasks import Domain, HORIZON, WIDTH, stream

# The first and second entries specify the first and last eight decisions.
POLICIES = {
    "v1": ("learned", "learned"),
    "greedy": ("unseen", "empirical"),
    "unseen_then_v1": ("unseen", "learned"),
    "v1_then_empirical": ("learned", "empirical"),
    "v1_then_seen_only": ("learned", "seen_only"),
}


def _pick(history, weights, rule, rng):
    """Choose from observed history alone. Break ties as in the original session."""
    tried = [i for i, n in enumerate(history.count) if n]
    if rule == "unseen":
        return rng.choice([i for i, n in enumerate(history.count) if not n])
    if rule == "empirical":
        scores = {i: history.total[i] / history.count[i] for i in tried}
    elif rule in ("learned", "seen_only"):
        features = history.features()
        slots = tried if rule == "seen_only" else range(history.width)
        scores = {i: dot(weights, features[i]) for i in slots}
    else:
        raise ValueError("Unknown intervention")
    peak = max(scores.values())
    return rng.choice([i for i, score in scores.items() if score == peak])


def replay(rows, options, seed, weights, policy):
    """Keep draws, option order and tie-breaking seed fixed across interventions."""
    if len(rows) != HORIZON or len(options) != WIDTH:
        raise ValueError("Expected the original eight options and sixteen scenarios")
    rng = random.Random(seed)
    history = History(WIDTH, HORIZON)
    actions, rewards = [], []
    for t, row in enumerate(rows):
        rule = POLICIES[policy][int(t >= WIDTH)]
        action = _pick(history, weights, rule, rng)
        reward = row["values"][options[action]]
        history.observe(action, reward)
        actions.append(action)
        rewards.append(reward)
    return actions, rewards


def metrics(actions, rewards):
    """Timing is one-based. A repeat always exists with 16 decisions on 8 arms."""
    unique = set(actions)
    first_eight = len(set(actions[:WIDTH]))
    return dict(utility=fmean(rewards), first=fmean(rewards[:WIDTH]),
                last=fmean(rewards[WIDTH:]), unique_first=first_eight, unique=len(unique),
                new_last=len(unique) - first_eight, full_coverage=int(len(unique) == WIDTH),
                first_repeat=1 + next(i for i, a in enumerate(actions) if a in actions[:i]),
                last_new=1 + max(actions.index(a) for a in unique))


def _means(rows):
    return {k: fmean(row[k] for row in rows) for k in rows[0]}


def _seed_result(domain, run, direction, probes):
    source, _ = direction.split("->")
    weights = run["source_weights"][source]
    rows = {name: [] for name in POLICIES}
    for i in range(probes):
        seed = stream("audit", run["seed"], domain.name, i)
        rng = random.Random(stream("task", domain.name, seed))
        options = rng.sample(range(len(domain.actions)), WIDTH)
        scenarios = rng.sample(domain.test, HORIZON)
        for name in POLICIES:
            trace = replay(scenarios, options, stream("policy", seed), weights, name)
            rows[name].append(metrics(*trace))
    result = {name: _means(items) for name, items in rows.items()}
    original = run["transfer"][direction]
    if (result["v1"]["utility"] != original["source"]["zero"]
            or result["greedy"]["utility"] != original["greedy"]):
        raise ValueError(f"Failed to reproduce {direction} at seed {run['seed']}")
    return result


def neutral_gap(weights, t):
    """One tried arm minus an unseen arm when every past reward equals 0.5."""
    if not 1 <= t < HORIZON:
        raise ValueError("The next decision must be in the original episode")
    history = History(WIDTH, HORIZON)
    history.observe(0, .5)
    for _ in range(t - 1):
        history.observe(1, .5)
    scores = history.features()
    return dot(weights, scores[0]) - dot(weights, scores[2])


def _neutral_diagnostic(runs, source):
    result = []
    for t in range(1, HORIZON):
        gaps = [neutral_gap(row["source_weights"][source], t) for row in runs]
        result.append(dict(decision=t + 1, positive=sum(gap > 0 for gap in gaps),
                           negative=sum(gap < 0 for gap in gaps), mean_gap=fmean(gaps)))
    return result


def diagnose(directory):
    benchmark = json.loads((directory / "benchmark.json").read_text(encoding="utf-8"))
    protocol, runs = benchmark["protocol"], benchmark["runs"]
    if (protocol["width"], protocol["horizon"], protocol["probe_episodes"],
            protocol["repeats"]) != (8, 16, 24, 16) or (
            [r["seed"] for r in runs] != list(range(protocol["seed"], protocol["seed"] + 16))):
        raise ValueError("Expected the complete original v1 benchmark")
    domains = {}
    for info in benchmark["domains"]:
        target = Domain.read(directory / "tables" / (info["domain"] + ".json"))
        if target.info() != info:
            raise ValueError("Scenario table differs from the original benchmark")
        domains[target.name] = target
    results = {}
    for direction in benchmark["summary"]["transfer"]:
        target = domains[direction.split("->")[1]]
        scores = [_seed_result(target, r, direction, protocol["probe_episodes"]) for r in runs]
        means = {name: _means([s[name] for s in scores]) for name in POLICIES}
        comparisons = {}
        for a, b in [("v1", "greedy"), ("unseen_then_v1", "v1"),
                     ("unseen_then_v1", "greedy"), ("v1_then_empirical", "v1"),
                     ("v1_then_seen_only", "v1"), ("v1_then_empirical", "v1_then_seen_only"),
                     ("v1_then_empirical", "greedy")]:
            comparisons[a + "_minus_" + b] = {
                metric: paired([s[a][metric] - s[b][metric] for s in scores])
                for metric in ("first", "last", "utility")}
        results[direction] = dict(means=means, paired_by_training_seed=comparisons)
    return dict(protocol=protocol, verified_seed_scores=len(results)*len(runs)*2,
                source="Frozen v1 weights before target training. No new training.",
                timing="One-based first_repeat and last_new. full_coverage is a fraction.",
                neutral_gap="Score of an arm tried once minus an unseen arm with identical "
                            "prior rewards of 0.5. For t observed rewards this equals "
                            "w_tried + w_share/t + w_confidence/3 + (t/16)*w_late_tried.",
                neutral_by_source={d: _neutral_diagnostic(runs, d) for d in domains},
                interventions=POLICIES,
                definitions=dict(unseen="Uniform among unseen arms.",
                                 empirical="Largest mean reward among tried arms only.",
                                 learned="Unrestricted v1 scores.",
                                 seen_only="v1 ranking restricted to tried arms."),
                inference="Exploratory paired sign tests on 16 seed means, each over 24 probes. "
                          "The same held-out tables recur across seeds. No multiplicity correction.",
                directions=results)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("results/meta"))
    parser.add_argument("--output", type=Path, default=Path("results/meta_v2/diagnosis.json"))
    args = parser.parse_args()
    result = diagnose(args.input)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print("Verified original seed scores", result["verified_seed_scores"])
    for direction, item in result["directions"].items():
        print(direction, {name: round(m["utility"], 5) for name, m in item["means"].items()})


if __name__ == "__main__":
    main()
