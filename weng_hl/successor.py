"""Test whether rewriting a program editor helps the next independent editor.

A single bounded search operator edits both threshold programs and the syntax
trees that order its own edits. Generated expressions use the existing AST
interpreter. Nothing is executed as Python or installed into the running code.
"""

from dataclasses import dataclass
from functools import lru_cache
from random import Random
from statistics import fmean

from UNIFIED_RSI_EXTENDED import credit_synth

from .meta import Session
from .meta_tasks import HORIZON, WIDTH, stream
from .search import ranker

# Four editable coefficients. The central program is exactly the fixed .65 rule.
LEVELS = ((.55, .6, .625, .65, .675, .7, .75),
          (-.06, -.04, -.02, 0., .02, .04, .06),
          (-.12, -.08, -.04, 0., .04, .08, .12),
          (-.09, -.06, -.03, 0., .03, .06, .09))
CENTER = (3, 3, 3, 3)
# A hand-written, state-dependent comparison, chosen using the old training data.
REFERENCE = (4, 2, 1, 3)
TERMS = ("zero", "one", "noise", "novel", "credit", "unused", "local", "distant",
         "early", "late", "persist", "reverse", "increase", "decrease")
ANCESTOR = ("noise", "zero", "zero", "one")
HEURISTIC = ("novel", "credit", "unused", "local")
DRAFTS = 6


class ProgramSession(Session):
    """Online decisions with a volatile-reward signal and evidence from repeats."""

    def __init__(self, genes, width, horizon, seed):
        if len(genes) != 4 or any(type(i) is not int or not 0 <= i < 7 for i in genes):
            raise ValueError("Invalid threshold program")
        super().__init__([column[i] for column, i in zip(LEVELS, genes)], width, horizon, seed)
        self.shock = 0.

    def observe(self, reward):
        super().observe(reward)
        self.shock = max(self.shock, min(1., (abs(reward - .65) - .15) / .1))

    def choose(self):
        h = self.history
        if self.pending is not None or h.step >= h.horizon:
            raise ValueError("Missing feedback or episode complete")
        best = -1.
        leaders, unseen = [], []
        for i, n in enumerate(h.count):
            if not n:
                unseen.append(i)
                continue
            value = h.total[i] / n
            if value > best:
                leaders, best = [i], value
            elif value == best:
                leaders.append(i)
        base, bonus, reaction, experience = self.weights
        threshold = base + bonus * ((h.horizon - h.step - 1) / h.horizon) + reaction * self.shock
        if leaders:
            repeats = max(h.count[i] for i in leaders)
            threshold -= experience * ((repeats - 1) / repeats)
        self.pending = self.rng.choice(unseen if unseen and best < threshold else leaders)
        return self.pending


@dataclass(frozen=True)
class Program:
    genes: tuple

    def session(self, width, horizon, seed, train=False, strategy="learned"):
        if train or strategy != "learned":
            raise ValueError("Use search to revise the program")
        return ProgramSession(self.genes, width, horizon, seed)


def expression(author):
    if len(author) != 4 or any(t not in TERMS for t in author):
        raise ValueError("Invalid editor")
    a, b, c, d = author
    return f"{a} + {b} + {c} * {d}"


@lru_cache(maxsize=1024)
def compile_editor(author):
    return ranker(expression(author), TERMS)


@lru_cache(maxsize=2048)
def proposals(seed, slots, size):
    """One common schedule independent of author, current program and outcomes."""
    rng = Random(seed)
    return tuple(tuple((rng.randrange(4), rng.randrange(1, size), rng.random())
                       for _ in range(DRAFTS)) for _ in range(slots))


