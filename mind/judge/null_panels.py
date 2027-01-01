"""One hundred separate no-op decisions with paired real donor byte streams."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import random
import struct
import time

from .controls import paired_guard
from .referee import Session


PANELS, PIECES, CUT, WIDTH = 100, 100, 50, 4


def _digest(data):
    return hashlib.sha256(data).hexdigest()


def excerpts(donors):
    """Balance donors. Reserve adjacent, disjoint bytes for the suffix intervention."""
    if len(donors) != 6:
        raise ValueError("Expected exactly six public donor streams")
    span = PIECES + (PIECES - CUT)
    rng = random.Random(3117)
    for world, data in enumerate(donors):
        offsets = list(range(0, len(data) - span + 1, span))
        rng.shuffle(offsets)
        for panel in range(world, PANELS, 6):
            while offsets:
                offset = offsets.pop()
                base = data[offset:offset + PIECES]
                altered = base[:CUT] + data[offset + PIECES:offset + span]
                if base != altered:
                    yield panel, world, offset, base, altered
                    break
            else:
                raise ValueError(f"Insufficient distinct suffixes in donor {world}")


def byte_costs(data, score):
    """Reconstruct charged costs independently without resetting prediction state."""
    if (not data or len(data) != score["bytes"] or len(score["probs"]) != 8 * len(data)
            or score["steps"] != 16 * WIDTH * len(data) or score["program_bits"] != 128 * WIDTH):
        raise ValueError("Incorrect trace size or tariff")
    fixed = 128 * WIDTH / len(data) + 16 * WIDTH / 65536
    probs = iter(score["probs"])
    costs = []
    for byte in data:
        losses = []
        for i in range(7, -1, -1):
            p = next(probs) / 65536
            losses.append(-math.log2(p if (byte >> i) & 1 else 1 - p))
        costs.append(math.fsum(losses) + fixed)
    if not math.isclose(math.fsum(costs), score["charged_bits"], rel_tol=1e-13):
        raise ValueError("By-byte charges disagree with the external judge")
    return costs


def _causal_prefix(base, altered, original, counterfactual):
    for i, (left, right) in enumerate(zip(base, altered, strict=True)):
        if left != right:
            # A prediction for the first differing bit also precedes its reveal.
            n = 8 * i + 9 - (left ^ right).bit_length()
            if len(original) < n or original[:n] != counterfactual[:n]:
                raise ValueError("A future bit changed an earlier prediction")
            return n
    raise ValueError("Suffix did not change")


def _decision(binary, panel, world, offset, base, altered):
    seed = 77000 + panel

    def run(data, pipeline):
        with Session(binary, seed, WIDTH) as session:
            return session.score(data, world, trace=True, pipelined=pipeline)

    reference = run(base, False)
    candidate = run(base, True)
    changed = run(altered, True)
    n = _causal_prefix(base, altered, candidate["probs"], changed["probs"])
    a = byte_costs(base, reference)
    b = byte_costs(base, candidate)
    gains = [x - y for x, y in zip(a, b, strict=True)]
    verdict = paired_guard(gains)
    return dict(panel=panel, seed=seed, world=world, offset=offset, checked_prefix_bits=n,
                reference_bits=reference["charged_bits"], candidate_bits=candidate["charged_bits"],
                identical_predictions=reference["probs"] == candidate["probs"],
                gains_sha256=_digest(struct.pack(f"<{PIECES}d", *gains)), **verdict)


def measure(binary, folder):
    start = time.monotonic()
    identity = _digest(binary.read_bytes())
    donors = [(folder / f"{i:02}.bin").read_bytes() for i in range(6)]
    rows = [_decision(binary, *job) for job in excerpts(donors)]
    rows.sort(key=lambda r: r["panel"])
    if identity != _digest(binary.read_bytes()):
        raise RuntimeError("Learner changed during measurement")
    accepted = sum(r["accepted"] for r in rows)
    passed = len(rows) == PANELS and not accepted and all(
        r["identical_predictions"] and r["ties"] == PIECES and r["one_sided_p"] == 1
        and r["checked_prefix_bits"] > CUT * 8 for r in rows)
    return dict(passed=passed, binary_sha256=identity, donor_sha256=list(map(_digest, donors)),
                decisions=len(rows), false_accepts=accepted, paired_bytes=sum(r["pairs"] for r in rows),
                causal_checks=len(rows), width=WIDTH, program_bits_per_panel=128 * WIDTH,
                steps_per_byte=16 * WIDTH, suffix_offset=CUT, alternate_start=PIECES,
                scope="Protocol calibration only. Consecutive observations share learner history.",
                elapsed_seconds=time.monotonic() - start, panels=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, default=Path("build/learner"))
    parser.add_argument("--data", type=Path, default=Path("worlds/data"))
    parser.add_argument("--out", type=Path, default=Path("build/null_panels.json"))
    args = parser.parse_args()
    result = measure(args.binary, args.data)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, separators=(",", ":"), allow_nan=False) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k != "panels"}, indent=2))
    if not result["passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
