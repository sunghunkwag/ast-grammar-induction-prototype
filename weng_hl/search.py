"""Evolve small arithmetic ASTs, using whole games as the split unit."""

import ast
import operator
import random

from .engine import FEATURES, choose

OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul}
EDITS = ("add", "subtract", "multiply", "replace", "scale", "prune")
SCALES = (0.125, 0.25, 0.5, 2, 4, 8)
MAX_NODES = 24


def ranker(expression, names=FEATURES):
    """Interpret a bounded arithmetic tree. Never evaluate generated Python."""
    tree = ast.parse(expression, mode="eval")
    if sum(1 for _ in ast.walk(tree)) > MAX_NODES:
        raise ValueError("Oversized ranking rule")

    def visit(node):
        if isinstance(node, ast.Name) and node.id in names:
            return operator.itemgetter(names.index(node.id))
        if (isinstance(node, ast.Constant) and type(node.value) in (int, float)
                and node.value in SCALES):
            return lambda values: node.value
        if isinstance(node, ast.BinOp) and type(node.op) in OPS:
            op = OPS[type(node.op)]
            left, right = visit(node.left), visit(node.right)
            return lambda values: op(left(values), right(values))
        raise ValueError("Unsupported ranking expression")

    score = visit(tree.body)
    return lambda *values: score(values)


def mutate(expr, steps, rng, grammar, names=FEATURES):
    tree = ast.parse(expr, mode="eval")
    for action in steps:
        sites = [(node, attr) for node in ast.walk(tree)
                 for attr, value in ast.iter_fields(node) if isinstance(value, ast.expr)]
        parent, field = rng.choice(sites)
        old = getattr(parent, field)
        weights = [1 + grammar[x] for x in names]
        name = rng.choices(names, weights=weights, k=1)[0]
        term = ast.Name(id=name, ctx=ast.Load())
        if action == "scale":
            new = ast.BinOp(old, ast.Mult(), ast.Constant(rng.choice(SCALES)))
        elif action == "prune":
            new = rng.choice([old.left, old.right]) if isinstance(old, ast.BinOp) else term
        elif action == "replace":
            new = term
        else:
            op = {"add": ast.Add, "subtract": ast.Sub, "multiply": ast.Mult}[action]
            new = ast.BinOp(old, op(), term)
        setattr(parent, field, new)
        if sum(1 for _ in ast.walk(tree)) > MAX_NODES:
            setattr(parent, field, old)
    return ast.unparse(tree)


def measure(expr, positions):
    """Count teacher visits captured, including zero for missed moves."""
    rule = ranker(expr)
    hits = mass = 0
    for state in positions:
        picked = choose(state, rule)
        hits += state.moves[picked] == state.target
        mass += state.labels[picked]
    return dict(positions=len(positions), top1=hits, teacher_mass=mass,
                attainable_mass=sum(max(p.labels) for p in positions),
                full_peak_mass=sum(p.peak for p in positions))


def evolve(core, train, dev, seed, generations, width, adaptive):
    """Fit on train only, then select one archived champion on disjoint dev games."""
    if not train or not dev:
        raise ValueError("No usable search positions. Increase visits or game counts.")
    rng = random.Random(seed)
    library = {x: {"steps": [x], "score": 0} for x in EDITS}
    grammar = dict.fromkeys((*FEATURES, "var", "const", "call", "binop"), 1.0)
    history, pool = [], ["visits"]
    champions = ["visits"]
    scores = {}

    def score(expr):
        if expr not in scores:
            scores[expr] = measure(expr, train)["teacher_mass"]
        return scores[expr]

    def order(expr):
        return -score(expr), core.node_count(expr), expr

    for gen in range(generations):
        children = []
        for _ in range(width):
            parent = rng.choice(pool)
            name = core.sample_synth(rng, library)
            child = mutate(parent, library[name]["steps"], rng, grammar)
            gain = score(child) - score(parent)
            if adaptive:
                core.credit_synth(library[name], (gain > 0) - (gain < 0))
            children.append(child)
        pool = sorted(set(pool + children), key=order)[:max(2, width // 4)]
        best = pool[0]
        if best not in champions:
            champions.append(best)
        event = dict(generation=gen + 1, expression=best, train_mass=score(best))
        if adaptive:
            genomes = [core.Genome(["return " + e], gid=core.sha256(e)[:12], birth_ms=1)
                       for e in pool]
            core.induce_grammar(genomes, grammar=grammar)
            # Combine two sampled editing procedures. Also permit an explicit
            # concatenation when crossing two one-step recipes produces a clone.
            a, b = (core.sample_synth(rng, library) for _ in range(2))
            p, q = library[a]["steps"], library[b]["steps"]
            steps = core.breed_steps(rng, p, q, EDITS)
            if len(steps) == 1:
                steps = (p + q)[:6]
            key = "/".join(steps)
            if key not in library:
                library[key] = {"steps": steps, "score": 0, "parents": [a, b]}
                event["new_edit"] = key
        history.append(event)
    dev_mass = {expr: measure(expr, dev)["teacher_mass"] for expr in champions}
    # Stay with the upstream decision on ties.
    selected = max(champions, key=dev_mass.get)
    return dict(expression=selected, history=history, dev_mass=dev_mass, operators=library,
                proposal_slots=generations * width, distinct_train_rules=len(scores))
