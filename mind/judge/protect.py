"""Compare protected birth masks on unused portions of the nine home streams."""
import csv
from hashlib import sha256
from math import fsum
from pathlib import Path
from struct import Struct
import time

from checkpoint import load
from compare import cpu
from fusion.run import path
from judge.fusion import FusionSession
from judge.oracle import _donors
from judge.referee import Session, _BITS, _LOSS, _U16, _U32

_BINARY = Path("build/protect")
_PACKET = Struct("<139H")
_BASE = Struct("<12H")
_MASKS = 128


def _fragments():
    # The standard donor check returns just the first 256 bytes. Revalidate the
    # full files used for these later slices without opening any newcomer file.
    prefixes = _donors()
    with Path("worlds/manifest.tsv").open(encoding="utf-8", newline="") as f:
        hashes = {int(r["id"]): r["sha256"] for r in csv.DictReader(f, delimiter="\t")
                  if r["split"] == "donor" and int(r["id"]) in range(9)}
    fragments = []
    for w in range(9):
        data = Path(f"worlds/data/{w:02}.bin").read_bytes()
        if (len(data) < 1224 or sha256(data).hexdigest() != hashes[w]
                or not data.startswith(prefixes[w])):
            raise ValueError(f"Home stream mismatch for donor {w}")
        fragments.append(data[1024:1224])
    return fragments


def _states(seed):
    def record(study, generation):
        with Path(study, "results", "states.csv").open(encoding="utf-8", newline="") as f:
            row, = (r for r in csv.DictReader(f)
                    if int(r["seed"]) == seed and int(r["generation"]) == generation)
        return row

    g3, g4 = record("fusion", 3), record("fusion", 4)
    old, new = bytes.fromhex(g3["pool"]), bytes.fromhex(g4["pool"])
    matrix = bytes.fromhex(record("hiring", 4)["matrix_le_hex"])
    gate = bytes.fromhex(record("trust", 4)["gate_and_optimizer_le_hex"])
    if tuple(map(len, (old, new, matrix, gate))) != (256, 256, 64, 96):
        raise ValueError("Unexpected policy vector size")
    state, meta = load(path(seed))
    if meta["seed"] != seed or sha256(state).hexdigest() != g4["state_sha256"]:
        raise ValueError(f"Generation-four checkpoint mismatch for seed {seed}")
    return old + new + matrix + gate[:48], state


def _duplicates(g3, g4):
    """Bit i restores the complete older program in nonconstant slot i+1."""
    for bank in (g3, g4):
        for i in range(8):
            program = bank[8*i:8*i+8]
            if (len(set(program[:i])) != i or any(t < 1 or t > 64 for t in program[:i])
                    or any(program[i:])):
                raise ValueError(f"Invalid address in slot {i}")
    first, duplicates = {}, []
    for mask in range(_MASKS):
        bank = bytearray(g4)
        for i in range(7):
            if mask & (1 << i):
                start = 8 * (i+1)
                bank[start:start+8] = g3[start:start+8]
        representative = first.setdefault(bytes(bank), mask)
        if representative != mask:
            duplicates.append((mask, representative))
    return len(first), duplicates


def _visit(seed, world, data, compact, state):
    # Handle nine is an unused storage slot. Only the current home fragment
    # crosses either pipe and both processes are discarded after this visit.
    with FusionSession(seed, state, arm="pool") as reference:
        heads = reference.heads()
        if heads[0][:48] != compact[-48:]:
            raise ValueError("Joint trust coefficients differ from the published state")
        # The fork already reset the optimizers. Preserve only the four
        # learned coefficient vectors needed to reproduce all twelve votes.
        compact += b"".join(h[:48] for h in heads[1:4])
        ref = reference.score(data, 9)
        addresses = reference.addresses
        if reference.prior != compact[256:512] or ref["steps"] != 32 * len(data) * 8:
            raise ValueError("Invalid pool reference")
    steps = ref["steps"]
    trace, panel = sha256(), sha256()
    costs = [[] for _ in range(_MASKS)]
    with Session(_BINARY, seed, 8, state=compact) as session:
        session._program_bits = 5504
        session._step_count = 4096
        session._step_wire = _U32.pack(session._step_count)
        session.start(world)
        g3, g4 = session._read(64), session._read(64)
        if g4 != addresses:
            session._fail("Generation-four addresses differ from the reference")
        unique, duplicates = _duplicates(g3, g4)
        for byte in data:
            for bit in _BITS[byte]:
                q = session.predict()
                wire = _U16.pack(q) + session._read(_PACKET.size - _U16.size)
                packet = _PACKET.unpack(wire)
                if not all(packet) or any(packet[i] != packet[j] for i, j in duplicates):
                    session._fail("Invalid forecast or disagreement between identical banks")
                trace.update(_BASE.pack(q, *packet[_MASKS:]))
                panel.update(wire)
                for values, p in zip(costs, packet[:_MASKS], strict=True):
                    values.append(_LOSS[p if bit else 65536-p])
                steps += session.observe(bit)

    losses = list(map(fsum, costs))
    if trace.hexdigest() != ref["trace_sha256"] or losses[0] != ref["rates"]["joint"]["raw_bits"]:
        raise ValueError(f"Pool trace mismatch for seed {seed}, donor {world}")
    best = min(losses)
    row = dict(seed=seed, world=world, full=losses[0], old=losses[-1], best=best,
               winning_mask=losses.index(best), unique_banks=unique, g3_hex=g3.hex(),
               g4_hex=g4.hex(), trace_sha256=trace.hexdigest(), panel_sha256=panel.hexdigest(),
               mask_losses=losses)
    return row, steps


def measure(seed):
    if type(seed) is not int or seed not in range(1, 17):
        raise ValueError("Expected a home seed from 1 to 16")
    start, used = time.monotonic(), cpu()
    compact, state = _states(seed)
    rows, steps = [], 0
    for world, data in enumerate(_fragments()):
        row, count = _visit(seed, world, data, compact, state)
        rows.append(row)
        steps += count
    if steps != 9 * 1600 * (4096 + 32):
        raise ValueError("Incomplete mask or reference work")
    work = dict(seed=seed, steps=steps, cpu_seconds=cpu()-used, wall_seconds=time.monotonic()-start)
    return rows, work
