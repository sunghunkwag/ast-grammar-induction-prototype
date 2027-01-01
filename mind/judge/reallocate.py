"""A single cold learner may spend all historical steps replaying past target bytes."""
import csv
from hashlib import sha256
import json
from math import fsum, log2
from pathlib import Path
import time

from compare import BINARY, WIDTH, calibrations, cpu, digest, lock
from .referee import Session
from .oracle import SEEDS

TARGETS = range(9,15)
LENGTH = 200
BLOCK = 8


def schedule(fresh, generation):
    """Emit the continuous stream to the external scorer and a private loss mask."""
    if generation not in (1,2) or len(fresh) != LENGTH:
        raise ValueError("Wrong generation or target size")
    seen = b""
    tape, mask = bytearray(), bytearray()
    for start in range(0,LENGTH,BLOCK):
        chunk = fresh[start:start+BLOCK]
        tape.extend(chunk)
        mask.extend(b"\x01"*BLOCK)
        seen += chunk
        if len(seen) < LENGTH:
            budget = 96*generation
            repeat = (seen*((budget+len(seen)-1)//len(seen)))[-budget:]
            tape.extend(repeat)
            mask.extend(bytes(budget))
    return bytes(tape), bytes(mask)


def split_loss(tape, mask, votes):
    if len(tape) != len(mask) or len(votes) != 8*len(tape) or sum(mask) != LENGTH:
        raise ValueError("Wrong trace size")
    parts = [[],[]]
    for i,byte in enumerate(tape):
        out = parts[mask[i]]
        for k in range(8):
            p = votes[8*i+k]
            out.append(16-log2(p if byte & (128 >> k) else 65536-p))
    return fsum(parts[1]), fsum(parts[0]), fsum(parts[0]+parts[1])


def run():
    with lock():
        files = calibrations()
        published = json.loads(Path("results/summary.json").read_text())
        if files != published["files"]:
            raise RuntimeError("Use the same learner, data and judge as the paired comparison")
        with Path("worlds/manifest.tsv").open() as f:
            sources = {int(r["id"]):r for r in csv.DictReader(f,delimiter="\t")}
        targets = {}
        for w in TARGETS:
            path = Path(f"worlds/data/{w:02d}.bin")
            if sources[w]["split"] != "newcomer" or digest(path) != sources[w]["sha256"]:
                raise ValueError("Development target mismatch")
            targets[w] = path.read_bytes()[:LENGTH]
        dest = Path("build/reallocation.csv")
        with dest.open("w",newline="") as out:
            writer = None
            for s in SEEDS:
                for g in (1,2):
                    for w in TARGETS:
                        start, used = time.monotonic(), cpu()
                        tape, mask = schedule(targets[w],g)
                        with Session(BINARY,s,WIDTH) as solo:
                            solo.configure(1)
                            row = solo.score(tape,w,trace=True)
                        fresh, replay, all_bits = split_loss(tape,mask,row.pop("probs"))
                        if (row["raw_bits"] != all_bits or row["bytes"] != LENGTH + 2304*g or
                                row["steps"] != (LENGTH + 2304*g)*16*WIDTH or
                                row["program_bits"] != WIDTH*128):
                            raise ValueError("Trace or step budget mismatch")
                        obs = dict(seed=s,generation=g,world=w,fresh_bytes=LENGTH,
                                   replay_bytes=len(tape)-LENGTH,steps=row["steps"],
                                   program_bits=row["program_bits"],fresh_loss=fresh,
                                   replay_loss=replay,total_loss=all_bits,
                                   charged_bits=fresh+row["program_bits"]+row["steps"]/65536,
                                   tape_sha256=sha256(tape).hexdigest(),
                                   cpu_seconds=cpu()-used,wall_seconds=time.monotonic()-start)
                        if writer is None:
                            writer = csv.DictWriter(out,fieldnames=list(obs),lineterminator="\n")
                            writer.writeheader()
                        writer.writerow(obs)
                        out.flush()
                    print("Scored", s, g, flush=True)
        if files != calibrations():
            raise ValueError("Source, judge or learner drift")


if __name__ == "__main__":
    run()
