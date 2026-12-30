"""Non-neural meta-RL over anonymous actions, with resumable balanced replay."""

import json
import math
import random
from dataclasses import asdict, dataclass, field
from pathlib import Path
from tempfile import NamedTemporaryFile

# The value function is shared across domains and action identities.
VERSION = 1
FEATURES = ("bias", "progress", "mean", "tried", "share", "advantage",
            "relative_rank", "confidence", "last", "trend", "late_advantage",
            "late_rank", "late_tried", "dispersion")
CAPACITY = 32
MAX_DOMAINS = 16
DISCOUNT = 0.80
STEP = 0.08
EXPLORATION = 0.22
AVERAGE_RATE = 0.02


try:
    from math import sumprod as dot
except ImportError:
    def dot(a, b):
        return sum(x*y for x, y in zip(a, b))


def check_reward(value):
    if type(value) not in (int, float) or not 0 <= value <= 1:
        raise ValueError("Rewards must be finite numbers in [0, 1]")


class History:
    """Fast within-task memory. No features use an action ID or domain label."""

    def __init__(self, width, horizon):
        if not 2 <= width <= 1024 or not 1 <= horizon <= 4096:
            raise ValueError("Invalid action count or horizon")
        self.width, self.horizon = width, horizon
        self.count = [0] * width
        self.total = [0.] * width
        self.last = [0.] * width
        self.step = 0

    def observe(self, action, reward):
        check_reward(reward)
        if type(action) is not int or not 0 <= action < self.width or self.step >= self.horizon:
            raise ValueError("Invalid observation")
        self.step += 1
        self.count[action] += 1
        self.total[action] += reward
        self.last[action] = reward

    def features(self):
        t = self.step
        progress = t / self.horizon
        mean = sum(self.total) / t if t else 0.5
        seen = [s / n for s, n in zip(self.total, self.count) if n]
        lo, hi = (min(seen), max(seen)) if seen else (mean, mean)
        span = hi - lo
        result = []
        for n, total, recent in zip(self.count, self.total, self.last):
            tried = int(n > 0)
            avg = total / n if tried else mean
            gap = avg - mean
            rank = (avg - lo) / span - 0.5 if tried and span > 1e-10 else 0.
            result.append((1., progress, mean - .5, tried, n / max(1, t), gap, rank,
                           n / (n + 2), tried * (recent - mean), tried * (recent - avg),
                           progress * gap, progress * rank, progress * tried, span))
        return result


class Session:
    """A streaming policy. Call choose, then observe only the selected outcome."""

    def __init__(self, weights, width, horizon, seed, explore=0., strategy="learned"):
        self.history = History(width, horizon)
        self.weights = tuple(weights)
        self.rng = random.Random(seed)
        self.explore = explore
        self.strategy = strategy
        self.pending = None
        self.events = []

    def choose(self):
        h = self.history
        if self.pending is not None or h.step >= h.horizon:
            raise ValueError("Missing reward or episode complete")
        if self.strategy == "learned":
            scores = [dot(self.weights, x) for x in h.features()]
        elif self.strategy in ("ucb", "greedy"):
            bonus = 2 * math.log(h.step + 1) if self.strategy == "ucb" else 0.
            scores = [s/n + math.sqrt(bonus/n) if n else math.inf
                      for n, s in zip(h.count, h.total)]
        else:
            raise ValueError("Unknown policy")
        peak = max(scores)
        pick = self.rng.choice([i for i, v in enumerate(scores) if v == peak])
        if self.explore and self.rng.random() < self.explore:
            pick = self.rng.randrange(h.width)
        self.pending = pick
        return pick

    def observe(self, reward):
        self.history.observe(self.pending, reward)
        self.events.append([self.pending, reward])
        self.pending = None


def transitions(width, events):
    """Rebuild the belief state before each action from chosen observations."""
    state = History(width, len(events))
    options = state.features()
    for index, (action, reward) in enumerate(events):
        state.observe(action, reward)
        following = state.features() if index + 1 < len(events) else []
        yield options[action], reward, following
        options = following


