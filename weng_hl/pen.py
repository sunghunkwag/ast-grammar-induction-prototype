"""Replay a published pose edit, optionally with paired CPU MuJoCo drops."""

import argparse
import ast
import copy
import json
import math
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

from .source import REVISION, read_verified

JOINTS, POSES, STEP = 22, 8, 0.014


def _table(tree):
    tables = [n for n in ast.walk(tree) if isinstance(n, ast.Constant)
              and isinstance(n.value, str) and len(n.value) == JOINTS * POSES]
    if len(tables) != 1:
        raise ValueError("Expected exactly one packed Unitree pose table")
    return tables[0]


def _level(c):
    return (ord(c) + 26) % 226 - 127


def derive_edit(before, after):
    """Return zero-based (joint, pose, signed quantization steps) triples."""
    masked = copy.deepcopy(after)
    a, b = _table(before).value, _table(after).value
    _table(masked).value = a
    if ast.dump(masked) != ast.dump(before):
        raise ValueError("The policy logic changed outside the pose table")
    return [(*divmod(i, POSES), delta) for i, (x, y) in enumerate(zip(a, b))
            if (delta := _level(y) - _level(x))]


def apply_edit(tree, edits):
    """Apply relative offsets to another same-format table without wrapping."""
    result = copy.deepcopy(tree)
    node = _table(result)
    chars = list(node.value)
    for joint, pose, delta in edits:
        if not (0 <= joint < JOINTS and 0 <= pose < POSES):
            raise ValueError("Invalid joint or pose")
        index = joint * POSES + pose
        level = _level(chars[index]) + delta
        if not -127 <= level <= 98:
            raise ValueError("Joint target outside the packed range")
        # Any representative of this residue decodes to the same joint target.
        chars[index] = chr((level + 101) % 226 + 226)
    node.value = "".join(chars)
    return result


def _play(tree):
    # Called only on the two digest-verified policies and their table-only edit.
    namespace = {"__builtins__": {"ord": ord, "range": range, "int": int}}
    exec(compile(tree, "<verified Unitree policy>", "exec"), namespace)
    return namespace["play"]


def observations():
    """Synthetic camera inputs covering the 48 starting ticks of the loop."""
    for height in (0.06, 0.15, 0.23):
        for pitch in (-0.12, 0.12):
            for i in range(96):
                yaw = (i + 0.5) * math.tau / 96 - math.pi
                yield [0.0, 0.0, height, math.cos(yaw) * math.cos(pitch),
                       math.sin(yaw) * math.cos(pitch), math.sin(pitch)]


def replay(root):
    base, adjusted = (ast.parse(read_verified(root, "unitree/" + name))
                      for name in ("365b.py", "365b-thick.py"))
    edits = derive_edit(base, adjusted)
    exported = ast.unparse(apply_edit(base, edits)) + "\n"
    original, reference, edited = map(_play, (base, adjusted, ast.parse(exported)))
    starts = set()
    count = 0
    for eye in observations():
        count += 1
        result = edited(eye)
        if result != reference(eye) or result == original(eye):
            raise AssertionError(f"Unexpected policy output on observation {count}")
        intro, loop = result
        if intro or len(loop) != 48 or any(len(frame) != JOINTS for frame in loop):
            raise AssertionError("Unexpected control shape")
        starts.add(tuple(map(tuple, loop)))
    return {
        "scope": "Paired source edit and synthetic control replay. No learning or physics.",
        "targets": JOINTS * POSES, "changed_targets": len(edits),
        "one_step_changes": sum(abs(d) == 1 for _, _, d in edits),
        "max_abs_radians": STEP * max(abs(d) for _, _, d in edits),
        "matched_observations": count, "distinct_control_loops": len(starts),
        "edits_joint_pose_steps_zero_based": edits,
    }, exported


def summarize_pairs(rows):
    """Count paired gains and losses separately, preserving seed order."""
    return {
        "diameter_mm": 17.6, "trials": len(rows), "first_seed": rows[0]["seed"],
        "baseline_passes": sum(r["baseline_pass"] for r in rows),
        "edited_passes": sum(r["edited_pass"] for r in rows),
        "gains": sum(r["edited_pass"] and not r["baseline_pass"] for r in rows),
        "losses": sum(r["baseline_pass"] and not r["edited_pass"] for r in rows),
        "results": rows,
    }


def paired_trials(root, policy, seed, trials, workers):
    """Run the pinned CLI with identical thick-pen seeds for both policies."""
    with TemporaryDirectory() as temp:
        work = Path(temp)
        for name in ("eval.py", "scene.npz", "365b.py"):
            (work / name).write_bytes(read_verified(root, "unitree/" + name))
        (work / "edited.py").write_text(policy, encoding="utf-8")

        def batch(start):
            size = min(chunk, seed + trials - start)
            rows = [{"seed": s} for s in range(start, start + size)]
            for key, name in (("baseline", "365b.py"), ("edited", "edited.py")):
                cmd = [sys.executable, "-I", "eval.py", name, "--thick",
                       "--seed", str(start), "--trials", str(size)]
                lines = subprocess.check_output(cmd, cwd=work, text=True).splitlines()
                for row, line in zip(rows, lines[:-1], strict=True):
                    number, turns, _, _, status = line.split()
                    if int(number) != row["seed"] or status not in ("PASS", "FAIL"):
                        raise ValueError(f"Unexpected evaluation line: {line!r}")
                    row[key + "_pass"] = status == "PASS"
                    row[key + "_turns"] = float(turns)
            return rows

        chunk = math.ceil(trials / workers)
        starts = range(seed, seed + trials, chunk)
        with ThreadPoolExecutor(max_workers=workers) as pool:
            return summarize_pairs([r for group in pool.map(batch, starts) for r in group])


def add_arguments(parser):
    parser.add_argument("--upstream", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--export-policy", type=Path, help="New local file for eval.py")
    parser.add_argument("--trials", type=int, default=0, help="Paired thick-pen drops (0 skips physics)")
    parser.add_argument("--seed", type=int, default=845230)
    parser.add_argument("--workers", type=int, default=1)


def run(args):
    if args.trials < 0 or args.seed < 0 or args.workers < 1:
        raise ValueError("Use nonnegative trials and seed, and at least one worker")
    report, policy = replay(args.upstream)
    report["upstream"] = REVISION
    if args.trials:
        report["scope"] = "Published pose edit, synthetic replay and paired CPU MuJoCo simulation. No learning."
        sim = paired_trials(args.upstream, policy, args.seed, args.trials, args.workers)
        report["simulation"] = sim
        print(f"Thick-pen passes over {args.trials} seeds: "
              f"baseline {sim['baseline_passes']}, edited {sim['edited_passes']}")
    if args.export_policy:
        with args.export_policy.open("x", encoding="utf-8") as stream:
            stream.write(policy)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Matched {report['matched_observations']} synthetic observations "
          f"across {report['distinct_control_loops']} control loops")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    add_arguments(parser)
    run(parser.parse_args())
