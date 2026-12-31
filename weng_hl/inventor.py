"""Let an edit selector propose revisions of the edit selector itself.

Every level uses the same arithmetic AST language and mutation kernel. Only
the terminals differ between a Go policy and a program that prioritizes edits.
"""

import ast
import math
import random
from functools import lru_cache

from .engine import FEATURES
from .search import EDITS, measure, mutate, ranker

META = ("noise", "fresh", "compact", "reward", "untried", "breadth")
ANCESTOR = "noise"
DRAFTS = 5
ATTEMPTS = 8
CHILDREN = 4


def rewrite(core, author, target, names, objective, seed, slots):
    """Use author to order structural edits to target. Maximize objective."""
    rng = random.Random(seed)
    select = ranker(author, META)
    grammar = {key: 1 for key in (*names, "const", "binop", "call", "var")}
    ledger = {action: {} for action in EDITS}
    best, value = target, objective(target)
    seen = {target}
    accepted = []
    for slot in range(slots):
        proposals = []
        for _ in range(DRAFTS):
            action = rng.choice(EDITS)
            expr = mutate(best, [action], rng, grammar, names)
            stats = ledger[action]
            count = stats.get("trials", 0)
            used = {n.id for n in ast.walk(ast.parse(expr, mode="eval")) if isinstance(n, ast.Name)}
            features = (rng.random(), float(expr not in seen), 1 / core.node_count(expr),
                        stats.get("score", 0) / (count + 1), 1 / (count + 1),
                        len(used) / len(names))
            proposals.append((select(*features), action, expr))
        _, action, expr = max(proposals, key=lambda row: row[0])
        score = objective(expr)
        seen.add(expr)
        core.credit_synth(ledger[action], (score > value) - (score < value))
        if score > value:
            best, value = expr, score
            accepted.append(dict(slot=slot, action=action, expression=best, score=value))
            core.induce_grammar([core.Genome(["return " + best], gid="local", birth_ms=1)],
                                grammar=grammar)
    return dict(expression=best, score=value, accepted=accepted, distinct=len(seen))


def invent(core, author, train, seed):
    """Always start from the unchanged visits rule with fresh state."""
    return rewrite(core, author, "visits", FEATURES,
                   lambda expr: measure(expr, train)["teacher_mass"], seed, ATTEMPTS)


def fitness(core, author, episodes):
    total = 0
    for train, dev, seed in episodes:
        rule = invent(core, author, train, seed)["expression"]
        total += measure(rule, dev)["teacher_mass"]
    return total


def revise(core, author, target, episodes, seed):
    """The objective reruns each proposed inventor from scratch."""
    return rewrite(core, author, target, META,
                   lambda p: fitness(core, p, episodes), seed, CHILDREN)


def descendant_objective(core, panels):
    """Optimize the ability to improve a fresh author, using development games only."""
    @lru_cache(maxsize=512)
    def objective(author):
        total = 0
        for (fit, select, train, test), seed in panels:
            child = revise(core, author, ANCESTOR, [(fit, select, seed + 1)], seed + 2)
            # The author is gone before the new editor sees the last two games.
            total += fitness(core, child["expression"], [(train, test, seed)])
        return total
    return objective


def lineage(core, episodes, rounds, seed, recursive, objective=None):
    # A fixed author can keep improving its target, too. Only one arm lets the
    # accepted target choose which edit to try on the next round.
    current = ANCESTOR
    history = []
    for iteration in range(rounds):
        author = current if recursive else ANCESTOR
        if objective is None:
            result = revise(core, author, current, episodes, seed + iteration)
        else:
            result = rewrite(core, author, current, META, objective, seed + iteration, CHILDREN)
        history.append(dict(round=iteration + 1, author=author, parent=current, **result))
        current = result["expression"]
    return dict(expression=current, history=history)


def paired(deltas):
    """Descriptive paired differences and exact two-sided sign test without ties."""
    wins = sum(x > 0 for x in deltas)
    losses = sum(x < 0 for x in deltas)
    n = wins + losses
    tail = sum(math.comb(n, k) for k in range(min(wins, losses) + 1))
    return dict(wins=wins, losses=losses, ties=len(deltas) - n,
                mean_delta=sum(deltas) / len(deltas), sign_p=min(1.0, 2 * tail / 2**n))


def audit(core, authors, panels):
    """Each panel has four fresh games. No panel changes a saved lineage."""
    out = []
    for (fit, select, train, test), seed in panels:
        rows = {}
        for name, author in authors.items():
            # F: direct invention. G: revise an identical initial inventor Q,
            # then remove the author and let the edited Q invent on a new game.
            direct = invent(core, author, train, seed)
            child = revise(core, author, ANCESTOR, [(fit, select, seed + 1)], seed + 2)
            nested = invent(core, child["expression"], train, seed)
            rows[name] = dict(
                direct_rule=direct["expression"], child=child["expression"],
                child_rule=nested["expression"],
                direct=measure(direct["expression"], test)["teacher_mass"],
                nested=measure(nested["expression"], test)["teacher_mass"])
        out.append(dict(seed=seed, positions=len(test), results=rows))
    comparisons = {}
    for other in ("ancestor", "fixed"):
        for metric in ("direct", "nested"):
            deltas = [p["results"]["recursive"][metric] - p["results"][other][metric]
                      for p in out]
            comparisons[f"{metric}_vs_{other}"] = paired(deltas)
    comparisons["nested_vs_unedited"] = paired([
        p["results"]["recursive"]["nested"] - p["results"]["ancestor"]["direct"]
        for p in out])
    return dict(comparisons=comparisons, panels=out)
