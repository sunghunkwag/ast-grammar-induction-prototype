"""Score independent address banks on nine public donor visits."""
import csv
from hashlib import sha256
from math import fsum
from pathlib import Path
from struct import Struct
import time

from compare import cpu
from judge.oracle import _donors
from judge.referee import Session, _BITS, _LOSS, _U16, _U32

_BINARY = Path("build/fusion_screen")
_GROUPS = ("multi", "recent", "shuffled", "uniform")
_BANKS = 1 + 32 * len(_GROUPS)
_PACKET = Struct("<130H")
_PAIR = Struct("<HH")


def _reference(seed):
    with Path("hiring/results/donors.csv").open(encoding="utf-8", newline="") as f:
        rows = [r for r in csv.DictReader(f)
                if int(r["seed"]) == seed and int(r["generation"]) == 1]
    if sorted(int(r["world"]) for r in rows) != list(range(9)):
        raise ValueError(f"Missing or duplicate hiring donor for seed {seed}")
    return {int(r["world"]): r for r in rows}


def _addresses(session, world):
    session._write(b"A")
    raw = session._read(_BANKS * 64)
    banks = [raw[i:i+64] for i in range(0, len(raw), 64)]
    if world < 2:
        if banks.count(banks[0]) != _BANKS:
            session._fail("Address banks differ before two donor visits")
        return raw
    for group, name in enumerate(_GROUPS):
        start = 1 + 32 * group
        alternatives = banks[start:start+32]
        if len(set(alternatives)) != 32 or banks[0] in alternatives:
            session._fail(f"Duplicate or baseline address bank in {name}")
        for bank in alternatives:
            for i in range(8):
                program = bank[8*i:8*i+8]
                taps = program[:i]
                # Unused taps and the final gate byte must all be zero.
                if (len(set(taps)) != i or any(t < 1 or t > 64 for t in taps)
                        or any(program[i:])):
                    session._fail(f"Invalid {name} address program for neuron {i}")
    return raw


def _visit(session, seed, world, data, ref):
    session.start(world)
    addresses = _addresses(session, world)
    trace, panel = sha256(), sha256()
    costs = [[] for _ in range(_BANKS)]
    steps = 0
    for byte in data:
        for bit in _BITS[byte]:
            # The first uint16 is the hiring forecast. Its legacy vote comes last.
            q = session.predict()
            wire = _U16.pack(q) + session._read(_PACKET.size - _U16.size)
            packet = _PACKET.unpack(wire)
            if not all(packet):
                session._fail("Invalid fusion forecast")
            predictions = packet[:-1]
            if world < 2 and predictions.count(q) != _BANKS:
                session._fail("Forecasts differ before two donor visits")
            trace.update(_PAIR.pack(q, packet[-1]))
            panel.update(wire)
            for values, p in zip(costs, predictions, strict=True):
                values.append(_LOSS[p if bit else 65536-p])
            steps += session.observe(bit)

    losses = list(map(fsum, costs))
    if trace.hexdigest() != ref["trace_sha256"] or losses[0] != float(ref["raw_bits"]):
        raise ValueError(f"Hiring baseline mismatch for seed {seed}, donor {world}")
    row = dict(seed=seed, world=world, full=losses[0], trace_sha256=trace.hexdigest(),
               panel_sha256=panel.hexdigest(), address_sha256=sha256(addresses).hexdigest(),
               mask_losses=losses)
    return row, steps, addresses


def measure(seed):
    """Return scored visits, measured work and the raw address panels in visit order."""
    if type(seed) is not int or seed not in range(1, 17):
        raise ValueError("Expected a home seed from 1 to 16")
    start, used = time.monotonic(), cpu()
    refs = _reference(seed)
    streams = _donors()
    if len(streams) != 9 or any(len(data) != 256 for data in streams):
        raise ValueError("Unexpected home panel")
    rows, steps, addresses = [], 0, []
    with Session(_BINARY, seed, 8) as session:
        session._program_bits = 1536
        session._step_count = 16 * _BANKS
        session._step_wire = _U32.pack(session._step_count)
        for world, data in enumerate(streams):
            row, count, raw = _visit(session, seed, world, data, refs[world])
            rows.append(row)
            steps += count
            addresses.append(raw)
    if steps != 9 * 2048 * 16 * _BANKS:
        raise ValueError("Fusion screen step count mismatch")
    work = dict(seed=seed, steps=steps, cpu_seconds=cpu()-used,
                wall_seconds=time.monotonic()-start)
    return rows, work, addresses