def edit(author, start, objective, seed, slots, *, meta=False, recursive=False,
         evidence=None, trace=None):
    """Spend one objective query per slot, with strict improvement and fresh credit."""
    if meta and evidence is not None:
        raise ValueError("Policy evidence cannot score editor syntax")
    if recursive and not meta:
        raise ValueError("Only an editor can write itself")
    alphabet = TERMS if meta else tuple(range(7))
    current = start
    score = initial = objective(start)
    seen, ledger, previous = {start}, [{} for _ in start], None
    history = []
    for slot, drafts in enumerate(proposals(seed, slots, len(alphabet))):
        writer = current if recursive else author
        order = compile_editor(writer)
        chosen, best_rank = None, float("-inf")
        for axis, offset, noise in drafts:
            old = alphabet.index(current[axis])
            new = (old + offset) % len(alphabet)
            candidate = current[:axis] + (alphabet[new],) + current[axis+1:]
            distance = abs(new - old) / (len(alphabet) - 1)
            direction = 1 if new > old else -1
            stats = ledger[axis]
            n = stats.get("trials", 0)
            priority = order(0., 1., noise, float(candidate not in seen),
                             stats.get("score", 0.) / (1 + n), 1 / (1 + n),
                             1 - distance, distance, 1 - axis / 3, axis / 3,
                             float(previous == (axis, direction)),
                             float(previous == (axis, -direction)),
                             float(direction == 1), float(direction == -1))
            if evidence is not None:
                priority += evidence[axis][new] - evidence[axis][old]
            if priority > best_rank:
                best_rank, chosen = priority, (axis, direction, candidate)
        axis, direction, candidate = chosen
        value = objective(candidate)
        if trace is not None:
            trace.append((axis, current, candidate))
        seen.add(candidate)
        credit_synth(ledger[axis], int(value > score) - int(value < score))
        if value > score:
            history.append(dict(slot=slot, writer=writer, before=current, after=candidate,
                                score=value))
            current, score, previous = candidate, value, (axis, direction)
    return dict(result=current, initial=initial, score=score, accepted=history,
                queries=1 + slots, distinct=len(seen))


def sample(rows, seed, count, shuffle=False):
    """Pre-draw schedules. Only the chosen cell is accessed when scoring a program."""
    schedules = []
    for i in range(count):
        rng = Random(stream("episode", seed, i))
        options = rng.sample(range(len(rows[0]["values"])), WIDTH)
        selected = rng.sample(rows, HORIZON)
        schedule = []
        for row in selected:
            if shuffle:
                rng.shuffle(options)
            schedule.append((row, tuple(options)))
        schedules.append((stream("choice", seed, i), schedule))
    return schedules


def evaluator(rows, seed, count, shuffle=False):
    schedules = sample(rows, seed, count, shuffle)

    @lru_cache(maxsize=2401)
    def score(genes):
        total = 0.
        for episode, schedule in schedules:
            policy = ProgramSession(genes, WIDTH, HORIZON, episode)
            for row, options in schedule:
                selected = options[policy.choose()]
                reward = row["values"][selected]
                policy.observe(reward)
                total += reward
        return total / (count * HORIZON)
    return score


@dataclass(frozen=True)
class Budget:
    panels: int = 3
    tasks: int = 8
    policy_slots: int = 6
    author_slots: int = 12
    child_slots: int = 6
    deployment_tasks: int = 64


def workshop(rows, seed, budget, shuffle=False, evidence=None):
    """An editor must improve policies on one split that work on another."""
    midpoint = len(rows) // 2
    if midpoint < HORIZON:
        raise ValueError("Need at least two complete training panels")
    panels = []
    for i in range(budget.panels):
        # Include different starting programs during training to test editing skill.
        rng = Random(stream("initial", seed, i))
        start = CENTER if not i else tuple(rng.randrange(7) for _ in CENTER)
        train = evaluator(rows[:midpoint], stream("fit", seed, i), budget.tasks, shuffle)
        valid = evaluator(rows[midpoint:], stream("validate", seed, i), budget.tasks, shuffle)
        panels.append((start, train, valid, stream("mutations", seed, i)))

    @lru_cache(maxsize=1024)
    def fitness(author):
        return fmean(valid(edit(author, start, train, s, budget.policy_slots,
                                evidence=evidence)["result"])
                     for start, train, valid, s in panels)
    return fitness


