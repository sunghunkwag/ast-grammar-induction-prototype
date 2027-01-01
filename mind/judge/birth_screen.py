"""Measure home-only hindsight choices among 256 distinct birth trajectories."""
import csv
from hashlib import sha256
from math import fsum
from pathlib import Path
from struct import Struct
import time

from compare import cpu
from judge.oracle import _donors
from judge.referee import Session, _BITS, _LOSS, _U16, _U32

_BINARY = Path("build/birth_screen")
_PACKET = Struct("<257H")
_PAIR = Struct("<HH")
_MASKS = 256


def _reference(seed):
    with Path("hiring/results/donors.csv").open(encoding="utf-8", newline="") as f:
        rows = [r for r in csv.DictReader(f)
                if int(r["seed"]) == seed and int(r["generation"]) == 1]
    if sorted(int(r["world"]) for r in rows) != list(range(9)):
        raise ValueError(f"Missing or duplicate hiring donor for seed {seed}")
    return {int(r["world"]): r for r in rows}


def _visit(session, seed, world, data, ref):
    session.start(world)
    trace, panel = sha256(), sha256()
    costs = [[] for _ in range(_MASKS)]
    steps = 0
    for byte in data:
        for bit in _BITS[byte]:
            # The normal prediction call reads mask zero and marks a pending bit.
            q = session.predict()
            wire = _U16.pack(q) + session._read(_PACKET.size - _U16.size)
            packet = _PACKET.unpack(wire)
            if not all(packet):
                session._fail("Invalid birth forecast")
            masks = packet[:-1]
            if world == 0 and masks.count(q) != _MASKS:
                session._fail("Birth masks disagree before any donor experience")
            trace.update(_PAIR.pack(q, packet[-1]))
            panel.update(wire)
            for values, p in zip(costs, masks, strict=True):
                values.append(_LOSS[p if bit else 65536-p])
            steps += session.observe(bit)

    # Select only after each mask has paid for the whole visit on its own path.
    losses = list(map(fsum, costs))
    if trace.hexdigest() != ref["trace_sha256"] or losses[0] != float(ref["raw_bits"]):
        raise ValueError(f"Hiring baseline mismatch for seed {seed}, donor {world}")
    best = min(losses)
    row = dict(seed=seed, world=world, full=losses[0], best=best, local=losses[255],
               winning_mask=losses.index(best), trace_sha256=trace.hexdigest(),
               panel_sha256=panel.hexdigest(), mask_losses=losses)
    return row, steps


def measure(seed):
    """Score the nine 256-byte donor prefixes in one sandboxed lifetime."""
    if type(seed) is not int or seed not in range(1, 17):
        raise ValueError("Expected a home seed from 1 to 16")
    start, used = time.monotonic(), cpu()
    refs = _reference(seed)
    streams = _donors()
    if len(streams) != 9 or any(len(data) != 256 for data in streams):
        raise ValueError("Unexpected home panel")
    rows, steps = [], 0
    with Session(_BINARY, seed, 8) as session:
        session._program_bits = 1536
        session._step_count = 16 * _MASKS
        session._step_wire = _U32.pack(session._step_count)
        for world, data in enumerate(streams):
            row, count = _visit(session, seed, world, data, refs[world])
            rows.append(row)
            steps += count
    if steps != 9 * 2048 * 16 * _MASKS:
        raise ValueError("Birth screen step count mismatch")
    work = dict(seed=seed, steps=steps, cpu_seconds=cpu()-used,
                wall_seconds=time.monotonic()-start)
    return rows, work
