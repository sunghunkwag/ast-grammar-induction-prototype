"""Audit the two development rounds without running or modifying the learner."""
import csv
from hashlib import sha256
import io
import json
import math
from pathlib import Path
import re
from struct import unpack_from

from checkpoint import load
from compare import BINARY, MANIFEST, WIDTH, digest
from lifetime import EXTENSION, N, PORTION, TARGET
from summarize import flatten


def verify_files(meta):
    paths = [Path("PLAN.md"), MANIFEST, BINARY, Path("compare.py"), Path("checkpoint.py"),
             Path("judge/referee.py"), Path("judge/controls.py"), Path("judge/null_panels.py"),
             *Path("core").glob("*.[ch]")]
    if (meta["files"] != {str(p): digest(p) for p in paths}
            or meta["driver"] != digest(Path("lifetime.py"))
            or meta["extension_sha256"] != digest(EXTENSION)):
        raise ValueError("Source, executable or manifest digest mismatch")
    worlds = {}
    for path, ids in ((MANIFEST, range(15)), (EXTENSION, range(15, N))):
        rows = list(csv.DictReader(path.read_text().splitlines(), delimiter="\t"))
        if [int(r["id"]) for r in rows] != list(ids):
            raise ValueError("Unexpected manifest order")
        for w, row in zip(ids, rows):
            data = Path(f"worlds/data/{w:02d}.bin").read_bytes()
            if len(data) != int(row["bytes"]) or sha256(data).hexdigest() != row["sha256"]:
                raise ValueError(f"Input digest mismatch at world {w}")
            worlds[w] = row["kind"], row["split"], data
    return worlds


def verify_visits(rows):
    if len(rows) != 2 * N:
        raise ValueError("Exactly two complete rounds are required")
    for i, row in enumerate(rows):
        turn, world = divmod(i, N)
        start = (512 if world < 9 else 200 if world < 15 else 0) + turn * PORTION
        steps = 8 * PORTION * 2 * WIDTH
        program = 128 * WIDTH
        if ((row["round"], row["world"], row["start"]) != (turn + 1, world, start)
                or (row["bytes"], row["steps"], row["program_bits"]) != (PORTION, steps, program)
                or not 0 <= row["raw_bits"] <= 128 * PORTION
                or row["charged_bits"] != row["raw_bits"] + program + steps / 65536
                or not re.fullmatch("[0-9a-f]{64}", row["state_sha256"])):
            raise ValueError(f"Invalid visit {i + 1}")


