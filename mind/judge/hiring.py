"""External paired probability reader. No learner code runs in the scorer."""
from hashlib import sha256
from math import fsum
from pathlib import Path
from struct import Struct

from judge.referee import Session, _BITS, _LOSS, _U32

BINARY = Path("build/hired")
WIDTH = 8
PROGRAM = 1536
ARMS = ("full","legacy","local","frozen","rule_only","cold","solo")
_PAIR = Struct("<HH")
_NEXT = Struct("<IHH")
_FORK = Struct("<cII")


class Trial(Session):
    def __init__(self, seed, state=b"", arm=None, replay=0):
        if arm is not None and arm not in ARMS:
            raise ValueError("Unknown intervention")
        if (arm == "solo" and (state or replay not in range(1,5))) or (arm != "solo" and replay):
            raise ValueError("Only a new solo learner can spend replay steps")
        super().__init__(BINARY,seed,WIDTH,state)
        self._program_bits = PROGRAM
        self.replay = replay
        self.fresh = 0
        if arm is not None:
            mode = ARMS.index("cold" if arm == "solo" else arm)
            self._write(_FORK.pack(b"F",mode,replay))

        self._write(b"J")
        self.replay,self.fresh = Struct("<II").unpack(self._read(8))

    def rule(self):
        self._write(b"M")
        return self._read(64)

    def score(self, data, world, trace=False, *, pipelined=True):
        if not isinstance(data,bytes) or not data:
            raise ValueError("A nonempty byte stream is required")
        program = self.start(world)
        raw, original, predictions = [], [], bytearray()
        steps = 0
        # Only the request for a probability is transmitted before the first score.
        self._write(b"P")
        p, ref = _PAIR.unpack(self._read(4))
        remaining = 8*len(data)
        for byte in data:
            for bit in _BITS[byte]:
                if not p or not ref:
                    self._fail("Invalid prediction")
                raw.append(_LOSS[p if bit else 65536-p])
                original.append(_LOSS[ref if bit else 65536-ref])
                predictions.extend(_PAIR.pack(p,ref))
                remaining -= 1
                self.fresh += 1
                expected = 16
                if self.replay and self.fresh%64 == 0 and self.fresh < 1600:
                    expected += 16*768*self.replay
                # Both forecasts have already been scored before this disclosure.
                if remaining and pipelined:
                    self._write(b"1P" if bit else b"0P")
                    count,p,ref = _NEXT.unpack(self._read(8))
                else:
                    self._write(b"1" if bit else b"0")
                    count = _U32.unpack(self._read(4))[0]
                    if remaining:
                        self._write(b"P")
                        p,ref = _PAIR.unpack(self._read(4))
                if count != expected:
                    self._fail("Step count mismatch")
                steps += count
        result = dict(prefix25=fsum(raw[:200]),prefix100=fsum(raw[:800]),
                      raw_bits=fsum(raw),original_bits=fsum(original),steps=steps,
                      program_bits=program,trace_sha256=sha256(predictions).hexdigest())
        if trace:
            result["pairs"] = list(_PAIR.iter_unpack(predictions))
        return result
