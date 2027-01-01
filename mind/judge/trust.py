"""Score all simultaneous trust forecasts outside the native sandbox."""
from hashlib import sha256
from math import fsum
from pathlib import Path
from struct import Struct

from judge.referee import Session, _BITS, _LOSS, _U32
from trust.stats import ARMS, PROGRAM_BITS

BINARY = Path("build/trust")
_PACKET = Struct("<12H")
_NEXT = Struct("<I12H")
_PAIR = Struct("<HH")
_COUNTERS = Struct("<II")


class TrustSession(Session):
    def __init__(self,seed,state=b"",*,fork=False,replay=0):
        if replay not in range(5) or (replay and (state or not fork)):
            raise ValueError("Invalid solo replay")
        super().__init__(BINARY,seed,8,state)
        self._program_bits = PROGRAM_BITS
        if fork:
            self._write(b"F"+_U32.pack(replay))
        self._write(b"J")
        self.replay,self.fresh = _COUNTERS.unpack(self._read(8))

    def heads(self):
        self._write(b"G")
        return [self._read(96) for _ in range(6)]

    def predict(self):
        raise NotImplementedError("Use score for a multi-forecast stream")

    def observe(self,bit):
        raise NotImplementedError("Use score for a multi-forecast stream")

    def score(self,data,world,trace=False,*,pipelined=True):
        if not isinstance(data,bytes) or not data:
            raise ValueError("Expected nonempty bytes")
        self.start(world)
        self._write(b"P")
        packet = _PACKET.unpack(self._read(24))
        remaining = len(data)*8
        steps = 0
        losses = [[] for _ in range(9)]
        packets = []
        for byte in data:
            for bit in _BITS[byte]:
                if not all(packet):
                    self._fail("Invalid prediction packet")
                packets.append(packet)
                # Score every arm before the current bit crosses the pipe.
                for head,prob in zip(losses,packet):
                    head.append(_LOSS[prob if bit else 65536-prob])
                remaining -= 1
                self.fresh += 1
                expected = 32
                if self.replay and self.fresh%64==0 and self.fresh<1600:
                    expected += 32*768*self.replay
                if remaining and pipelined:
                    self._write(b"1P" if bit else b"0P")
                    count,*packet = _NEXT.unpack(self._read(28))
                else:
                    self._write(b"1" if bit else b"0")
                    count = _U32.unpack(self._read(4))[0]
                    if remaining:
                        self._write(b"P")
                        packet = _PACKET.unpack(self._read(24))
                if count != expected:
                    self._fail("Wrong step count")
                steps += count

        def component(slot):
            return sha256(b"".join(_PAIR.pack(p[slot],p[slot+2]) for p in packets)).hexdigest()
        rates = {arm:dict(prefix25=fsum(values[:200]),prefix100=fsum(values[:800]),
                          raw_bits=fsum(values)) for arm,values in zip(ARMS,losses)}
        result = dict(rates=rates,steps=steps,program_bits=PROGRAM_BITS,
                      a_sha256=component(7),b_sha256=component(8),
                      mean_trust=fsum(p[11] for p in packets)/(65536*len(packets)),
                      trace_sha256=sha256(b"".join(_PACKET.pack(*p) for p in packets)).hexdigest())
        if trace:
            result["packets"] = [tuple(p) for p in packets]
        return result
