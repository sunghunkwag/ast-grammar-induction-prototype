"""Development donors only. Estimate the ceiling from reweighting fixed live predictions."""
import argparse
import csv
from hashlib import sha256
import json
import math
from pathlib import Path
from struct import Struct
import time

from .referee import Session, ProtocolError


WIDTH, LENGTH = 8, 256
DONORS, SEEDS = range(9), range(1, 17)
_FLOAT = Struct("<f")


def quantize(value):
    """Match the native clip(p * 65536.f + .5f, 1, 65535) followed by truncation."""
    if not 0 <= value <= 1:
        raise ProtocolError("Invalid resident probability")
    # Scaling by a power of two is exact. The final addition rounds to binary32.
    rounded, = _FLOAT.unpack(_FLOAT.pack(value * 65536 + 0.5))
    return max(1, min(65535, int(rounded)))


def _costs(bit, mixture, residents):
    """The true bit selects an extremum in the judge, after all votes are fixed."""
    best = max(residents) if bit else min(residents)
    return (16 - math.log2(mixture if bit else 65536 - mixture),
            16 - math.log2(best if bit else 65536 - best))


class TraceSession(Session):
    """The child produces an extra vector on each P but receives only normal commands."""

    def score(self, data, world):
        program = self.start(world)
        votes = Struct(f"<{self.width}f")
        baseline, oracle = [], []
        steps = 0
        for byte in data:
            for j in range(7, -1, -1):
                mixture = self.predict()
                resident = tuple(map(quantize, votes.unpack(self._read(votes.size))))
                bit = (byte >> j) & 1
                ordinary, cheapest = _costs(bit, mixture, resident)
                baseline.append(ordinary)
                oracle.append(cheapest)
                steps += self.observe(bit)
        mixture_bits, oracle_bits = math.fsum(baseline), math.fsum(oracle)
        tariff = program + steps / 65536
        return dict(world=world, bytes=len(data), program_bits=program, steps=steps,
                    raw_bits=mixture_bits, charged_bits=mixture_bits + tariff,
                    oracle_raw_bits=oracle_bits, oracle_charged_bits=oracle_bits + tariff)


def totals(rows):
    result = {field: math.fsum(r[field] for r in rows)
              for field in ("raw_bits", "charged_bits", "oracle_raw_bits", "oracle_charged_bits")}
    result.update({field: sum(r[field] for r in rows) for field in ("program_bits", "steps", "bytes")})
    result["step_bits"] = result["steps"] / 65536
    result["raw_ceiling_pct"] = 100 * (1 - result["oracle_raw_bits"] / result["raw_bits"])
    result["charged_ceiling_pct"] = 100 * (1 - result["oracle_charged_bits"] / result["charged_bits"])
    return result


def _donors():
    with Path("worlds/manifest.tsv").open() as source:
        manifest = {int(d["id"]): d for d in csv.DictReader(source, delimiter="\t")
                    if int(d["id"]) in DONORS}
    streams = []
    for i in DONORS:
        data = Path(f"worlds/data/{i:02d}.bin").read_bytes()
        if (manifest[i]["split"] != "donor" or len(data) < LENGTH
                or sha256(data).hexdigest() != manifest[i]["sha256"]):
            raise ValueError(f"Unexpected donor data for world {i}")
        streams.append(data[:LENGTH])
    return streams


def measure():
    start = time.monotonic()
    streams = _donors()
    trace = Path("build/trace")
    digest = sha256(trace.read_bytes()).hexdigest()
    rows, states = [], {}
    for seed in SEEDS:
        with TraceSession(trace, seed, WIDTH) as learner:
            learner.configure(0)
            for world in DONORS:
                rows.append(dict(seed=seed, **learner.score(streams[world], world)))
            states[str(seed)] = sha256(learner.snapshot()).hexdigest()
    if sha256(trace.read_bytes()).hexdigest() != digest:
        raise RuntimeError("Trace executable changed during measurement")
    total = totals(rows)
    return dict(width=WIDTH, mode="shared", generation=1, bytes_per_world=LENGTH,
                trace_sha256=digest, donor_prefix_sha256=[sha256(d).hexdigest() for d in streams],
                state_sha256=states, rows=rows, total=total,
                first_six=totals([r for r in rows if r["world"] < 6]),
                by_world=[totals([r for r in rows if r["world"] == w]) for w in DONORS],
                below_two_percent=total["charged_ceiling_pct"] < 2,
                scope="Hindsight choice of one resident per bit on fixed home trajectories. "
                      "Both scores pay the same program and step charges. No selector cost is charged. "
                      "The outcome cannot be used for live routing. This bounds reweighting fixed "
                      "predictions only. A different hiring rule could change future learning.",
                wall_seconds=time.monotonic() - start)


def verify_jobs(result, jobs):
    """Require exact equality with the ordinary deployed run, including state bytes."""
    expected = {(seed, world) for seed in SEEDS for world in DONORS}
    rows = {(r["seed"], r["world"]): r for r in result["rows"]}
    if set(rows) != expected or len(rows) != len(result["rows"]):
        raise ValueError("Missing or duplicate oracle rows")
    seen = set()
    for job in jobs:
        if job["mode"] != "shared" or job["generation"] != 1:
            continue
        seed = job["seed"]
        if seed not in SEEDS or result["state_sha256"][str(seed)] != job["state_sha256"]:
            raise ValueError("Donor states differ")
        for world, reference in enumerate(job["rows"][:len(DONORS)]):
            key = (seed, world)
            if key in seen:
                raise ValueError("Duplicate comparison job")
            seen.add(key)
            for field in ("world", "bytes", "steps", "program_bits", "raw_bits", "charged_bits"):
                if reference[field] != rows[key][field]:
                    raise ValueError(f"Mixture mismatch for {key} in {field}")
    if seen != expected:
        raise ValueError("Incomplete shared generation 1 jobs")
    if totals(result["rows"]) != result["total"]:
        raise ValueError("Oracle totals disagree with the measured rows")
    return dict(verified=True, matched_rows=len(seen), matched_snapshots=len(SEEDS),
                ordinary_charged_bits=result["total"]["charged_bits"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", type=Path, help="Read a completed comparison checkpoint instead of measuring")
    args = parser.parse_args()
    output = Path("build/oracle.json")
    if args.verify:
        from checkpoint import load
        result = verify_jobs(json.loads(output.read_text()), load(args.verify)[1]["jobs"])
    else:
        report = measure()
        output.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
        result = {k: report[k] for k in ("total", "first_six", "below_two_percent", "scope", "wall_seconds")}
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
