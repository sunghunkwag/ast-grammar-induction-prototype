"""Benchmark phase adjustments with the original 17.6 mm Unitree evaluator."""

import argparse
import json
import math
import runpy
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

from .meta_tasks import HORIZON
from .source import REVISION, read_verified

OFFSETS = tuple(range(-5, 7))
ACTIONS = [f"phase_{offset:+d}" for offset in OFFSETS]


def _report(rows):
    return dict(domain="unitree", actions=ACTIONS.copy(), upstream=REVISION,
                diameter_mm=17.6, control_hz=50, duration_s=60,
                base_policy="unitree/365b.py", rows=rows)


def _stage(root, work):
    """Use the original thin-pen policy as the only source for all variants."""
    for name in ("365b.py", "scene.npz", "eval.py"):
        (work / name).write_bytes(read_verified(root, "unitree/" + name))
    original = (work / "365b.py").read_bytes()
    for offset in OFFSETS:
        # Each control tick lasts 20 ms. Rotate the full loop after the camera read.
        wrapper = f"""
_base = play
def play(eye):
    intro, loop = _base(eye)
    return intro, loop[{offset}:] + loop[:{offset}]
"""
        (work / f"offset{offset}.py").write_bytes(original + wrapper.encode())


def _init_worker(work):
    import mujoco
    import numpy as np

    global _evaluate, _model, _data, _friction, _work
    _work = work
    _evaluate = runpy.run_path(str(work / "eval.py"))["evaluate"]
    with np.load(work / "scene.npz") as scene:
        assets = {"hand.mjb": scene["mjb_thick"].tobytes()}
        _model = mujoco.MjModel.from_binary_path("hand.mjb", assets)
        _friction = (scene["static"], scene["dynamic"], scene["speed"].item())
    _data = mujoco.MjData(_model)


def _reward(ok, turns):
    if not math.isfinite(turns):
        raise ValueError("Non-finite turn count")
    return 0.5 * int(ok) + 0.5 * min(1.0, max(0.0, float(turns) / 40.0))


def _drop(seed, action):
    # Weng's evaluate resets friction and calls mj_resetData on every drop.
    player = _work / f"offset{OFFSETS[action]}.py"
    ok, turns = _evaluate(_model, _data, _friction, player, seed, None)
    return _reward(ok, turns), bool(ok), float(turns)


def _row(seed):
    outcomes = [_drop(seed, i) for i in range(len(OFFSETS))]
    values, passes, turns = map(list, zip(*outcomes))
    return dict(seed=seed, values=values, passes=passes, turns=turns)


@contextmanager
def _workers(root, workers):
    if not 1 <= workers <= 32:
        raise ValueError("Expected 1 to 32 workers")
    with TemporaryDirectory(prefix="unitree-phase-") as directory:
        work = Path(directory)
        _stage(root, work)
        with ProcessPoolExecutor(max_workers=workers, initializer=_init_worker,
                                 initargs=(work,)) as pool:
            yield pool


def _rows(root, seeds, workers):
    if (not seeds or len(set(seeds)) != len(seeds)
            or any(type(s) is not int or s < 0 for s in seeds)):
        raise ValueError("Expected unique nonnegative seeds")
    with _workers(root, workers) as pool:
        yield from pool.map(_row, seeds)


def live(root: Path, episodes: list[tuple[int, list[int], object]], workers: int) -> list[dict]:
    """Advance real sessions with one committed action per consecutive drop.

    Only different episodes can overlap. Each session stays in the caller and
    receives its chosen reward before its next action, with no table lookup.
    """
    if not episodes or len({id(e[2]) for e in episodes}) != len(episodes):
        raise ValueError("Provide distinct sessions for each live episode")
    results = []
    for start, actions, session in episodes:
        h = session.history
        if (type(start) is not int or start < 0 or len(actions) != h.width
                or len(set(actions)) != h.width or h.horizon != HORIZON or h.step
                or session.pending is not None
                or any(type(i) is not int or not 0 <= i < len(OFFSETS) for i in actions)):
            raise ValueError("Invalid live session, seed or action subset")
        results.append(dict(first_seed=start, chosen=[], rewards=[], passes=[], turns=[]))

    with _workers(root, workers) as pool:
        pending = {}

        def schedule(i):
            start, actions, session = episodes[i]
            chosen = actions[session.choose()]
            row = results[i]
            seed = start + len(row["rewards"])
            row["chosen"].append(chosen)
            pending[pool.submit(_drop, seed, chosen)] = i

        for i in range(len(episodes)):
            schedule(i)
        while pending:
            completed, _ = wait(pending, return_when=FIRST_COMPLETED)
            for future in completed:
                i = pending.pop(future)
                reward, ok, turns = future.result()
                episodes[i][2].observe(reward)
                row = results[i]
                row["rewards"].append(reward)
                row["passes"].append(ok)
                row["turns"].append(turns)
                if len(row["rewards"]) < HORIZON:
                    schedule(i)
    return results


def collect(root: Path, seeds: list[int], workers: int) -> dict:
    return _report(list(_rows(root, seeds, workers)))


def _resume(path, seeds):
    report = json.loads(path.read_text(encoding="utf-8"))
    rows = report["rows"]
    if (report != _report(rows)
            or [row["seed"] for row in rows] != seeds[:len(rows)]):
        raise ValueError("Checkpoint does not match requested settings")
    for row in rows:
        turns, passes = row["turns"], row["passes"]
        if (len(turns) != len(ACTIONS) or len(passes) != len(ACTIONS)
                or any(type(ok) is not bool for ok in passes)
                or row["values"] != [_reward(ok, n) for ok, n in zip(passes, turns)]):
            raise ValueError("Inconsistent Unitree checkpoint")
    return report


def original(root, seeds, workers):
    """Report the fixed, unshifted controller on the same thick-pen scenarios."""
    with _workers(root, workers) as pool:
        results = list(pool.map(_drop, seeds, [OFFSETS.index(0)] * len(seeds)))
    return dict(upstream=REVISION, phase=0, diameter_mm=17.6,
                passes=sum(ok for _, ok, _ in results),
                utility=sum(value for value, _, _ in results) / len(results),
                rows=[dict(seed=s, reward=r, passed=ok, turns=t)
                      for s, (r, ok, t) in zip(seeds, results, strict=True)])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--upstream", type=Path, required=True)
    parser.add_argument("--seed", type=int, default=382000)
    parser.add_argument("--count", type=int, default=96)
    parser.add_argument("--workers", type=int, default=7)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--original", action="store_true", help="Run just the unshifted policy")
    args = parser.parse_args()
    if args.seed < 0 or args.count <= 0:
        parser.error("Use a nonnegative starting seed and a positive count")
    path = args.output
    path.parent.mkdir(parents=True, exist_ok=True)
    seeds = list(range(args.seed, args.seed + args.count))
    if args.original:
        result = original(args.upstream, seeds, args.workers)
        path.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        print("Original passes", result["passes"], "out of", len(seeds))
        return
    report = _report([])
    partial = path.with_name(path.name + ".partial")
    if partial.exists():
        report = _resume(partial, seeds)
        seeds = seeds[len(report["rows"]):]
    if seeds:
        for row in _rows(args.upstream, seeds, args.workers):
            report["rows"].append(row)
            temp = partial.with_name(partial.name + ".tmp")
            temp.write_text(json.dumps(report, allow_nan=False) + "\n", encoding="utf-8")
            temp.replace(partial)
            print(f"Finished {len(report['rows'])}/{args.count} Unitree seeds", flush=True)
    partial.replace(path)


if __name__ == "__main__":
    main()
