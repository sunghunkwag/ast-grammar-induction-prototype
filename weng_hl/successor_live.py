"""Paired, closed-loop tests of the third-generation memory variant."""

from argparse import ArgumentParser
from pathlib import Path

from .meta_rollout import play_go, play_pen
from .successor import CENTER
from .successor_bench import frozen, write

ARMS = ("source", "fixed", "fixed65")


def programs(row):
    family = row["families"]["memory"]
    return dict(programs=dict(source=family["recursive"]["grandchild"]["genes"],
                              fixed=family["fixed"]["grandchild"]["genes"],
                              fixed65=CENTER))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--models", type=Path, required=True)
    parser.add_argument("--upstream", type=Path, required=True)
    parser.add_argument("--target", choices=("unitree", "go"), required=True)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    rows, hashes = frozen(args.models)
    if len(rows) < 16 or not 1 <= args.workers <= 32:
        parser.error("Require at least sixteen trained families and 1..32 workers")
    hand = args.target == "unitree"
    origin = "go" if hand else "unitree"
    procedures = [programs(r[origin]) for r in rows[:16]]
    start = 1812000 if hand else 1811000
    if hand:
        audit = play_pen(args.upstream, procedures, start, args.workers, ARMS)
    else:
        audit = play_go(args.upstream, procedures, start, args.workers, 4, ARMS)
    write(args.output, dict(models=hashes, source=origin, target=args.target,
                            seeds=[r[origin]["seed"] for r in rows[:16]], start=start,
                            procedures=procedures, audit=audit))
    print(audit["pass_rate" if hand else "win_rate"])


if __name__ == "__main__":
    main()
