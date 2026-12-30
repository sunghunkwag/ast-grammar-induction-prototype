"""Finite-horizon explore/reuse policy with protected per-task procedures."""

from dataclasses import dataclass, field
import math

from .meta import History, Learner, Session

TEMPERATURE = 0.055
ACTOR_STEP = 0.003
# A weak prior at the centre of the [0, 1] reward scale, with no exploration bonus.
COLD = (0.5, 0.0)


def threshold(weights, horizon, step, bounds):
    """Project the decision threshold into the interval allowed by past behavior."""
    raw = weights[0] + (horizon - step - 1) / horizon * weights[1]
    low, high = bounds.get((horizon, step), (0., 1.25))
    return min(high, max(low, raw))


class IndexSession(Session):
    """Rank observed options by their mean. Learn a separate value for trying a new one."""

    def __init__(self, weights, width, horizon, seed, train=False, strategy="learned", bounds=None):
        super().__init__(weights, width, horizon, seed, strategy=strategy)
        self.bounds = bounds or {}
        self.training = train
        self.gradients = []

    def choose(self):
        h = self.history
        if self.pending is not None or h.step >= h.horizon:
            raise ValueError("Missing reward or episode complete")
        unseen = [i for i, n in enumerate(h.count) if not n]
        tried = [i for i, n in enumerate(h.count) if n]
        gradient = 0.
        probe = not tried
        if tried:
            values = {i: h.total[i]/h.count[i] for i in tried}
            best = max(values.values())
            if unseen and self.strategy == "prefix":
                probe = h.step < math.ceil(math.sqrt(h.horizon))
            elif unseen:
                time_left = (h.horizon - h.step - 1) / h.horizon
                gap = threshold(self.weights, h.horizon, h.step, self.bounds) - best
                if self.training:
                    p = 1 / (1 + math.exp(-gap / TEMPERATURE))
                    probe = self.rng.random() < p
                    gradient = (int(probe) - p) * time_left / TEMPERATURE
                else:
                    probe = gap > 0
        pool = unseen if probe else [i for i in tried if values[i] == best]
        self.pending = self.rng.choice(pool)
        self.gradients.append(gradient)
        return self.pending

    def credit(self):
        # Undiscounted reward-to-go, centred on a pre-episode baseline.
        # The baseline is independent of the decision at each step.
        if not self.training or self.pending is not None or len(self.events) != self.history.horizon:
            raise ValueError("Expected a complete training session")
        future = total = 0.
        for (_, reward), slope in zip(reversed(self.events), reversed(self.gradients), strict=True):
            future += reward - self.weights[0]
            total += future * slope
        return total / len(self.events)


@dataclass
class IndexLearner(Learner):
    """A shared two-parameter policy plus an exact copy at each domain boundary."""

    weights: list = field(default_factory=lambda: list(COLD))
    protected: dict = field(default_factory=dict)
    guards: dict = field(default_factory=dict)
    version: int = 2

    def session(self, width, horizon, seed, train=False, strategy="learned"):
        if train and strategy != "learned":
            raise ValueError("Baseline policies cannot supply on-policy updates")
        if strategy in ("greedy", "ucb"):
            return super().session(width, horizon, seed, train, strategy)
        if strategy not in ("learned", "prefix"):
            raise ValueError("Unknown policy")
        return IndexSession(self.weights, width, horizon, seed, train, strategy,
                            None if train else self.bounds())

    def _update(self, episode):
        # The first action is exchangeable and sampled before observing rewards.
        # Later outcomes can be biased toward options we already like.
        self.updates += 1
        first = episode[1][0][1]
        self.weights[0] += (first - self.weights[0]) / min(self.updates, 96)

    def learn(self, domain, session, seed, replay=True):
        if (not isinstance(session, IndexSession) or session.strategy != "learned"
                or session.bounds or session.weights != tuple(self.weights)):
            raise ValueError("Policy gradient requires an on-policy episode")
        credit = session.credit()
        # Replay estimates the base value only. Never apply stale policy gradients.
        super().learn(domain, session, seed, replay)
        self.weights[1] = min(.25, max(0., self.weights[1] + ACTOR_STEP * credit))
        self.protected[domain] = self.weights.copy()

    def bounds(self):
        """One intersection per decision point, with no domain lookup at inference."""
        limits = {}
        for rows in self.guards.values():
            for horizon, step, low, high in rows:
                if not (type(horizon) is int and type(step) is int and
                        0 < step < horizon <= 4096 and 0 <= low <= high <= 1.25):
                    raise ValueError("Invalid retention interval")
                a, b = limits.get((horizon, step), (0., 1.25))
                if max(a, low) > min(b, high):
                    raise ValueError("Inconsistent retention intervals")
                limits[horizon, step] = max(a, low), min(b, high)
        return limits

    def consolidate(self, domain):
        """Remember the current deterministic policy on a bounded replay sample.

        At each prefix an unseen probe requires threshold > best. Reuse requires
        threshold <= best. Keep just the tightest limits for each decision point.
        No counterfactual reward or evaluation example enters consolidation.
        """
        previous = self.bounds()
        limits = {}
        for width, events in self.memory[domain]:
            h = History(width, len(events))
            for choice, reward in events:
                if h.step and 0 in h.count:
                    best = max(s / n for s, n in zip(h.total, h.count) if n)
                    key = h.horizon, h.step
                    low, high = limits.get(key, (0., 1.25))
                    if threshold(self.weights, *key, previous) > best:
                        low = max(low, math.nextafter(best, math.inf))
                    else:
                        high = min(high, best)
                    limits[key] = low, high
                h.observe(choice, reward)
        self.guards[domain] = [[*key, *pair] for key, pair in sorted(limits.items())]

    def restore_domain(self, domain):
        """Resume learning from the last local weights, preserving all replay."""
        self.weights = self.protected[domain].copy()

    def recall(self, domain):
        """Return an isolated inference copy with no replay or domain inventory."""
        if domain not in self.protected:
            raise KeyError(domain)
        return IndexLearner(weights=self.protected[domain].copy())

    @classmethod
    def load(cls, path):
        model = super().load(path)
        if (model.slow is not None or set(model.protected) != set(model.counts)
                or not model.guards.keys() <= model.counts.keys()):
            raise ValueError("Missing or unexpected index policy")
        for proc in [model.weights, *model.protected.values()]:
            if len(proc) != 2 or not (0 <= proc[0] <= 1 and 0 <= proc[1] <= .25):
                raise ValueError("Invalid index procedure")
        model.bounds()
        return model
