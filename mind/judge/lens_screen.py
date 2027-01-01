"""Hindsight bounds on fixed home trajectories. No choices return to the learner."""
import csv
from hashlib import sha256
from math import fsum
from pathlib import Path
from struct import Struct
import time

from compare import cpu
from judge.oracle import _donors
from judge.referee import Session, _BITS, _LOSS, _U16, _U32

_BINARY = Path("build/lens_screen")
_PACKET = Struct("<268H")
_BASE_BYTES = 12 * _U16.size


def _reference(seed):
    def first_generation(name):
        with (Path("trust/results") / name).open(newline="", encoding="utf-8") as f:
            return [r for r in csv.DictReader(f)
                    if int(r["seed"]) == seed and int(r["generation"]) == 1]

    state, = first_generation("states.csv")
    rows = first_generation("donors.csv")
    if sorted(int(r["world"]) for r in rows) != list(range(9)):
        raise ValueError(f"Missing or duplicate trust donor for seed {seed}")
    return {int(r["world"]): r for r in rows}, state["state_sha256"]


def _best(costs, size):
    """Choose a single mask per nonoverlapping window after all scores are fixed."""
    return fsum(min(map(fsum, zip(*costs[i:i+size])))
                for i in range(0, len(costs), size))


def _score(session, data, seed, world, ref):
    program = session.start(world)
    trace, masks = sha256(), sha256()
    transfer, joint, costs = [], [], []
    steps = 0
    for byte in data:
        for bit in _BITS[byte]:
            # Session.predict consumes the first uint16 and marks the bit pending.
            q = session.predict()
            wire = _U16.pack(q) + session._read(_PACKET.size - _U16.size)
            packet = _PACKET.unpack(wire)
            if not all(packet) or packet[12] != packet[7]:
                session._fail("Invalid lens packet or changed zero-mask forecast")
            trace.update(wire[:_BASE_BYTES])
            masks.update(wire[_BASE_BYTES:])
            losses = [_LOSS[p if bit else 65536-p] for p in packet]
            joint.append(losses[0])
            transfer.append(losses[7])
            costs.append(losses[12:])
            steps += session.observe(bit)

    transfer_bits, joint_bits = fsum(transfer), fsum(joint)
    if (steps != 32*2048 or steps != int(ref["steps"]) or program != int(ref["program_bits"])
            or trace.hexdigest() != ref["trace_sha256"]
            or transfer_bits != float(ref["transfer"]) or joint_bits != float(ref["joint"])):
        raise ValueError(f"Trust baseline mismatch for seed {seed}, donor {world}")
    row = dict(seed=seed, world=world, transfer=transfer_bits, joint=joint_bits,
               best_bit=fsum(map(min, costs)), best_byte=_best(costs, 8),
               best_block=_best(costs, 256), best_world=_best(costs, 2048),
               trace_sha256=trace.hexdigest(), mask_sha256=masks.hexdigest())
    return row, steps


def measure(seed):
    """Score nine consecutive 256-byte donor prefixes in one fresh lifetime."""
    start, used = time.monotonic(), cpu()
    refs, expected_state = _reference(seed)
    streams = _donors()
    if len(streams) != 9 or any(len(data) != 256 for data in streams):
        raise ValueError("Unexpected home panel")
    rows, steps = [], 0
    with Session(_BINARY, seed, 8) as session:
        session._program_bits = 3456
        session._step_count = 32
        session._step_wire = _U32.pack(session._step_count)
        for world, data in enumerate(streams):
            row, count = _score(session, data, seed, world, refs[world])
            rows.append(row)
            steps += count
        state = sha256(session.snapshot()).hexdigest()
    if state != expected_state:
        raise ValueError(f"Trust generation-one state mismatch for seed {seed}")
    work = dict(seed=seed, steps=steps, cpu_seconds=cpu()-used,
                wall_seconds=time.monotonic()-start, state_sha256=state)
    return rows, work
