"""Rebuild seed 16 from birth and compare every continuation digest, offline."""
import csv
import json
from hashlib import sha256
from pathlib import Path
import time

from compare import BINARY, WIDTH, cpu, digest, inputs
from judge.referee import Session
from lifetime import EXTENSION
from life_report import verify_visits


def verify():
    start, used = time.monotonic(), cpu()
    streams = inputs()
    streams.update(inputs(EXTENSION))
    path = Path("results/lifetime.csv")
    meta = json.loads(Path("results/lifetime.json").read_text())
    if (digest(path) != meta["csv_sha256"] or digest(BINARY) != meta["files"][str(BINARY)]
            or digest(EXTENSION) != meta["extension_sha256"] or meta["seed"] != 16):
        raise ValueError("Unexpected binary, manifest or evidence")
    with path.open() as f:
        ledger = [{k:(v if k in ("kind","split","chunk_sha256","state_sha256")
                      else float(v) if "bits" in k else int(v)) for k,v in r.items()}
                  for r in csv.DictReader(f)]
    verify_visits(ledger)
    steps = 0
    # No checkpoint bytes enter this reconstruction. Keep the same process
    # across all 48 visits, unlike the original per-visit restores.
    with Session(BINARY,16,WIDTH) as s:
        s.configure(0)
        for start_byte in (0,256):
            for w in range(9):
                steps += s.score(streams[w][start_byte:start_byte+256],w)["steps"]
        if sha256(s.snapshot()).hexdigest() != meta["inherited_state_sha256"]:
            raise ValueError("Donor reconstruction mismatch")
        for row in ledger:
            w, offset = row["world"], row["start"]
            data = streams[w][offset:offset+row["bytes"]]
            if sha256(data).hexdigest() != row["chunk_sha256"]:
                raise ValueError("Unexpected stream segment")
            score = s.score(data,w)
            if any(row[k] != v for k,v in score.items()):
                raise ValueError("Score or price mismatch")
            steps += score["steps"]
            state = sha256(s.snapshot()).hexdigest()
            if state != row["state_sha256"]:
                raise ValueError(f'State mismatch in round {row["round"]}, world {w}')
    if state != meta["state_sha256"] or steps != meta["lifetime_observed_bits"]*2*WIDTH:
        raise ValueError("Final state or work mismatch")
    return dict(verified=True, seed=16, visits=len(ledger), state_sha256=state,
                donor_state_sha256=meta["inherited_state_sha256"], binary=digest(BINARY),
                steps=steps, ledger_sha256=digest(path), cpu_seconds=cpu()-used,
                wall_seconds=time.monotonic()-start)


if __name__ == "__main__":
    print(json.dumps(verify(),indent=2))
