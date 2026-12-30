"""Interactive 19x19 Go with bandit feedback after committing each move."""

from pathlib import Path
import subprocess
from typing import Callable

from . import engine, search
from .meta_go import ACTIONS, TEACHER, VISITS


_RULES = tuple(search.ranker(expr) for expr in ACTIONS)


def play(work: Path, seed: int, side: int, choose: Callable[[], int],
         observe: Callable[[float], None]) -> dict:
    """Play the selected color in a directory prepared by engine.build.

    Each action selects a move rule. Both players search at the same budget.
    Only after committing to a legal move does a separate, deeper search
    provide the chosen move's visits divided by the largest visit count.
    The opponent and the board use the committed move for subsequent play.
    """
    if type(seed) is not int or not 0 <= seed < 2**32 or type(side) is not int or side not in (1, 2):
        raise ValueError("Expected an unsigned 32-bit seed and side 1 or 2")
    args = [work / "player", work / "policy.bin", seed, VISITS, TEACHER, 1, side]
    decisions = changed = 0
    total = 0.0
    with subprocess.Popen(list(map(str, args)), text=True, stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE) as proc:
        try:
            for line in proc.stdout:
                if line.startswith("game "):
                    _, done, plies, margin, _, _ = line.split()
                    if proc.wait(timeout=10):
                        raise RuntimeError(f"Player failed on game {seed}")
                    win = (float(margin) > 0) == (side == 1) if int(done) else None
                    return dict(seed=seed, side=side, decisions=decisions, moves_changed=changed,
                                reward=total / decisions if decisions else 0.0,
                                win=win, plies=int(plies))
                if not line.startswith("position "):
                    raise ValueError("Expected a position from the Go bridge")
                pos = engine.position(line, proc.stdout)
                if pos.target or pos.peak or any(pos.labels) or pos.ply % 2 != side - 1:
                    raise ValueError("Unexpected labels or color before move commitment")
                action = choose()
                if type(action) is not int or not 0 <= action < len(_RULES):
                    raise ValueError("Expected a valid Go rule index")
                move = engine.choose(pos, _RULES[action])
                changed += int(move != engine.choose(pos, engine.by_visits))
                print(pos.moves[move], file=proc.stdin, flush=True)
                tag, hits, peak = proc.stdout.readline().split()
                if tag != "reward" or int(peak) <= 0 or not 0 <= int(hits) <= int(peak):
                    raise ValueError("Invalid teacher reward")
                reward = int(hits) / int(peak)
                observe(reward)
                decisions += 1
                total += reward
            raise RuntimeError(f"Missing final score on game {seed}")
        finally:
            if proc.poll() is None:
                proc.kill()
