"""Continue from a trusted private snapshot and score a new stream offline."""
import argparse
import fcntl
from hashlib import sha256
import json
import os
from pathlib import Path
import signal
import tempfile

from .client import Client
from .run import stop


def advance(seed, variant, source, world, previous, destination):
    if destination.exists():
        raise FileExistsError(destination)
    # Atomic, no-clobber publication. Never replace the predecessor.
    base = previous.read_bytes() if previous else b""
    if previous and not base:
        raise ValueError("Empty input checkpoint")
    with Client(seed, base, variant=variant) as session:
        before = session.stats()["lived"]
        raw = steps = size = 0
        with source.open("rb") as stream:
            while chunk := stream.read(4096):
                outcome = session.score(chunk, world)
                size += len(chunk)
                raw += outcome["raw_bits"]
                steps += outcome["steps"]
        if not size:
            raise ValueError("Empty observation stream")
        state = session.snapshot()
        info = session.stats()
        if info["lived"] != before + size * 8:
            raise RuntimeError("Incorrect lifetime")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=destination.parent) as tmp:
        tmp.write(state)
        tmp.flush()
        os.fsync(tmp.fileno())
        os.link(tmp.name, destination)
    return dict(seed=seed, variant=variant, world=world, bytes=size, raw_bits=raw,
                native_steps=steps, state_sha256=sha256(state).hexdigest(), publisher=info)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--world", type=int, required=True, help="Stable private slot, from 0 to 47")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--variant", choices=("first", "pooled", "rate"), required=True)
    parser.add_argument("--load", type=Path, help="Trusted checkpoint of the same seed and variant")
    parser.add_argument("--save", type=Path, required=True)
    args = parser.parse_args()
    signal.signal(signal.SIGTERM, stop)
    Path("local").mkdir(exist_ok=True)
    with Path("local/comparison.lock").open("a+") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        lock.seek(0)
        lock.truncate()
        print(os.getpid(), file=lock, flush=True)
        print(json.dumps(advance(args.seed, args.variant, args.source, args.world,
                                 args.load, args.save), sort_keys=True))
