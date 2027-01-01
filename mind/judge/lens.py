"""Score simultaneous lens and reference predictions before each disclosure."""
from hashlib import sha256
from math import fsum
from pathlib import Path
from struct import Struct

from judge.referee import Session, _BITS, _LOSS, _U32
from trust.stats import PROGRAM_BITS

BINARY = Path("build/lens")
HEADS = ("geometry", "credit", "memory", "geometry_reset", "credit_reset", "memory_reset",
         "geometry_frozen", "credit_frozen", "memory_frozen", "half")
_SLOTS = {**dict(zip(HEADS, range(12, 22), strict=True)), "joint": 0, "transfer": 7, "cold": 8}
_PACKET = Struct("<22H")
_TRUST = Struct("<12H")
_NEXT = Struct("<I22H")
_PAIR = Struct("<HH")
_COUNTERS = Struct("<II")


class LensSession(Session):
    def __init__(self, seed, state=b"", *, fork=False, replay=0):
        if replay not in range(5) or (replay and (state or not fork)):
            raise ValueError("Invalid solo replay")
        super().__init__(BINARY, seed, 8, state)
        self._program_bits = PROGRAM_BITS
        self._step_count = 32
        self._step_wire = _U32.pack(self._step_count)
        try:
            if fork:
                self._write(b"F" + _U32.pack(replay))
            self._write(b"J")
            self.replay, self.fresh = _COUNTERS.unpack(self._read(_COUNTERS.size))
            if (self.replay > 4 or self.fresh > 1600 or (self.fresh and not self.replay)
                    or (not state and (self.replay != replay or self.fresh))):
                self._fail("Invalid replay ledger")
        except BaseException:
            self._dispose()
            raise

    def heads(self):
        self._write(b"G")
        return [self._read(96) for _ in range(9)]

    def predict(self):
        raise NotImplementedError("Use score for a multi-forecast stream")

    def observe(self, bit):
        raise NotImplementedError("Use score for a multi-forecast stream")

    def score(self, data, world, trace=False, *, pipelined=True):
        if not isinstance(data, bytes) or not data:
            raise ValueError("Expected nonempty bytes")
        remaining = 8 * len(data)
        if self.replay and self.fresh + remaining > 1600:
            raise ValueError("Replay exceeds 200 fresh bytes")
        program = self.start(world)
        self._write(b"P")
        packet = _PACKET.unpack(self._read(_PACKET.size))
        steps = 0
        losses = {name: [] for name in _SLOTS}
        packets = []
        for byte in data:
            for bit in _BITS[byte]:
                if not all(packet):
                    self._fail("Invalid lens prediction")
                packets.append(packet)
                for name, slot in _SLOTS.items():
                    p = packet[slot]
                    losses[name].append(_LOSS[p if bit else 65536-p])
                remaining -= 1
                self.fresh += 1
                expected = self._step_count
                if self.replay and self.fresh % 64 == 0 and self.fresh < 1600:
                    expected += self._step_count * 768 * self.replay
                # Only the scored bit and a request for the next packet can share a write.
                reveal = b"1" if bit else b"0"
                if remaining and pipelined:
                    self._write(reveal + b"P")
                    reply = _NEXT.unpack(self._read(_NEXT.size))
                    count, packet = reply[0], reply[1:]
                else:
                    self._write(reveal)
                    count = _U32.unpack(self._read(_U32.size))[0]
                    if remaining:
                        self._write(b"P")
                        packet = _PACKET.unpack(self._read(_PACKET.size))
                if count != expected:
                    self._fail("Wrong step count")
                steps += count

        def component(slot):
            return sha256(b"".join(_PAIR.pack(p[slot], p[slot+2]) for p in packets)).hexdigest()

        rates = {name: dict(prefix25=fsum(values[:200]), prefix100=fsum(values[:800]),
                            raw_bits=fsum(values)) for name, values in losses.items()}
        result = dict(rates=rates, steps=steps, program_bits=program,
                      a_sha256=component(7), b_sha256=component(8),
                      mean_trust=fsum(p[11] for p in packets) / (65536 * len(packets)),
                      trace_sha256=sha256(b"".join(_PACKET.pack(*p) for p in packets)).hexdigest(),
                      trust_sha256=sha256(b"".join(_TRUST.pack(*p[:12]) for p in packets)).hexdigest())
        if trace:
            result["packets"] = packets
        return result