def lineage(rows, seed, budget, *, shuffle=False, nested=False):
    """Fit program editors on one source only. Discard all ledgers between searches."""
    direct = workshop(rows, stream("author", seed), budget, shuffle)
    if nested:
        # Candidate parents are scored by separate novice children. No child sees
        # the objective used to score its own resulting downstream behavior.
        train = workshop(rows, stream("apprentice", seed), budget, shuffle)

        @lru_cache(maxsize=1024)
        def objective(author):
            child = edit(author, ANCESTOR, train, stream("teach", seed),
                         budget.child_slots, meta=True)
            return direct(child["result"])
    else:
        objective = direct

    child_fitness = workshop(rows, stream("child", seed), budget, shuffle)
    grand_fitness = workshop(rows, stream("grandchild", seed), budget, shuffle)
    deploy = evaluator(rows, stream("deployment", seed), budget.deployment_tasks, shuffle)

    def stage(author, role, fitness):
        return edit(author, ANCESTOR, fitness, stream(role, seed), budget.child_slots, meta=True)

    def run(author, recurse):
        parent = edit(author, ANCESTOR, objective, stream("parent-edit", seed),
                      budget.author_slots, meta=True, recursive=recurse)
        child = stage(parent["result"], "child-edit", child_fitness)
        grandchild = stage(child["result"], "grandchild-edit", grand_fitness)
        family = dict(parent=parent, child=child, grandchild=grandchild)
        for entry in family.values():
            # Every graduate, including a grandchild, gets the same deployment
            # problem. The parent and all other training state are absent here.
            entry["policy"] = edit(entry["result"], CENTER, deploy,
                                   stream("deploy-edit", seed), budget.policy_slots)
        return family

    return dict(recursive=run(ANCESTOR, True), fixed=run(ANCESTOR, False),
                credit=run(HEURISTIC, False))


def practice(rows, seed, budget, shuffle, author, evidence, counts):
    """Update preferences only after a complete exercise, on a separate row split."""
    midpoint = len(rows) // 2
    for i in range(budget.panels):
        rng = Random(stream("practice-initial", seed, i))
        start = CENTER if not i else tuple(rng.randrange(7) for _ in CENTER)
        train = evaluator(rows[:midpoint], stream("practice-fit", seed, i), budget.tasks, shuffle)
        valid = evaluator(rows[midpoint:], stream("practice-test", seed, i), budget.tasks, shuffle)
        trace = []
        edit(author, start, train, stream("practice-edit", seed, i),
             budget.policy_slots, evidence=evidence, trace=trace)
        for axis, base, candidate in trace:
            gain = valid(candidate) - valid(base)
            sign = int(gain > 0) - int(gain < 0)
            for value, outcome in ((candidate[axis], sign), (base[axis], -sign)):
                counts[axis][value][0] += outcome
                counts[axis][value][1] += 1


def preferences(counts):
    return tuple(tuple(net / (n + 2) for net, n in row) for row in counts)


def inherit(rows, seed, budget, *, shuffle=False, remember=False):
    """Pass a copy of the editor, optionally retaining out-of-sample edit evidence.

    No raw episodes, accepted threshold program or deployment scores are inherited.
    The frozen and credit-based writers get the same practice and candidate budgets.
    """
    deploy = evaluator(rows, stream("deployment", seed), budget.deployment_tasks, shuffle)
    check = evaluator(rows, stream("check", seed), budget.deployment_tasks, shuffle)
    roles = ("parent", "child", "grandchild")
    output = {}
    for name, writer in (("recursive", None), ("fixed", ANCESTOR), ("credit", HEURISTIC)):
        current = ANCESTOR
        counts = [[[0, 0] for _ in column] for column in LEVELS]
        members = {}
        for role in roles:
            first = role == "parent"
            fitness_seed = stream("author" if first else role, seed)
            prior = preferences(counts) if remember else None
            objective = workshop(rows, fitness_seed, budget, shuffle, evidence=prior)
            step = edit(writer, current, objective, stream(role + "-edit", seed),
                        budget.author_slots if first else budget.child_slots,
                        meta=True, recursive=writer is None)
            current = step["result"]
            practice(rows, stream("practice", seed, role), budget, shuffle, current, prior, counts)
            step["evidence"] = preferences(counts) if remember else None
            step["policy"] = edit(current, CENTER, deploy, stream("deploy-edit", seed),
                                  budget.policy_slots, evidence=step["evidence"])
            # This additional decision is reported as its own control. It cannot
            # alter the family, the next exercise or the unfiltered policy.
            proposal = step["policy"]["result"]
            step["checked"] = proposal if check(proposal) > check(CENTER) else CENTER
            members[role] = step
        output[name] = members
    return output