def verify_state(state, worlds, rows):
    # Version 1 x86-64 layout from core/mind.h. World begins with history and ticks.
    if len(state) != 176 + 48 * 67872:
        raise ValueError("Unexpected snapshot size")
    magic, version, seed, width, mode, current, lived, pubs = unpack_from("<6I2Q", state)
    if (magic, version, seed, width, mode, current) != (0x4D494E44, 1, 16, WIDTH, 0, N-1):
        raise ValueError("Wrong final learner")
    counts = [0] * 48
    counts[:9] = [512 * 8] * 9
    histories = [0] * 48
    for row in rows:
        w, start = row["world"], row["start"]
        chunk = worlds[w][2][start:start+PORTION]
        if len(chunk) != PORTION:
            raise ValueError("Input exhausted")
        histories[w] = int.from_bytes(chunk[-8:], "big")
        counts[w] += PORTION * 8
    for w in range(48):
        if unpack_from("<QQ", state, 176 + w * 67872) != (histories[w], counts[w]):
            raise ValueError(f"World history or observation count mismatch at {w}")
    if lived != sum(counts) or pubs != sum(n // 256 for n in counts):
        raise ValueError("Invalid lifetime counters")
    return lived, pubs


def verify_receipt(receipt, checkpoint_sha, size, state_sha, state_size):
    if (receipt["branch"] != "mind/live-state" or receipt["verified"] is not True
            or not re.fullmatch("[0-9a-f]{40}", receipt["commit"])
            or receipt["checkpoint_sha256"] != checkpoint_sha or receipt["compressed_bytes"] != size
            or receipt["state_sha256"] != state_sha or receipt["state_bytes"] != state_size
            or receipt["identical_next_predictions"] != 512 or receipt["identical_after_state"] is not True
            or not re.fullmatch("[0-9a-f]{64}", receipt["after_sha256"])
            or receipt["after_sha256"] == state_sha):
        raise ValueError("Continuation receipt mismatch")


def totals(rows):
    size = sum(r["bytes"] for r in rows)
    steps = sum(r["steps"] for r in rows)
    program = sum(r["program_bits"] for r in rows)
    raw = math.fsum(r["raw_bits"] for r in rows)
    charged = math.fsum(r["charged_bits"] for r in rows)
    if not math.isclose(charged, raw + program + steps/65536, rel_tol=1e-15):
        raise ValueError("Cumulative charge mismatch")
    return dict(visits=len(rows), bytes=size, observed_bits=8*size, steps=steps,
                program_bits=program, step_bits=steps/65536, raw_bits=raw, charged_bits=charged,
                raw_bits_per_byte=raw/size, charged_bits_per_byte=charged/size)


def main():
    state, meta = load(TARGET)
    worlds = verify_files(meta)
    flatten(meta["jobs"])  # Check all inherited comparison jobs in their declared order.
    dest = Path("results")
    inherited = json.loads((dest / "comparison-wake.json").read_text())
    if ((meta["seed"], meta["width"]) != (16, WIDTH)
            or meta["jobs"][-1]["state_sha256"] != inherited["state_sha256"]):
        raise ValueError("Unexpected donor checkpoint")
    rows = meta["life"]
    verify_visits(rows)
    lived, pubs = verify_state(state, worlds, rows)
    receipt = Path("build/continued-wake.json").read_bytes()
    state_sha = sha256(state).hexdigest()
    if rows[-1]["state_sha256"] != state_sha:
        raise ValueError("Final snapshot digest mismatch")
    verify_receipt(json.loads(receipt), digest(TARGET), TARGET.stat().st_size, state_sha, len(state))
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(["round", "world", "kind", "split", "start", "bytes", "raw_bits", "program_bits",
                     "steps", "step_bits", "charged_bits", "raw_bits_per_byte", "charged_bits_per_byte",
                     "chunk_sha256", "state_sha256"])
    for r in rows:
        name, split, data = worlds[r["world"]]
        chunk = data[r["start"]:r["start"] + PORTION]
        writer.writerow([r["round"], r["world"], name, split, r["start"], r["bytes"], r["raw_bits"],
                         r["program_bits"], r["steps"], r["steps"]/65536, r["charged_bits"],
                         r["raw_bits"]/PORTION, r["charged_bits"]/PORTION, sha256(chunk).hexdigest(),
                         r["state_sha256"]])
    table = output.getvalue().encode()
    report = dict(scope="Two consecutive development rounds. No sealed evaluation.",
                  seed=16, width=WIDTH, worlds=N, inherited_state_sha256=inherited["state_sha256"],
                  rounds=[dict(round=i+1, **totals(rows[i*N:(i+1)*N])) for i in range(2)],
                  total=totals(rows), lifetime_observed_bits=lived, lifetime_publications=pubs,
                  files=meta["files"], driver_sha256=meta["driver"], extension_sha256=meta["extension_sha256"],
                  csv_sha256=sha256(table).hexdigest(), receipt_sha256=sha256(receipt).hexdigest(),
                  **json.loads(receipt))
    (dest / "continued-wake.json").write_bytes(receipt)
    (dest / "lifetime.csv").write_bytes(table)
    (dest / "lifetime.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    print(json.dumps(report["rounds"], indent=2))


if __name__ == "__main__":
    main()
