"""Turn measured scenario outcomes into tasks with chosen-action feedback only."""

import hashlib
import json
import random
from dataclasses import dataclass
from pathlib import Path
from statistics import fmean

from .meta import check_reward

WIDTH = 8
HORIZON = 16


def stream(*keys):
    # Stateless random streams let checkpoints resume exactly at episode edges.
    return int.from_bytes(hashlib.sha256(json.dumps(keys).encode()).digest()[:8], "big")


@dataclass(frozen=True)
class Domain:
    name: str
    train: tuple
    test: tuple
    actions: tuple
    digest: str

    @classmethod
    def read(cls, path):
        data = Path(path).read_bytes()
        table = json.loads(data)
        rows, names = table["rows"], tuple(table["actions"])
        if (not isinstance(table["domain"], str) or not table["domain"]
                or len(names) < WIDTH or len(set(names)) != len(names)):
            raise ValueError("Require a named domain and at least eight different actions")
        if len(rows) < 3 * HORIZON or len({r["seed"] for r in rows}) != len(rows):
            raise ValueError("Need at least 48 unique scenarios per domain")
        for row in rows:
            if type(row["seed"]) is not int or row["seed"] < 0:
                raise ValueError("Invalid scenario identifier")
            if len(row["values"]) != len(names):
                raise ValueError("Inconsistent actions")
            for value in row["values"]:
                check_reward(value)
        cut = 2 * len(rows) // 3
        return cls(table["domain"], tuple(rows[:cut]), tuple(rows[cut:]), names,
                   hashlib.sha256(data).hexdigest())

    def info(self):
        return dict(domain=self.name, sha256=self.digest, actions=len(self.actions),
                    train=len(self.train), test=len(self.test),
                    first_train=self.train[0]["seed"], first_test=self.test[0]["seed"])

    def episode(self, learner, seed, *, train=False, strategy="learned",
                replay=True, scramble=False):
        if scramble and not train:
            raise ValueError("The feedback control is for source training only")
        rng = random.Random(stream("task", self.name, seed))
        choices = rng.sample(range(len(self.actions)), WIDTH)
        rows = rng.sample(self.train if train else self.test, HORIZON)
        policy = learner.session(WIDTH, HORIZON, stream("policy", seed), train, strategy)
        for row in rows:
            slot = policy.choose()
            if scramble:
                # Keep each row's reward distribution and erase action consistency.
                rng.shuffle(choices)
            policy.observe(row["values"][choices[slot]])
        if train:
            learner.learn(self.name, policy, stream("replay", seed), replay=replay)
        return fmean(r for _, r in policy.events)

    def bind(self, model):
        # Preserve the split across resumed CLI runs. Live games use higher
        # scenario IDs, and a live-only stream has no safe historical split.
        old = model.tables.get(self.name)
        if old is not None and old["digest"] != self.digest:
            raise ValueError("A different scenario table is already bound to this domain")
        if old is None and self.name in model.next_seed:
            raise ValueError("Cannot certify a fresh split after live training in this domain")
        model.tables[self.name] = dict(digest=self.digest,
                                       max_seed=max(r["seed"] for r in self.train + self.test))

    def teach(self, learner, seed, count, replay=True, scramble=False):
        start = learner.counts.get(self.name, 0)
        return [self.episode(learner, stream("training", seed, self.name, i), train=True,
                             replay=replay, scramble=scramble)
                for i in range(start, start + count)]

    def audit(self, learner, seed, count, strategy="learned"):
        return fmean(self.episode(learner, stream("audit", seed, self.name, i), strategy=strategy)
                     for i in range(count))
