"""Post-hoc exhaustive diagnostic. Never feed its target scores into training."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path
from random import Random

import numpy as np

from .index_bench import banks
from .meta_tasks import HORIZON, WIDTH, stream
from .successor import CENTER, LEVELS
from .successor_bench import TRAINING, write

GRID = tuple(product(range(7), repeat=4))
BASE, BONUS, REACTION, REPEAT = np.array(list(product(*LEVELS)), dtype=np.float64).T
PRIORS = [BASE + BONUS * ((HORIZON - t - 1) / HORIZON) for t in range(HORIZON)]
ALL = np.arange(len(GRID))


def vector(domain, seed):
    """Branch only at the first decision where some still-matched policies diverge.

    Each branch retains its own copy of the Python RNG for exact tie breaking.
    Only chosen rewards at each branch are read. Results match ProgramSession.
    """
    draw = Random(stream("task", domain.name, seed))
    deck = draw.sample(range(len(domain.actions)), WIDTH)
    rows = draw.sample(domain.test, HORIZON)
    result = np.zeros(len(GRID))
    stack = [(ALL, Random(stream("policy", seed)), [0]*WIDTH, [0.]*WIDTH, 0., 0., 0)]
    while stack:
        active, rng, count, sums, shock, total, start = stack.pop()
        for t in range(start, HORIZON):
            unseen, leaders, best = [], [], -1.
            for i, n in enumerate(count):
                if not n:
                    unseen.append(i)
                else:
                    value = sums[i] / n
                    if value > best:
                        best, leaders = value, [i]
                    elif value == best:
                        leaders.append(i)
            if unseen and leaders:
                n = max(count[i] for i in leaders)
                limit = PRIORS[t][active] + REACTION[active] * shock
                probe = limit - REPEAT[active] * ((n - 1) / n) > best
                if probe.any() and not probe.all():
                    # Queue the smaller-history reuse branch after its next action.
                    other = Random(0)
                    other.setstate(rng.getstate())
                    j = other.choice(leaders)
                    v = rows[t]["values"][deck[j]]
                    nc, ns = count.copy(), sums.copy()
                    nc[j] += 1
                    ns[j] += v
                    updated = max(shock, min(1., (abs(v - .65) - .15) / .1))
                    stack.append((active[~probe], other, nc, ns, updated, total+v, t+1))
                    active = active[probe]
                pool = unseen if probe.any() else leaders
            else:
                pool = unseen or leaders
            j = rng.choice(pool)
            v = rows[t]["values"][deck[j]]
            count[j] += 1
            sums[j] += v
            shock = max(shock, min(1., (abs(v - .65) - .15) / .1))
            total += v
        result[active] = total / HORIZON
    return result


def group(args):
    domain, seed, probes = args
    values = [vector(domain, stream("audit", seed, domain.name, i)) for i in range(probes)]
    return np.mean(values, axis=0)


def diagnostic(scores):
    baseline = GRID.index(CENTER)
    average = np.mean(list(scores.values()), axis=0)
    better = np.stack([x > x[baseline] for x in scores.values()])
    key = int(np.argmax(average))
    return dict(fixed65=float(average[baseline]), best_common=float(average[key]),
                common_genes=GRID[key], better_everywhere=int(better.all(axis=0).sum()),
                best_by_domain={name: dict(best=float(x.max()), genes=GRID[int(x.argmax())],
                                           fixed65=float(x[baseline]),
                                           better=int((x > x[baseline]).sum()))
                                for name, x in scores.items()})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bank", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=5)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    _, targets = banks(TRAINING, args.bank)
    scores = {}
    with ProcessPoolExecutor(args.workers) as pool:
        for name, d in targets.items():
            values = list(pool.map(group, [(d, i, 64) for i in range(95100, 95132)]))
            scores[name] = np.mean(values, axis=0)
            print(name, "complete", flush=True)
    report = diagnostic(scores)
    write(args.output, dict(diagnostic=report, order="itertools.product(range(7), repeat=4)",
                            evaluation={k: d.digest for k, d in targets.items()},
                            means={name: values.tolist() for name, values in scores.items()}))
    print(report)


if __name__ == "__main__":
    main()