@dataclass
class Learner:
    """Slow procedural memory plus a per-domain reservoir of complete episodes."""
    weights: list = field(default_factory=lambda: [0.] * len(FEATURES))
    memory: dict = field(default_factory=dict)
    counts: dict = field(default_factory=dict)
    next_seed: dict = field(default_factory=dict)
    tables: dict = field(default_factory=dict)
    slow: list | None = None
    updates: int = 0
    version: int = VERSION

    def session(self, width, horizon, seed, train=False, strategy="learned"):
        weights = self.weights if train or self.slow is None else self.slow
        return Session(weights, width, horizon, seed,
                       EXPLORATION if train else 0., strategy)

    def _update(self, episode):
        # Semi-gradient Q-learning on action histories. The next state includes
        # the outcome just observed. The final reward has no bootstrap term.
        for features, reward, following in transitions(*episode):
            estimate = dot(self.weights, features)
            future = max((dot(self.weights, x) for x in following), default=0.)
            error = reward + DISCOUNT * future - estimate
            scale = STEP * error / max(1., dot(features, features))
            self.weights = [a + scale * x for a, x in zip(self.weights, features)]
            self.updates += 1

    def learn(self, domain, session, seed, replay=True):
        if not domain or session.pending is not None or session.history.step != session.history.horizon:
            raise ValueError("Need a named domain and a complete episode")
        if domain not in self.memory and len(self.memory) >= MAX_DOMAINS:
            raise ValueError("Domain capacity reached")
        rng = random.Random(seed)
        current = [session.history.width, [e.copy() for e in session.events]]
        self._update(current)
        # Same number of gradient passes for the no-replay ablation.
        if replay and self.memory:
            bank = self.memory[rng.choice(sorted(self.memory))]
            self._update(rng.choice(bank))
        else:
            self._update(current)
        if self.slow is not None:
            self.slow = [old + AVERAGE_RATE * (new - old)
                         for old, new in zip(self.slow, self.weights, strict=True)]
        buf = self.memory.setdefault(domain, [])
        count = self.counts.get(domain, 0) + 1
        self.counts[domain] = count
        if len(buf) < CAPACITY:
            buf.append(current)
        else:
            slot = rng.randrange(count)
            if slot < CAPACITY:
                buf[slot] = current

    def save(self, path):
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps(asdict(self), sort_keys=True, allow_nan=False)
        with NamedTemporaryFile("w", dir=path.parent, encoding="utf-8", delete=False) as f:
            f.write(payload + "\n")
        Path(f.name).replace(path)

    @classmethod
    def load(cls, path):
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        if set(data) != set(cls.__dataclass_fields__) or data["version"] != cls.version:
            raise ValueError("Unknown learner checkpoint")
        model = cls(**data)
        width = len(cls().weights)
        if len(model.weights) != width or not all(math.isfinite(w) for w in model.weights):
            raise ValueError("Invalid procedural memory")
        if model.slow is not None and (len(model.slow) != width
                                       or not all(math.isfinite(w) for w in model.slow)):
            raise ValueError("Invalid averaged procedure")
        if set(model.memory) != set(model.counts) or len(model.memory) > MAX_DOMAINS:
            raise ValueError("Invalid domain inventory")
        if type(model.updates) is not int or model.updates < 0 or any(
                type(s) is not int or s < 0 for s in model.next_seed.values()):
            raise ValueError("Invalid progress counters")
        for name, source in model.tables.items():
            if (not name or not isinstance(source.get("digest"), str)
                    or type(source.get("max_seed")) is not int):
                raise ValueError("Invalid table binding")
        for domain, bank in model.memory.items():
            if not domain or not bank or len(bank) != min(model.counts[domain], CAPACITY):
                raise ValueError("Invalid replay counts")
            for width, episode in bank:
                history = History(width, len(episode))
                for action, reward in episode:
                    history.observe(action, reward)
        return model
