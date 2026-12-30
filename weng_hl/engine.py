"""Small text protocol for a pinned 19x19 player. The teacher never chooses moves."""

from dataclasses import dataclass
from pathlib import Path
import subprocess

from .source import read_verified

FEATURES = ("visits", "prior", "mean", "rave", "urgency", "area")


@dataclass(frozen=True)
class Position:
    ply: int
    moves: tuple[int, ...]
    features: tuple[tuple[float, ...], ...]
    labels: tuple[int, ...]
    target: int
    peak: int


def build(root: Path, work: Path):
    """Only include verified bytes, even if the checkout contains extra files."""
    for path in ("go/api.h", "go/board.h", "go/6.3/selected/solution.h",
                 "go/6.3/selected/policy.bin"):
        (work / Path(path).name).write_bytes(read_verified(root, path))
    subprocess.run(["g++", "-std=c++17", "-O3", "-ffp-contract=off", "-I", str(work),
                    str(Path(__file__).with_name("go_bridge.cc")), "-o", str(work / "player")],
                   check=True, timeout=120)


def position(header, stream):
    _, ply, target, peak = header.split()
    points, attributes, labels = [], [], []
    for line in stream:
        if line.strip() == "end":
            break
        p, label, *x = line.split()
        if len(x) != len(FEATURES):
            raise ValueError("Malformed root features")
        points.append(int(p))
        attributes.append(tuple(map(float, x)))
        labels.append(int(label))
    else:
        raise ValueError("Incomplete position")
    if len(points) < 2 or sorted(set(points)) != points:
        raise ValueError("Missing or duplicate moves")
    return Position(int(ply), tuple(points), tuple(attributes), tuple(labels),
                    int(target), int(peak))


def choose(pos: Position, rule):
    """Only cheap root features are visible to the rule. Ties favor the lower point."""
    return max(range(len(pos.moves)), key=lambda i: rule(*pos.features[i]))


def game(work, seed, visits, teacher, step, side=0, rule=None):
    """Collect baseline traces OR play one side using a live reranker."""
    if not ((teacher > visits and side == 0 and rule is None) or
            (teacher == 0 and side in (1, 2) and rule is not None)):
        raise ValueError("Invalid combination of teacher, side and ranker")
    args = [work / "player", work / "policy.bin", seed, visits, teacher, step, side]
    trace, changes, decisions = [], 0, 0
    with subprocess.Popen(list(map(str, args)), text=True, stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE) as proc:
        try:
            summary = None
            for line in proc.stdout:
                if line.startswith("game "):
                    _, done, plies, margin, cost, extra = line.split()
                    summary = dict(seed=seed, side=side, plies=int(plies),
                                   black_margin=float(margin) if int(done) else None,
                                   search_visits=int(cost), teacher_visits=int(extra),
                                   moves_changed=changes, positions=decisions)
                    break
                state = position(line, proc.stdout)
                decisions += 1
                if teacher:
                    trace.append(state)
                else:
                    choice = choose(state, rule)
                    changes += int(choice != choose(state, by_visits))
                    print(state.moves[choice], file=proc.stdin, flush=True)
            if proc.wait(timeout=10) or summary is None:
                raise RuntimeError(f"Player failed on game {seed}")
        finally:
            if proc.poll() is None:
                proc.kill()
    return trace, summary


def by_visits(visits, *_):
    return visits
